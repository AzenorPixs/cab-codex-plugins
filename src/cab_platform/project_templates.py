"""Modèles du paquet et copies personnalisées conservées par CAB."""
import fcntl
import json
import re
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from django.db import transaction

from .action_catalog import WORD
from .action_version import LEGACY, VERSION, markdown_version, with_version
from .paths import STATE, atomic_json, private_dir, read_json

TEMPLATE_ROOT = Path('/usr/share/cab/templates')
MAX_TEMPLATE_BYTES = 512 * 1024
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
    'devops.md': 'DEVOPS.md',
    '.gitignore': '.gitignore',
}
TEMPLATE_NAMES = (*TEMPLATE_FILES, 'build.md', 'license', 'readme.md', 'technical.md')
TEMPLATE_ROUTES = frozenset(f'templates/{name}' for name in TEMPLATE_NAMES)
GITIGNORE_VERSION = re.compile(r'^([ \t]*#[ \t]*version[ \t]*:[ \t]*)([^\r\n]*)', re.I | re.M)


def model_version(name: str, content: str) -> str:
    if name != '.gitignore':
        return markdown_version(content)
    found = GITIGNORE_VERSION.search(content)
    version = found[2].strip() if found else ''
    return version if len(version) <= 80 and LEGACY.fullmatch(version) else ''


def template_date(name: str) -> str:
    filename = TEMPLATE_FILES[name]
    try:
        changed = (STATE / 'templates' / (filename + '.json')).stat().st_mtime
    except FileNotFoundError:
        changed = (TEMPLATE_ROOT / filename).stat().st_mtime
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

    root = private_dir(STATE / 'templates')
    with (root / '.lock').open('a', encoding='utf-8') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for name in TEMPLATE_FILES:
            publish_catalogue(name, template_revision(name))
        for name in TEMPLATE_NAMES:
            if name not in TEMPLATE_FILES:
                publish_projection(name, {})
        return dict(ProjectTemplateCatalog.objects.values_list('name', 'data'))


def save_template_version(name: str, version: str, expected: str) -> dict:
    from .core.commands import Refused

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


def read_template_file(name: str) -> str:
    filename = TEMPLATE_FILES[name]
    saved = read_json(STATE / 'templates' / (filename + '.json'))
    if saved is not None:
        if not isinstance(saved, str):
            raise ValueError('template-storage-invalid')
        return saved
    return (TEMPLATE_ROOT / filename).read_text(encoding='utf-8')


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


def template_revision(name: str) -> dict:
    if name == CODING_RULES:
        return coding_rules_document()
    content = read_template_file(name)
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
    with (root / '.lock').open('a', encoding='utf-8') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if name == CODING_RULES:
            return save_coding_rules(content, expected, publication_variables)
        if template_revision(name)['sha256'] != expected:
            raise Refused('template-conflict', 409)
        atomic_json(root / (filename + '.json'), content)
        document = {'content': content, 'sha256': sha256(raw).hexdigest()}
        publish_catalogue(name, document)
        return document
