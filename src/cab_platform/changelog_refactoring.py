"""Diagnostic et conservation du journal lors d’une refonte complète."""

import hashlib
import re
from collections import defaultdict

from .core import commands as c

COPY_PREFIX = '│'
JOURNAL_STRUCTURE = re.compile(
    r'(?:[>|│]\s*)*(?:#{1,6}\s+|[-*+]\s+|'
    r'[0-9]{4}(?:-[0-9]{2}){4}\s+-\s+)')
LEGACY_VERSION = re.compile(r'^##\s+[vV]?([0-9]+(?:\.[0-9]+){0,6})(?=\s|$|[—–-])')
KNOWN_DATE = re.compile(r'\b[0-9]{4}-[0-9]{2}-[0-9]{2}(?:-[0-9]{2}-[0-9]{2})?\b')
LIST_MARKER = re.compile(r'^(?:[-*+]\s+|[0-9]+\.\s+)')
EXPECTED = [
    '# Historique des versions',
    '## VERSION - AAAA-MM-JJ-HH-MM',
    '## VERSION - AAAA-MM-JJ-HH-MM - Publié',
    '    - AAAA-MM-JJ-HH-MM - NOM-DU-CHANGE',
    '        * Description d’une modification',
]
BASELINE_EVENT = 'changelog-refactoring-baseline'


def embedded_structure(text):
    return text.startswith(COPY_PREFIX) or bool(JOURNAL_STRUCTURE.match(text))


def request(raw, error):
    from .publication_changelog import BULLET

    violations, count = [], 0
    for number, line in enumerate(raw.decode('utf-8', errors='replace').splitlines(), 1):
        bullet = BULLET.fullmatch(line)
        if bullet and embedded_structure(bullet[1]):
            count += 1
            if len(violations) < 12:
                violations.append({'line': number, 'reason': 'structure-historique-en-puce'})
    if not violations:
        violations.append({'line': getattr(error, 'line', None), 'reason': str(error)})
    return {
        'state': 'REFACTOR_REQUIRED',
        'source_sha256': hashlib.sha256(raw).hexdigest(),
        'line_count': count or len(violations),
        'violations': violations,
        'expected_structure': EXPECTED,
        'instruction': ('Refondre le document entier en rubriques de version, blocs de change et puces. '
                        'Reconstituer les dates et attributions à partir de Git et des archives OpenSpec. '
                        'Signaler les informations non établies, puis soumettre de nouveau au même passage.'),
    }


def _unwrapped(lines, bullet, change):
    """Retirer l’enveloppe d’un journal recopié et garder ses lignes originales."""
    block = []
    for line in [*lines, '##']:
        if change.fullmatch(line) or line.startswith('##'):
            yield from _content(block, bullet)
            block = []
        block.append(line)


def _content(block, bullet):
    copied = [found[1].removeprefix(COPY_PREFIX).removeprefix(' ') for line in block
              if (found := bullet.fullmatch(line)) and found[1].startswith(COPY_PREFIX)]
    yield from copied if copied else block


def inventory(raw):
    from .publication_changelog import BULLET, CHANGE, TITLE, VERSION

    versions = defaultdict(set)
    notes = defaultdict(set)
    changes = set()
    published = set()
    version = None
    lines = raw.decode('utf-8', errors='replace').splitlines()
    for line in _unwrapped(lines, BULLET, CHANGE):
        change = CHANGE.fullmatch(line)
        if change:
            changes.add((version, change[1], change[2]))
            continue
        description = BULLET.fullmatch(line)
        text = (description[1] if description else line).strip()
        heading = LEGACY_VERSION.match(text)
        if heading:
            version = heading[1]
            date = KNOWN_DATE.search(text[heading.end():])
            versions[version].add(date[0] if date else '')
            canonical = VERSION.fullmatch(text)
            if canonical and canonical[3]:
                published.add(version)
        elif text.startswith('## '):
            version = None
        elif text and text != TITLE:
            normalized = ' '.join(LIST_MARKER.sub('', text, count=1).split())
            if normalized:
                notes[version].add(normalized)
    return {
        'versions': [[key, sorted(date for date in dates if date and
                                  not any(other != date and other.startswith(date) for other in dates))]
                     for key, dates in versions.items()],
        'changes': [list(record) for record in sorted(changes, key=lambda value: (value[0] or '', *value[1:]))],
        'notes': [[key, sorted(items)] for key, items in notes.items()],
        'published': sorted(published),
    }


def require_preserved(history, baseline):
    versions, changes, notes = {}, set(), defaultdict(list)
    published = set()
    for heading, entries in history:
        version = heading[0] if heading else None
        if heading:
            versions[version] = heading[1]
            if len(heading) > 2:
                published.add(version)
        for date, change, descriptions in entries:
            changes.add((version, date, change))
            notes[version].extend(' '.join(item.split()) for item in descriptions)
    missing_versions = [key for key, dates in baseline['versions']
                        if key not in versions or (dates and not any(versions[key].startswith(date) for date in dates))]
    missing_changes = [record[2] for record in baseline['changes'] if tuple(record) not in changes]
    missing_publications = set(baseline['published']) - published
    all_notes = [item for items in notes.values() for item in items]
    missing_notes = 0
    for version, lines in baseline['notes']:
        candidates = all_notes if version is None else notes.get(version, ())
        first_words = {line.split(' ', 1)[0] for line in lines}
        by_word = defaultdict(list)
        for candidate in candidates:
            for word in first_words.intersection(candidate.split()):
                by_word[word].append(' ' + candidate + ' ')
        missing_notes += sum(not any(' ' + line + ' ' in candidate
                                     for candidate in by_word[line.split(' ', 1)[0]]) for line in lines)
    c.require(not (missing_versions or missing_changes or missing_notes or missing_publications),
              'changelog-refactoring-history-incomplete',
              details={'versions': missing_versions[:12], 'changes': missing_changes[:12],
                       'missing_descriptions': missing_notes, 'publications': sorted(missing_publications)[:12]})
