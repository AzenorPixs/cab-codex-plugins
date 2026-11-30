"""Version déclarée dans le Markdown du catalogue Actions."""

import re

INITIAL = '0.0.1'
VERSION = re.compile(r'(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)')
LEGACY = re.compile(r'[vV]?[0-9]+(?:\.[0-9]+)*(?:[-+][A-Za-z0-9]+(?:[.+-][A-Za-z0-9]+)*)?')


def _declarations(lines):
    fence = ''
    for index, raw in enumerate(lines):
        line = raw.strip()
        if not fence and (line.startswith('```') or line.startswith('~~~')):
            fence = line[0]
            continue
        if fence:
            if line.startswith(fence * 3) and not line.strip(fence):
                fence = ''
            continue
        field, separator, value = line.replace('**', '').replace('`', '').partition(':')
        if separator and field.strip().casefold() == 'version':
            yield index, value.strip().strip("'\"")


def markdown_version(content: str) -> str:
    for _, value in _declarations(content.splitlines()):
        if len(value) <= 80 and LEGACY.fullmatch(value):
            return value
    return ''


def with_version(content: str, version: str) -> str:
    lines = content.splitlines(keepends=True)
    declarations = list(_declarations(lines))
    selected = next(((i, value) for i, value in declarations if LEGACY.fullmatch(value)), None)
    if selected:
        i, value = selected
        field, separator, rest = lines[i].partition(':')
        lines[i] = field + separator + rest.replace(value, version, 1)
        return ''.join(lines)
    if lines and lines[0].strip() == '---':
        end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == '---'), None)
        if end is not None:
            i = next((i for i, _ in declarations if i < end), None)
            if i is None:
                lines.insert(end, f'version: {version}\n')
            else:
                lines[i] = f'version: {version}\n'
            return ''.join(lines)
    if lines and lines[0].startswith('#'):
        return lines[0].rstrip('\n') + f'\n\nVersion : {version}\n' + (
            '' if len(lines) > 1 and not lines[1].strip() else '\n'
        ) + ''.join(lines[1:])
    return f'Version : {version}\n\n' + content


def initial_version(content: str) -> str:
    return with_version(content, INITIAL)


def initial_index_versions(content: str) -> str:
    lines = content.splitlines(keepends=True)
    section = False
    for index, line in enumerate(lines):
        if line.startswith('## '):
            section = line.startswith('## Versions des sept prompts de codage')
        if section and line.startswith('|'):
            columns = line.split('|')
            if len(columns) == 5 and LEGACY.fullmatch(columns[3].strip()):
                columns[3] = f' {INITIAL} '
                lines[index] = '|'.join(columns)
    return ''.join(lines)
