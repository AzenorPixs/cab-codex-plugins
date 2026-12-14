"""Modèles du paquet et copies personnalisées conservées par CAB."""
import fcntl
import json
from hashlib import sha256
from pathlib import Path

from django.db import transaction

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
TEMPLATE_ROUTES = frozenset(
    f'templates/{name}'
    for name in (*TEMPLATE_FILES, 'build.md', 'license', 'readme.md', 'technical.md')
)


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
    return coding_rules_document(template)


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
    if name == CODING_RULES:
        return save_coding_rules(content, expected, publication_variables)
    if publication_variables is not None:
        raise Refused('template-publication-variables-invalid', 400)
    root = private_dir(STATE / 'templates')
    with (root / '.lock').open('a', encoding='utf-8') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if template_revision(name)['sha256'] != expected:
            raise Refused('template-conflict', 409)
        atomic_json(root / (filename + '.json'), content)
    return {'content': content, 'sha256': sha256(raw).hexdigest()}
