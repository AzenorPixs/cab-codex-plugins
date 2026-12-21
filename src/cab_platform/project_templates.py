"""Modèles du paquet et copies personnalisées conservées par CAB."""
import fcntl
import json
import os
import re
import stat
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from django.db import transaction

from .action_catalog import WORD
from .action_version import LEGACY, VERSION, markdown_version, with_version
from .paths import STATE, atomic_json, private_dir, read_json
from .ted_template_assets import PRIVATE_WEB

TEMPLATE_ROOT = Path('/usr/share/cab/templates')
MAX_TEMPLATE_BYTES = 512 * 1024
LICENSE_NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.+-]*')
WEB_ROOT = Path(os.environ.get('CAB_WEB_ROOT', '/usr/lib/cab/web'))
CODING_RULES = 'coding_rules.md'
PUBLICATION_DEFAULTS = {
    'bash': ['Bash'],
    'html_css': ['CSS', 'HTML'],
    'javascript': ['JavaScript', 'TypeScript'],
    'postgresql': ['PostgreSQL'],
    'python': ['Python'],
}
TEMPLATE_FILES = {
    'agents.md': 'AGENTS.md',
    'coding_rules.md': 'CODING_RULES.md',
    '.gitignore': '.gitignore',
}
DEVOPS = 'devops.md'
DEVOPS_VERSION = '0.9'
TEMPLATE_MARKDOWN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,119}\.md', re.IGNORECASE)
PROJECT_DOCUMENTS = frozenset({'BUILD.md', 'DEVELOPMENT_MAP.md', 'PROJECT.md', 'README.md', 'TECHNICAL.md'})

EXPORT_TEMPLATE_FILES = {
    'agents.md': 'AGENTS.md',
    'build.md': 'BUILD.md',
    'coding_rules.md': 'CODING_RULES.md',
    'devops.md': 'DEVOPS.md',
    'readme.md': 'README.md',
    'technical.md': 'TECHNICAL.md',
    '.gitignore': '.gitignore',
}
EXPORT_TEMPLATE_STARTERS = {
    'build.md': """# Construction et déploiement

## Prérequis

Indiquer les outils, versions et services nécessaires à la construction.

## Construction

Indiquer les commandes de construction et les artefacts attendus.

## Déploiement et vérification

Décrire l’installation, la vérification du service et le retour arrière.
""",
    'readme.md': """# Nom du projet

Décrire le projet et son usage principal.

## Démarrage

Indiquer les prérequis, l’installation et la première commande à exécuter.

## Documentation

Indiquer où trouver les informations de configuration et d’utilisation.
""",
    'technical.md': """# Architecture technique

## Composants et interfaces

Décrire les composants, leurs responsabilités et leurs interfaces.

## Données et configuration

Décrire les données persistantes, les sources de configuration et les dépendances.

## Exploitation et validation

Décrire les contrôles, les erreurs attendues et les procédures de vérification.
""",
}


def public_template_root():
    active = WEB_ROOT / PRIVATE_WEB
    return active if active.is_dir() else TEMPLATE_ROOT


def distributed_templates():
    root = public_template_root()
    result = {}
    if root.is_dir():
        for path in sorted(root.iterdir()):
            name = path.name.lower()
            if name in {DEVOPS, 'license.md', 'licence.md', 'licenses.md', 'licences.md'}:
                continue
            if (name == '.gitignore' or TEMPLATE_MARKDOWN.fullmatch(path.name)) and (
                    path.is_file() and not path.is_symlink()):
                result.setdefault(name, path)
    # Editable documents fall back to the installed model if a Web revision
    # supplies only the public portion of the template bundle.
    for name, filename in TEMPLATE_FILES.items():
        path = TEMPLATE_ROOT / filename
        if name not in result and path.is_file() and not path.is_symlink():
            result[name] = path
    return result


def template_route(path):
    directory, _, name = path.removesuffix('/').rpartition('/')
    project_template = re.fullmatch(r'projects/[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}/templates', directory)
    return (directory == 'templates' or project_template is not None) and (
        name == DEVOPS or name == '.gitignore' or bool(TEMPLATE_MARKDOWN.fullmatch(name)))


def generated_devops_path():
    return STATE / 'templates' / 'DEVOPS.md'


@contextmanager
def catalogue_lock(filename='.lock'):
    root = private_dir(STATE / 'templates')
    fd = os.open(root / filename, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'a', encoding='utf-8') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def template_source(name):
    if name == DEVOPS:
        return generated_devops_path()
    return distributed_templates()[name]


def read_template_source(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_TEMPLATE_BYTES:
            raise ValueError('template-storage-invalid')
        raw = stream.read(MAX_TEMPLATE_BYTES + 1)
    if len(raw) > MAX_TEMPLATE_BYTES:
        raise ValueError('template-storage-invalid')
    return raw.decode('utf-8')


def license_names(root=None):
    directory = (root if root is not None else public_template_root()) / 'licences'
    return sorted(item.stem for item in directory.glob('*.md')
                  if LICENSE_NAME.fullmatch(item.stem) and item.is_file() and not item.is_symlink())


def read_license(name):
    return read_license_bytes(name).decode('utf-8')


def read_license_bytes(name, root=None):
    if not LICENSE_NAME.fullmatch(name):
        raise KeyError(name)
    directory = root if root is not None else public_template_root()
    path = directory / 'licences' / (name + '.md')
    if not path.is_file() or path.is_symlink():
        raise KeyError(name)
    with path.open('rb') as stream:
        raw = stream.read(MAX_TEMPLATE_BYTES + 1)
    if len(raw) > MAX_TEMPLATE_BYTES:
        raise ValueError('license-too-large')
    return raw


def export_template_documents(selection):
    names = (selection,) if selection is not None else EXPORT_TEMPLATE_FILES
    for name in names:
        filename = EXPORT_TEMPLATE_FILES[name]
        if name in TEMPLATE_FILES:
            yield filename, read_template(name), read_template_source(template_source(name))
        elif name == DEVOPS:
            content = read_template(name)
            yield filename, content, content
        else:
            path = public_template_root() / filename
            content = path.read_text(encoding='utf-8') if path.is_file() else EXPORT_TEMPLATE_STARTERS[name]
            yield filename, content, content
GITIGNORE_VERSION = re.compile(r'^([ \t]*#[ \t]*version[ \t]*:[ \t]*)([^\r\n]*)', re.I | re.M)


def model_version(name: str, content: str) -> str:
    if name != '.gitignore':
        return markdown_version(content)
    found = GITIGNORE_VERSION.search(content)
    version = found[2].strip() if found else ''
    return version if len(version) <= 80 and LEGACY.fullmatch(version) else ''


def template_date(name: str) -> str:
    legacy = STATE / 'templates' / (TEMPLATE_FILES[name] + '.json') if name in TEMPLATE_FILES else None
    changed = (legacy if legacy is not None and legacy.exists() else template_source(name)).stat().st_mtime
    return datetime.fromtimestamp(changed, timezone.utc).isoformat()


def publish_projection(name: str, data: dict) -> None:
    from .core.models import ProjectTemplateCatalog

    projection, created = ProjectTemplateCatalog.objects.get_or_create(pk=name, defaults={'data': data})
    if not created and projection.data != data:
        projection.data = data
        projection.save(update_fields=['data'])


@transaction.atomic
def publish_catalogue(name: str, document: dict, updated: str | None = None) -> None:
    from .core.models import ProjectTemplate

    stable = {'sha256': document['sha256'], 'version': model_version(name, document['content']),
              'word_count': sum(1 for _ in WORD.finditer(document['content'])),
              'token_count': (len(document['content'].encode('utf-8')) + 3) // 4}
    defaults = {'content': '', 'publication_variables': {}}
    if name == CODING_RULES:
        defaults = {'content': document['content'], 'publication_variables': document['publication_variables']}
    template, _ = ProjectTemplate.objects.select_for_update().get_or_create(pk=name, defaults=defaults)
    previous = template.catalogue or {}
    if all(previous.get(field) == value for field, value in stable.items()):
        data = previous
    else:
        data = {**stable, 'updated': updated if updated is not None else template_date(name)}
        template.catalogue = data
        template.save(update_fields=['catalogue'])
    publish_projection(name, data)


def template_catalogue() -> dict:
    from .core.models import ProjectTemplateCatalog

    with catalogue_lock(), transaction.atomic():
        files = distributed_templates()
        for name, path in files.items():
            publish_catalogue(name, template_revision(name, path))
        try:
            publish_catalogue(DEVOPS, template_revision(DEVOPS))
        except FileNotFoundError:
            publish_projection(DEVOPS, {'version': DEVOPS_VERSION})
        ProjectTemplateCatalog.objects.exclude(name__in=[*files, DEVOPS]).delete()
        rows = dict(ProjectTemplateCatalog.objects.values_list('name', 'data'))
        return {name: {**(rows[name] or {}), 'label': files[name].name if name in files else 'DEVOPS.md'}
                for name in rows}


def save_template_version(name: str, version: str, expected: str) -> dict:
    from .core.commands import Refused

    if name not in TEMPLATE_FILES:
        raise KeyError(name)
    if not VERSION.fullmatch(version):
        raise Refused('template-version-invalid', 400)
    content = template_revision(name)['content']
    if name == '.gitignore':
        content, changes = GITIGNORE_VERSION.subn(lambda match: match[1] + version, content, count=1)
        if not changes:
            content = f'# Version : {version}\n\n' + content
    else:
        content = with_version(content, version)
    return save_template(name, content, expected)


def read_template_file(name: str, source=None) -> str:
    if name not in TEMPLATE_FILES:
        return read_template_source(source if source is not None else template_source(name))
    filename = TEMPLATE_FILES[name]
    saved = read_json(STATE / 'templates' / (filename + '.json'))
    if saved is not None:
        if not isinstance(saved, str):
            raise ValueError('template-storage-invalid')
        return saved
    return read_template_source(source if source is not None else template_source(name))


def read_template(name: str) -> str:
    if name == CODING_RULES:
        return coding_rules_document()['content']
    return read_template_file(name)


def coding_rules_document(template=None) -> dict:
    if template is None:
        from .core.models import ProjectTemplate

        template = ProjectTemplate.objects.filter(pk=CODING_RULES).first()
    content = template.content if template else read_template_file(CODING_RULES)
    variables = template.publication_variables if template else PUBLICATION_DEFAULTS
    encoded = json.dumps([content, variables], ensure_ascii=False, sort_keys=True).encode('utf-8')
    return {'content': content, 'sha256': sha256(encoded).hexdigest(),
            'publication_variables': variables}


def template_revision(name: str, source=None) -> dict:
    if name == CODING_RULES:
        return coding_rules_document()
    content = read_template_file(name, source)
    return {'content': content, 'sha256': sha256(content.encode('utf-8')).hexdigest()}


def clean_publication_variables(values: dict[str, str]) -> dict[str, list[str]]:
    from .core.commands import Refused

    if values.keys() != PUBLICATION_DEFAULTS.keys():
        raise Refused('template-publication-variables-invalid', 400)
    result = {}
    for language, value in values.items():
        parts = [part.strip() for part in value.split(',') if part.strip()]
        if len(value) > 1024 or any(not part.isprintable() for part in parts) or any(
            character in value for character in '\r\n\x00'
        ):
            raise Refused('template-publication-variables-invalid', 400)
        result[language] = parts
    return result


@transaction.atomic
def save_coding_rules(content: str, expected: str, variables: dict[str, str] | None) -> dict:
    from .core.commands import Refused
    from .core.models import ProjectTemplate

    templates = ProjectTemplate.objects.select_for_update()
    template = templates.filter(pk=CODING_RULES).first()
    if template is None:
        template, _ = templates.get_or_create(
            pk=CODING_RULES, defaults={
                'content': read_template_file(CODING_RULES),
                'publication_variables': PUBLICATION_DEFAULTS,
            },
        )
    if coding_rules_document(template)['sha256'] != expected:
        raise Refused('template-conflict', 409)
    template.content = content
    if variables is not None:
        template.publication_variables = clean_publication_variables(variables)
    template.save(update_fields=['content', 'publication_variables'])
    document = coding_rules_document(template)
    publish_catalogue(CODING_RULES, document, datetime.now(timezone.utc).isoformat())
    return document


def save_template(name: str, content: str, expected: str,
                  publication_variables: dict[str, str] | None = None) -> dict:
    from .core.commands import Refused

    filename = TEMPLATE_FILES[name]
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    try:
        raw = content.encode('utf-8')
    except UnicodeError as error:
        raise Refused('template-content-invalid', 400) from error
    if len(raw) > MAX_TEMPLATE_BYTES or '\x00' in content:
        raise Refused('template-content-invalid', 400)
    if name != CODING_RULES and publication_variables is not None:
        raise Refused('template-publication-variables-invalid', 400)
    root = private_dir(STATE / 'templates')
    with catalogue_lock():
        if name == CODING_RULES:
            return save_coding_rules(content, expected, publication_variables)
        if template_revision(name)['sha256'] != expected:
            raise Refused('template-conflict', 409)
        atomic_json(root / (filename + '.json'), content)
        document = {'content': content, 'sha256': sha256(raw).hexdigest()}
        publish_catalogue(name, document)
        return document
