"""Modèles du paquet et copies personnalisées conservées par CAB."""
import fcntl
from hashlib import sha256
from pathlib import Path

from .paths import STATE, atomic_json, private_dir, read_json

TEMPLATE_ROOT = Path('/usr/share/cab/templates')
MAX_TEMPLATE_BYTES = 512 * 1024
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


def read_template(name: str) -> str:
    filename = TEMPLATE_FILES[name]
    saved = read_json(STATE / 'templates' / (filename + '.json'))
    if saved is not None:
        if not isinstance(saved, str):
            raise ValueError('template-storage-invalid')
        return saved
    return (TEMPLATE_ROOT / filename).read_text(encoding='utf-8')


def template_revision(name: str) -> dict[str, str]:
    content = read_template(name)
    return {'content': content, 'sha256': sha256(content.encode('utf-8')).hexdigest()}


def save_template(name: str, content: str, expected: str) -> dict[str, str]:
    from .core.commands import Refused

    filename = TEMPLATE_FILES[name]
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    try:
        raw = content.encode('utf-8')
    except UnicodeError as error:
        raise Refused('template-content-invalid', 400) from error
    if len(raw) > MAX_TEMPLATE_BYTES or '\x00' in content:
        raise Refused('template-content-invalid', 400)
    root = private_dir(STATE / 'templates')
    with (root / '.lock').open('a', encoding='utf-8') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if template_revision(name)['sha256'] != expected:
            raise Refused('template-conflict', 409)
        atomic_json(root / (filename + '.json'), content)
    return {'content': content, 'sha256': sha256(raw).hexdigest()}
