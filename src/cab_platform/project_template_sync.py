"""Synchronise les documents de projet et leur catalogue PostgreSQL/Electric."""
from datetime import datetime, timezone
from hashlib import sha256
import logging
import os
from pathlib import Path
import re
from subprocess import TimeoutExpired

from django.db import transaction

from . import devops_template as devops
from . import project_templates as generic
from .core.commands import Refused
from .core.models import GitFileReservation, Project, ProjectTemplateProjection
from .paths import STATE, private_dir
from .project_metadata import LANGUAGES, read_metadata

LOG = logging.getLogger(__name__)
STARTERS = {
    'BUILD.md', 'DEVELOPMENT_MAP.md', 'PROJECT.md', 'README.md', 'TECHNICAL.md',
}
MANAGED = {'AGENTS.md', 'CODING_RULES.md', 'DEVOPS.md', '.gitignore'}
LARGE_PROJECT_DOCUMENTS = frozenset({'DEVELOPMENT_MAP.md', 'TECHNICAL.md'})
LARGE_PROJECT_DOCUMENT_LIMIT = 2 * 1024 * 1024
COMPILATION_BACKUP = 'before-python-heading-fix'
CODING_HEADINGS = {
    'Bash et Shell': 'bash',
    'Python': 'python',
    'JavaScript et TypeScript': 'javascript',
    'SQL et PostgreSQL': 'postgresql',
    'HTML, CSS et autres langages': 'html_css',
}


def digest(text):
    return sha256(text.encode('utf-8')).hexdigest()


def read_document(project, filename):
    root = Path(project.root)
    if root.resolve(strict=True) != root:
        raise ValueError('project-template-root-invalid')
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        if not os.path.samestat(root.stat(), os.fstat(directory)):
            raise OSError('project-template-root-changed')
        try:
            limit = LARGE_PROJECT_DOCUMENT_LIMIT if filename in LARGE_PROJECT_DOCUMENTS else devops.LIMIT
            raw, info = devops.read_project_document(directory, filename, limit=limit)
        except FileNotFoundError:
            return None, None
        return raw.decode('utf-8'), info
    finally:
        os.close(directory)


def generic_names():
    filenames = {name: path.name for name, path in generic.distributed_templates().items()}
    filenames[generic.DEVOPS] = 'DEVOPS.md'
    return filenames


def generic_revisions():
    names = generic_names()
    revisions = {}
    for key in sorted({item.casefold() for item in STARTERS | MANAGED} & names.keys()):
        try:
            revisions[key] = generic.template_revision(key)
        except FileNotFoundError:
            continue
    return revisions


def render_agents(content, project):
    name = project.name or project.identifier or Path(project.root).name
    name = re.sub(r'[\r\n`]+', ' ', name)
    root = project.root.replace('`', '')
    replacement = f'Projet : `{name}`. Racine : `{root}`.'
    return re.sub(r'^Projet\s*:.*?Racine\s*:.*$', lambda _: replacement, content,
                  count=1, flags=re.MULTILINE)


def render_coding_rules(document, languages):
    enabled = {value.strip().casefold() for value in languages.split(',') if value.strip()}
    headings = list(re.finditer(r'^## ([^\r\n]+)$', document['content'], re.MULTILINE))
    content = document['content']
    if not headings:
        return content
    result = [content[:headings[0].start()]]
    for index, heading in enumerate(headings):
        key = CODING_HEADINGS.get(heading[1].strip())
        variables = document['publication_variables'].get(key, [])
        if enabled.intersection(item.strip().casefold() for item in variables):
            stop = headings[index + 1].start() if index + 1 < len(headings) else len(content)
            result.append(content[heading.start():stop])
    return ''.join(result).rstrip() + '\n'


def preserve_revision(project, filename, content, *, revision='previous'):
    identity = sha256(project.pk.encode()).hexdigest()
    directory = private_dir(STATE / 'project-template-revisions' / identity / filename)
    devops.atomic_markdown(directory / revision, content)


def write_document(project, filename, desired, previous, *, preserve=False):
    if desired == previous:
        return True
    if GitFileReservation.objects.filter(project=project, path=filename, active=True).exists():
        return False
    if preserve and previous is not None:
        preserve_revision(project, filename, previous)
    return devops.write_project_document(project, desired, digest(previous) if previous is not None else None,
                                         filename)


def reconcile_devops(project, document, previous, tracked, local_changed):
    if not document:
        return tracked
    current = digest(previous) if previous is not None else None
    marker = devops.project_report_marker(previous)
    bad_heading = devops.has_legacy_compilation_title(marker)
    legacy = previous is not None and (marker is None or marker[1] == 'inventory')
    changed_externally = previous is not None and tracked.get('cab_sha256') not in (None, current)
    local_changed = local_changed or tracked.get('pending_inventory', False)
    if (previous is not None and not legacy and not bad_heading and tracked.get('cab_sha256') == current
            and tracked.get('reference_sha256') == document['sha256'] and not local_changed):
        return tracked
    if GitFileReservation.objects.filter(project=project, path='DEVOPS.md', active=True).exists():
        return {**tracked, 'pending_inventory': True} if local_changed else tracked
    from .devops_settings import project_test_settings

    base, reference = document['content'], document['sha256']
    env = project_test_settings(project)
    specialized = devops.project_inventory(project, base, env)
    result = devops.project_report_content(previous, specialized, reference)
    if bad_heading:
        preserve_revision(project, 'DEVOPS.md', previous, revision=COMPILATION_BACKUP)
    if not write_document(project, 'DEVOPS.md', result, previous, preserve=changed_externally or legacy):
        return {**tracked, 'pending_inventory': True} if local_changed else tracked
    return {'cab_sha256': digest(result), 'reference_sha256': reference}


def catalogue_rows(project, names, references):
    rows = {}
    for key, filename in sorted(names.items()):
        try:
            text, info = read_document(project, filename)
        except (OSError, ValueError):
            continue
        if text is None:
            continue
        row = {
            'label': filename, 'sha256': digest(text), 'version': generic.model_version(key, text),
            'word_count': sum(1 for _ in generic.WORD.finditer(text)),
            'token_count': (len(text.encode('utf-8')) + 3) // 4,
            'updated': datetime.fromtimestamp(info.st_mtime, timezone.utc).isoformat(),
        }
        if key == generic.DEVOPS and references.get('reference_sha256'):
            row['reference_sha256'] = references['reference_sha256']
        rows[key] = row
    return rows


def publish_project_catalogue(project, devops_reference):
    rows = catalogue_rows(project, generic_names(), devops_reference)
    state = {'files': {name: row['sha256'] for name, row in rows.items()}, 'devops': devops_reference}
    if project.template_hashes != state:
        project.template_hashes = state
        project.save(update_fields=['template_hashes'])
    projection, created = ProjectTemplateProjection.objects.get_or_create(project=project, defaults={'data': rows})
    if not created and projection.data != rows:
        projection.data = rows
        projection.save(update_fields=['data'])
    return rows


@transaction.atomic
def reconcile_project(project_id, documents, *, local_changed=False):
    project = Project.objects.select_for_update().filter(pk=project_id, creation_state='READY').first()
    if project is None:
        return
    metadata = read_metadata(project.root, keys=(LANGUAGES,))
    languages = metadata['values'].get(LANGUAGES, '')
    for filename in sorted(STARTERS | (MANAGED - {'DEVOPS.md'})):
        key = filename.casefold()
        template = documents.get(key)
        if not template:
            continue
        try:
            previous, _ = read_document(project, filename)
        except (OSError, ValueError):
            continue
        if filename in STARTERS and previous is not None:
            continue
        desired = template['content']
        if filename == 'AGENTS.md':
            desired = render_agents(desired, project)
        if filename == 'CODING_RULES.md':
            if metadata['state'] not in ('ready', 'missing'):
                continue
            desired = render_coding_rules(template, languages)
        try:
            write_document(project, filename, desired, previous, preserve=filename in MANAGED)
        except (OSError, ValueError, TimeoutExpired) as error:
            LOG.warning('Synchronisation du modèle de projet différée', extra={'code': type(error).__name__})
    tracked = project.template_hashes.get('devops', {})
    try:
        previous, _ = read_document(project, 'DEVOPS.md')
        reference = reconcile_devops(project, documents.get(generic.DEVOPS), previous, tracked, local_changed)
    except (OSError, ValueError, Refused, TimeoutExpired) as error:
        LOG.warning('Régénération DEVOPS du projet différée', extra={'code': type(error).__name__})
        reference = {**tracked, 'pending_inventory': True} if local_changed else tracked
    return publish_project_catalogue(project, reference)


@transaction.atomic
def regenerate_project_devops(project_id, expected):
    project = Project.objects.select_for_update().get(pk=project_id)
    current = devops.project_devops_info(project)
    if current['sha256'] == expected and current['status'] in ('legacy-layout', 'untracked'):
        content = current['content']
        if devops.has_legacy_compilation_title(devops.project_report_marker(content)):
            preserve_revision(project, 'DEVOPS.md', content, revision=COMPILATION_BACKUP)
        else:
            preserve_revision(project, 'DEVOPS.md', content)
    report = devops.refresh_project_devops(project, expected=expected, regenerate=True)
    publish_project_catalogue(project, {'cab_sha256': report['sha256'],
                                        'reference_sha256': report['reference_sha256']})
    return report
