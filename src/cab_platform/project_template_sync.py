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
OPTIONAL_SYNC = frozenset({'AGENTS.md', '.gitignore'})
MANAGED = {'AGENTS.md', 'CODING_RULES.md', 'DEVOPS.md', '.gitignore'}
EDITABLE_STARTERS = frozenset({'BUILD.md', 'PROJECT.md', 'README.md', 'TECHNICAL.md'})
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
            limit = devops.project_document_limit(filename)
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


def effective_model(project, filename, content):
    return render_agents(content, project) if filename == 'AGENTS.md' else content


def synchronization_enabled(project, filename):
    return project.template_hashes.get('synchronization', {}).get(filename, True)


def project_model_content(project, filename):
    try:
        revision = generic.template_revision(filename.casefold())
    except FileNotFoundError:
        return None
    return effective_model(project, filename, revision['content'])


def template_document(project, filename, *, editable=False):
    content, _ = read_document(project, filename)
    document = {'content': content, 'sha256': digest(content) if content is not None else None}
    if filename in OPTIONAL_SYNC:
        model = project_model_content(project, filename)
        document.update(synchronization=synchronization_enabled(project, filename),
                        model_sha256=digest(model) if model is not None else None,
                        editable=editable)
    elif content is None:
        raise Refused('template-not-found', 404)
    elif filename in EDITABLE_STARTERS:
        document['editable'] = editable
    return document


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


def preserve_revision(project, filename, content):
    identity = sha256(project.pk.encode()).hexdigest()
    directory = private_dir(STATE / 'project-template-revisions' / identity / filename)
    devops.atomic_markdown(directory / 'previous', content)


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
    try:
        marker = devops.project_report_marker(previous)
    except ValueError:
        marker = None
    local_changed = local_changed or tracked.get('pending_inventory', False)
    if (devops.has_current_project_layout(previous, marker) and tracked.get('cab_sha256') == current
            and tracked.get('reference_sha256') == document['sha256'] and not local_changed):
        return tracked
    if GitFileReservation.objects.filter(project=project, path='DEVOPS.md', active=True).exists():
        return {**tracked, 'pending_inventory': True} if local_changed else tracked

    reference = document['sha256']
    result = devops.generate_project_report(project, document['content'], reference)
    if not write_document(project, 'DEVOPS.md', result, previous):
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
            if filename in OPTIONAL_SYNC:
                rows[key] = {'label': filename, 'synchronization': synchronization_enabled(project, filename)}
            continue
        row = {
            'label': filename, 'sha256': digest(text), 'version': generic.model_version(key, text),
            'word_count': sum(1 for _ in generic.WORD.finditer(text)),
            'token_count': (len(text.encode('utf-8')) + 3) // 4,
            'updated': datetime.fromtimestamp(info.st_mtime, timezone.utc).isoformat(),
        }
        if filename in OPTIONAL_SYNC:
            row['synchronization'] = synchronization_enabled(project, filename)
        if key == generic.DEVOPS and references.get('reference_sha256'):
            row['reference_sha256'] = references['reference_sha256']
        rows[key] = row
    return rows


def publish_project_catalogue(project, devops_reference):
    rows = catalogue_rows(project, generic_names(), devops_reference)
    state = {**project.template_hashes,
             'files': {name: row['sha256'] for name, row in rows.items() if 'sha256' in row},
             'devops': devops_reference}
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
        if not synchronization_enabled(project, filename):
            continue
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
        desired = effective_model(project, filename, template['content'])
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


def requested_revision(project, filename, expected, *, allowed=OPTIONAL_SYNC):
    if filename not in allowed:
        raise Refused('template-not-found', 404)
    previous, _ = read_document(project, filename)
    if filename in EDITABLE_STARTERS and previous is None and expected is None:
        raise Refused('template-not-found', 404)
    if (digest(previous) if previous is not None else None) != expected:
        raise Refused('template-conflict', 409)
    return previous


def write_local_revision(project, filename, content, previous):
    try:
        written = write_document(project, filename, content, previous)
    except ValueError as error:
        if str(error) != 'devops-project-document-stale':
            raise
        raise Refused('template-conflict', 409) from error
    if not written:
        raise Refused('template-conflict', 409)


@transaction.atomic
def save_project_template(project_id, filename, expected, content):
    project = Project.objects.select_for_update().get(pk=project_id, creation_state='READY')
    previous = requested_revision(project, filename, expected, allowed=OPTIONAL_SYNC | EDITABLE_STARTERS)
    if filename in OPTIONAL_SYNC and synchronization_enabled(project, filename):
        raise Refused('template-synchronization-enabled', 409)
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    if filename in EDITABLE_STARTERS:
        metadata = read_metadata(project.root, keys=('PROJECT_VERSION',))
        version = metadata['values'].get('PROJECT_VERSION')
        if version:
            content, replaced = re.subn(r'\A(#[^\n]*\n\n)Version[ \t]*:[ \t]*(?=\n|\Z)',
                                         lambda match: match[1] + f'Version : {version}', content)
            if not replaced:
                content = generic.with_version(content, version)
    try:
        raw = content.encode('utf-8')
    except UnicodeError as error:
        raise Refused('template-content-invalid', 400) from error
    if len(raw) > devops.project_document_limit(filename) or '\x00' in content:
        raise Refused('template-content-invalid', 400)
    if content == previous and GitFileReservation.objects.filter(project=project, path=filename, active=True).exists():
        raise Refused('template-conflict', 409)
    write_local_revision(project, filename, content, previous)
    publish_project_catalogue(project, project.template_hashes.get('devops', {}))
    return template_document(project, filename, editable=True)


@transaction.atomic
def set_project_template_sync(project_id, filename, expected, enabled, model_sha256, confirmed):
    project = Project.objects.select_for_update().get(pk=project_id, creation_state='READY')
    previous = requested_revision(project, filename, expected)
    if enabled == synchronization_enabled(project, filename):
        return template_document(project, filename, editable=True)
    if enabled:
        with generic.catalogue_lock():
            model = project_model_content(project, filename)
            if model is None:
                raise Refused('template-unavailable', 503)
            if digest(model) != model_sha256:
                raise Refused('template-conflict', 409)
            if previous is not None and previous != model and not confirmed:
                raise Refused('template-synchronization-confirmation-required', 409)
            write_local_revision(project, filename, model, previous)
    preferences = project.template_hashes.get('synchronization', {}).copy()
    if enabled:
        preferences.pop(filename, None)
    else:
        preferences[filename] = False
    project.template_hashes = {**project.template_hashes, 'synchronization': preferences}
    project.save(update_fields=['template_hashes'])
    publish_project_catalogue(project, project.template_hashes.get('devops', {}))
    return template_document(project, filename, editable=True)


@transaction.atomic
def regenerate_project_devops(project_id, expected):
    project = Project.objects.select_for_update().get(pk=project_id)
    if GitFileReservation.objects.filter(project=project, path='DEVOPS.md', active=True).exists():
        raise Refused('devops-project-document-conflict', 409)
    report = devops.refresh_project_devops(project, expected=expected, regenerate=True)
    publish_project_catalogue(project, {'cab_sha256': report['sha256'],
                                        'reference_sha256': report['reference_sha256']})
    return report
