"""Lecture de la version déclarée par un document du catalogue Actions."""

import re

VERSION = re.compile(r'[vV]?[0-9]+(?:\.[0-9]+)*(?:[-+][A-Za-z0-9]+(?:[.+-][A-Za-z0-9]+)*)?')


def markdown_version(content: str) -> str:
    fence = ''
    for line in content.splitlines():
        line = line.strip()
        if not fence and (line.startswith('```') or line.startswith('~~~')):
            fence = line[0]
            continue
        if fence:
            if line.startswith(fence * 3) and not line.strip(fence):
                fence = ''
            continue
        field, separator, value = line.replace('**', '').replace('`', '').partition(':')
        if separator and field.strip().casefold() == 'version':
            value = value.strip().strip("'\"")
            if len(value) <= 80 and VERSION.fullmatch(value):
                return value
    return ''
