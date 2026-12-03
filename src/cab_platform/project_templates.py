"""Modèles de projet distribués dans le paquet CAB."""
from pathlib import Path

TEMPLATE_ROOT = Path('/usr/share/cab/templates')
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
    return (TEMPLATE_ROOT / TEMPLATE_FILES[name]).read_text(encoding='utf-8')
