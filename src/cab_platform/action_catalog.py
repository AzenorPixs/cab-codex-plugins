"""Référentiels Markdown du catalogue Actions et leur projection PostgreSQL."""

import fcntl
import hashlib
import json
import os
import stat
import re
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.db import transaction

from .action_integrations import PROTECTED_MANDATES, installations_ready_for_purge
from .action_version import VERSION, initial_index_versions, initial_version, markdown_version, with_version
from .core.commands import Refused, require
from .core.models import ActionMarkdown, CatalogAction
from .paths import STATE, private_dir
from .prompt_dispatch import CATALOG_CODE as CODE


BUNDLED = Path('/usr/share/cab')
FOLDERS = {'prompt': 'prompts', 'mandat': 'mandats'}
MAX_FILE_BYTES = 2 * 1024 * 1024
ACTIVE, INACTIVE, DELETED = 'active', 'inactive', 'Delete'
METADATA = re.compile(r'\n<!-- cab-action-metadata (\{[^\r\n]*\}) -->\n?\Z')
WORD = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*")
VERSIONING_PREVIOUS_DOCUMENTS = {
    'prompt': {
        'SCM.md': '7d38e8bdd36f30611ceb4b78f3bc956d1502c1c21b655224c3c06776128f9244',
        'SCMP.md': '7afb1df991f8ba43693ae0f5fba7d2987c2b6075876046303f60d2ba4f665a58',
        'SESSION_COORDINATION.md': '3cbe116aa3a271a87f86b85f943caa6cf8485a69ee6e93f37246ac24b14e9fa1',
    },
    'mandat': {
        'CAB.md': 'aedfa1810cc6a042fb0a382f8c90748f3566a608a97ebc40d9c9aa48243a534f',
        'NV.md': '47faefb59bb377f670f12b14e16d3c7fb19da219dc31ebfce8a168480fab2370',
    },
}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def markdown_metadata(content: str):
    match = METADATA.search(content)
    if match:
        try:
            value = json.loads(match[1])
        except ValueError:
            return None
        if (isinstance(value, dict) and isinstance(value.get('label'), str)
                and isinstance(value.get('scope'), str) and 0 < len(value['label']) <= 275
                and len(value['scope']) <= 300):
            return value['label'], value['scope']
    return None


def documents(directory: Path):
    if not directory.is_dir():
        return
    for parent, folders, files in os.walk(directory, followlinks=False):
        folders[:] = sorted(name for name in folders if not name.startswith('.'))
        for name in sorted(files):
            path = Path(parent, name)
            if path.suffix == '.md' and not name.startswith('.') and stat.S_ISREG(path.lstat().st_mode):
                yield path.relative_to(directory).as_posix(), path


def read_file(path: Path) -> bytes:
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, 'rb') as stream:
            require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), 'action-markdown-path-invalid', 400)
            raw = stream.read(MAX_FILE_BYTES + 1)
        require(len(raw) <= MAX_FILE_BYTES, 'action-markdown-too-large', 400)
        require(b'\0' not in raw, 'action-markdown-invalid', 400)
        raw.decode('utf-8')
    except UnicodeDecodeError:
        raise Refused('action-markdown-invalid-utf8', 400) from None
    return raw


def publish(path: Path, raw: bytes, expected: str | None):
    """Publie en une opération après avoir revérifié la version attendue."""
    require(path.resolve() == path, 'action-markdown-path-invalid', 400)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix='.cab-action-', delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            # Une création atomique protège aussi d’un éditeur arrivé entre-temps.
            if expected is None:
                os.fsync(stream.fileno())
                try:
                    os.link(temporary, path)
                except FileExistsError:
                    raise Refused('action-markdown-conflict', 409) from None
            else:
                flags = path.stat().st_mode & 0o777 if path.is_file() else 0o600
                os.fchmod(stream.fileno(), flags)
                os.fsync(stream.fileno())
                require(path.is_file() and path.resolve() == path and sha256(read_file(path)) == expected,
                        'action-markdown-conflict', 409)
                os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def locked():
    root = private_dir(STATE)
    with (root / '.action-catalog.lock').open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def _seed(kind: str) -> Path:
    folder = FOLDERS[kind]
    root = private_dir(STATE / folder)
    source = BUNDLED / folder
    if not source.is_dir():
        return root
    if not (root / '.installed').exists():
        for relative, path in documents(source):
            target = root / relative
            if not target.exists():
                publish(target, read_file(path), None)
        if (source / 'LICENSE').is_file() and not (root / 'LICENSE').exists():
            publish(root / 'LICENSE', (source / 'LICENSE').read_bytes(), None)
        (root / '.installed').touch()
    if kind == 'mandat':
        for code in ('PROMPT', 'TED', 'NV', 'GIT', 'GITF'):
            _seed_mandate(source, root, code)
    _reset_versions(kind, root)
    for name, previous in VERSIONING_PREVIOUS_DOCUMENTS[kind].items():
        target, bundled = root / name, source / name
        if target.is_file() and bundled.is_file() and sha256(read_file(target)) == previous:
            current = read_file(bundled)
            if sha256(current) != previous:
                publish(target, current, previous)
    return root


def _seed_mandate(source: Path, root: Path, code: str):
    filename = code + '.md'
    bundled = source / filename
    index = root / 'INDEX.md'
    if (not bundled.is_file() or not index.is_file()
            or CatalogAction.objects.filter(type='mandat', code=code, status=DELETED).exists()):
        return
    original = read_file(index)
    content = original.decode('utf-8')
    if any(entry == code for entry, *_ in index_rows('mandat', content)):
        return
    bundled_entry = next((line for _, _, line in _index_entries(
        read_file(source / 'INDEX.md').decode('utf-8'), code)), None)
    if bundled_entry is None:
        return
    lines = content.splitlines(keepends=True)
    for position, _, _ in _index_entries(content, 'CAB'):
        if not (root / filename).exists():
            publish(root / filename, read_file(bundled), None)
        lines[position] = lines[position].rstrip('\n') + '\n'
        lines.insert(position + 1, bundled_entry.rstrip('\n') + '\n')
        publish(index, ''.join(lines).encode(), sha256(original))
        return


def _document_path(root: Path, relative: str) -> Path:
    path = root / relative
    require(path.is_relative_to(root) and path.resolve() == path and path.suffix == '.md'
            and not any(part.startswith('.') for part in path.relative_to(root).parts),
            'action-markdown-path-invalid', 400)
    return path


def _reset_versions(kind: str, root: Path):
    marker = root / '.version-policy-001'
    index = root / 'INDEX.md'
    if marker.exists() or not index.is_file():
        return
    raw_index = read_file(index)
    content = raw_index.decode('utf-8')
    for relative in {row[2] for row in index_rows(kind, content)}:
        path = _document_path(root, relative)
        if not path.is_file():
            continue
        old = read_file(path)
        updated = initial_version(old.decode('utf-8')).encode('utf-8')
        if updated != old:
            publish(path, updated, sha256(old))
    if kind == 'prompt':
        updated = initial_index_versions(content).encode('utf-8')
        if updated != raw_index:
            publish(index, updated, sha256(raw_index))
    marker.touch()


def index_rows(kind: str, content: str):
    section = '## Prompts disponibles' if kind == 'prompt' else '## Mandats disponibles'
    active = False
    for line in content.splitlines():
        if line.startswith('## '):
            if active:
                return
            active = line.strip() == section
        if not active or not line.startswith('|'):
            continue
        cells = [cell.strip().strip('`') for cell in line.strip().strip('|').split('|')]
        if len(cells) < 3 or not CODE.fullmatch(cells[0]) or not cells[2].endswith('.md'):
            continue
        code, label, path, *metadata = cells
        if kind == 'prompt':
            scope = ''
            mode = 'piloté' if 'piloté' in label or code == 'ACSP' else 'direct'
        else:
            scope, mode = metadata if len(metadata) == 2 else ('', 'run')
        yield code, label, path, scope, mode


def _trash_file(kind: str, code: str) -> Path:
    return STATE / 'action-trash' / FOLDERS[kind] / (code + '.md')


def _index_entries(content: str, code: str):
    section = ''
    for number, line in enumerate(content.splitlines(keepends=True)):
        if line.startswith('## '):
            section = line.strip()
        if section not in ('## Prompts disponibles', '## Mandats disponibles',
                           '## Versions des sept prompts de codage — état courant'):
            continue
        if line.startswith('|') and line.split('|', 2)[1].strip().strip('`') == code:
            yield number, section, line


def _archive_entries(root: Path, kind: str, code: str):
    index = root / 'INDEX.md'
    raw = read_file(index)
    content = raw.decode('utf-8')
    entries = list(_index_entries(content, code))
    if not entries:
        return
    record = _trash_file(kind, code).with_suffix('.index.json')
    payload = json.dumps({section: line for _, section, line in entries}, ensure_ascii=False).encode('utf-8')
    if record.is_file():
        require(read_file(record) == payload, 'action-trash-index-conflict', 409)
    else:
        publish(record, payload, None)
    removed = {number for number, _, _ in entries}
    remaining = ''.join(line for number, line in enumerate(content.splitlines(keepends=True)) if number not in removed)
    publish(index, remaining.encode('utf-8'), sha256(raw))


def _restore_entries(root: Path, kind: str, code: str):
    record = _trash_file(kind, code).with_suffix('.index.json')
    require(record.is_file(), 'action-trash-index-conflict', 409)
    entries = json.loads(read_file(record))
    index = root / 'INDEX.md'
    raw = read_file(index)
    content = raw.decode('utf-8')
    existing = {section: line for _, section, line in _index_entries(content, code)}
    lines = content.splitlines(keepends=True)
    for section, entry in entries.items():
        if section in existing:
            require(existing[section] == entry, 'action-trash-index-conflict', 409)
            continue
        try:
            start = next(i for i, line in enumerate(lines) if line.strip() == section)
            end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith('|'))
        except StopIteration:
            raise Refused('action-trash-index-conflict', 409) from None
        while end < len(lines) and lines[end].startswith('|'):
            end += 1
        if not lines[end - 1].endswith('\n'):
            lines[end - 1] += '\n'
        lines.insert(end, entry.rstrip('\n') + '\n')
    restored = ''.join(lines).encode('utf-8')
    if restored != raw:
        publish(index, restored, sha256(raw))
    return record


def _retire(row):
    document = row.markdown
    row.trash_path = document.path
    row.status = DELETED
    row.markdown = None
    row.label = row.scope = row.mode = row.version = ''
    row.word_count = row.token_count = None
    row.save(update_fields=['trash_path', 'status', 'markdown', 'label', 'scope', 'mode', 'version',
                            'word_count', 'token_count'])
    document.delete()


def _transfer(source: Path, target: Path):
    require(source.resolve() == source and target.resolve() == target,
            'action-markdown-path-invalid', 400)
    raw = read_file(source)
    try:
        publish(target, raw, None)
    except Refused as error:
        if error.code != 'action-markdown-conflict' or read_file(target) != raw:
            raise
    require(read_file(source) == raw, 'action-markdown-conflict', 409)
    source.unlink()


@transaction.atomic
def _project(kind: str, root: Path):
    actions = {row.code: row for row in CatalogAction.objects.filter(type=kind)
               .select_related('markdown').defer('markdown__content')}
    excluded = set()
    for row in actions.values():
        stored = _trash_file(kind, row.code)
        if row.status == DELETED:
            if stored.is_file():
                excluded.add(row.trash_path)
            elif _document_path(root, row.trash_path).is_file():
                _trash_file(kind, row.code).with_suffix('.index.json').unlink(missing_ok=True)
                row.status = INACTIVE
                row.trash_path = ''
                row.save(update_fields=['status', 'trash_path'])
        elif row.markdown and stored.is_file() and not _document_path(root, row.markdown.path).exists():
            _archive_entries(root, kind, row.code)
            _retire(row)
            excluded.add(row.trash_path)

    current = {f.path: f for f in ActionMarkdown.objects.filter(type=kind).defer('content')}
    observed = {}
    changed_versions = {}
    for relative, path in documents(root):
        if relative in excluded:
            continue
        raw = read_file(path)
        digest = sha256(raw)
        file = current.get(relative)
        if file is None or file.sha256 != digest:
            content = raw.decode('utf-8')
            changed_versions[relative] = markdown_version(content), markdown_metadata(content)
            file, _ = ActionMarkdown.objects.update_or_create(
                type=kind, path=relative, defaults={'sha256': digest, 'content': content},
            )
        observed[relative] = file

    if 'INDEX.md' in observed:
        for code, label, path, scope, mode in index_rows(kind, observed['INDEX.md'].content):
            if path not in observed or len(label) > 300 or len(scope) > 300 or len(mode) > 20:
                continue
            row = actions.pop(code, None)
            if row and row.status == DELETED:
                continue
            file = observed[path]
            if version_info := changed_versions.get(path):
                version, metadata = version_info
            elif row and row.markdown_id == file.pk and 'INDEX.md' not in changed_versions:
                version, metadata = row.version, (row.label, row.scope)
            else:
                version, metadata = markdown_version(file.content), markdown_metadata(file.content)
            if metadata is not None:
                label, scope = metadata
            values = {'label': label, 'markdown_id': file.pk, 'scope': scope, 'mode': mode,
                      'version': version if VERSION.fullmatch(version) else ''}
            if path in changed_versions or row is None or row.markdown_id != file.pk:
                values.update(word_count=None, token_count=None)
            if row is None or any(getattr(row, key) != value for key, value in values.items()):
                CatalogAction.objects.update_or_create(type=kind, code=code, defaults=values)
    stale = CatalogAction.objects.filter(pk__in=[row.pk for row in actions.values() if row.status != DELETED])
    for row in stale.filter(installations__isnull=False).distinct().select_related('markdown'):
        if row.markdown and row.markdown.path not in observed and (
                CatalogAction.objects.filter(markdown=row.markdown).count() == 1):
            if (root / 'INDEX.md').is_file():
                _archive_entries(root, kind, row.code)
            _retire(row)
        elif row.status == ACTIVE:
            row.status = INACTIVE
            row.save(update_fields=['status'])
    stale.filter(installations__isnull=True).delete()
    ActionMarkdown.objects.filter(pk__in=[file.pk for path, file in current.items() if path not in observed]).delete()


def _refresh_counts():
    pending = CatalogAction.objects.filter(markdown__isnull=False, word_count__isnull=True)
    for pk, content in pending.values_list('pk', 'markdown__content').iterator(chunk_size=16):
        markdown = METADATA.sub('', content)
        word_count = sum(1 for _ in WORD.finditer(markdown))
        token_count = (len(markdown.encode('utf-8')) + 3) // 4
        pending.filter(pk=pk).update(word_count=word_count, token_count=token_count)


def synchronize(*, refresh_counts=False):
    with locked():
        for kind in FOLDERS:
            _project(kind, _seed(kind))
        if refresh_counts:
            _refresh_counts()


def row_data(row, *, content=False):
    protected = row.type == 'mandat' and row.code in PROTECTED_MANDATES
    integration = None
    if row.type == 'mandat' and not protected:
        expected = 'INSTALLED' if row.status == ACTIVE else 'ABSENT'
        installation_states = set(row.installations.values_list('state', flat=True))
        if 'CONFLICT' in installation_states:
            integration = 'conflict'
        elif installation_states - {expected}:
            integration = 'pending'
    if row.status == DELETED:
        result = {
            'type': row.type, 'code': row.code, 'status': row.status, 'path': row.trash_path,
            'protected': protected, 'integration': integration,
            'label': '', 'scope': '', 'mode': '', 'version': '', 'sha256': '', 'updated': None,
            'word_count': None, 'token_count': None,
        }
        if content:
            path = _trash_file(row.type, row.code)
            require(path.is_file(), 'action-trash-file-missing', 409)
            markdown = read_file(path).decode('utf-8')
            result.update(content=markdown, version=markdown_version(markdown))
        return result
    result = {
        'type': row.type, 'code': row.code, 'label': row.label, 'scope': row.scope, 'status': row.status,
        'mode': row.mode, 'version': row.version, 'path': row.markdown.path, 'protected': protected, 'integration': integration, 'sha256': row.markdown.sha256,
        'updated': row.markdown.updated.isoformat(),
        'word_count': row.word_count, 'token_count': row.token_count,
    }
    if content:
        result['content'] = row.markdown.content
    return result


def rows(kind: str):
    require(kind in FOLDERS, 'action-type-invalid', 400)
    return [row_data(row) for row in CatalogAction.objects.filter(type=kind, markdown__isnull=False)
            .exclude(status=DELETED).select_related('markdown').defer('markdown__content').order_by('code')]


def trash():
    return [row_data(row) for row in CatalogAction.objects.filter(status=DELETED).order_by('type', 'code')]


def action(kind: str, code: str):
    require(kind in FOLDERS and bool(CODE.fullmatch(code)), 'action-code-invalid', 400)
    row = CatalogAction.objects.filter(type=kind, code=code).select_related('markdown').first()
    require(row is not None, 'action-not-found', 404)
    return row


def active_prompt(code: str):
    """Lit une seule révision de la projection sans resynchroniser le catalogue."""
    row = action('prompt', code)
    require(row.status == ACTIVE and row.markdown is not None, 'action-not-active', 409)
    result = row_data(row, content=True)
    require(sha256(result['content'].encode('utf-8')) == result['sha256'], 'prompt-revision-invalid', 409)
    return result


def detail(kind: str, code: str):
    synchronize()
    return row_data(action(kind, code), content=True)


TRANSITIONS = {
    'disable': (ACTIVE, INACTIVE), 'enable': (INACTIVE, ACTIVE),
    'delete': (INACTIVE, DELETED), 'restore': (DELETED, INACTIVE),
}


def transition(kind: str, code: str, operation: str):
    require(kind in FOLDERS and operation in TRANSITIONS, 'action-transition-invalid', 400)
    if operation in ('disable', 'delete'):
        require(kind != 'mandat' or code not in PROTECTED_MANDATES, 'action-mandate-protected', 409)
    with locked():
        root = _seed(kind)
        _project(kind, root)
        before, after = TRANSITIONS[operation]
        with transaction.atomic():
            row = action(kind, code)
            require(row.status == before, 'action-status-conflict', 409)
            if operation == 'delete':
                require(CatalogAction.objects.filter(markdown=row.markdown).count() == 1,
                        'action-markdown-shared', 409)
                source = _document_path(root, row.markdown.path)
                target = _trash_file(kind, code)
                private_dir(target.parent)
                require(sha256(read_file(source)) == row.markdown.sha256, 'action-markdown-conflict', 409)
                _transfer(source, target)
                _archive_entries(root, kind, code)
                _retire(row)
                _project(kind, root)
            elif operation == 'restore':
                _restore_entries(root, kind, code)
                target = _document_path(root, row.trash_path)
                _transfer(_trash_file(kind, code), target)
                _project(kind, root)
            else:
                row.status = after
                row.save(update_fields=['status'])
        return row_data(action(kind, code))


def _purge_snapshot(kind: str, code: str):
    require(kind != 'mandat' or code not in PROTECTED_MANDATES, 'action-mandate-protected', 409)
    row = action(kind, code)
    require(row.status == DELETED and row.markdown_id is None, 'action-status-conflict', 409)
    root = STATE / FOLDERS[kind]
    source = _document_path(root, row.trash_path)
    index = _document_path(root, 'INDEX.md')
    require(not source.exists() and not (index.is_file() and any(
        _index_entries(read_file(index).decode('utf-8'), code))), 'action-purge-source-conflict', 409)

    stored = _trash_file(kind, code)
    files = {}
    for key, path in (('markdown', stored), ('index', stored.with_suffix('.index.json'))):
        require(path.resolve() == path, 'action-markdown-path-invalid', 400)
        try:
            files[key] = (path, sha256(read_file(path)))
        except FileNotFoundError:
            continue

    projection = ActionMarkdown.objects.filter(type=kind, path=row.trash_path,
                                                catalogaction__isnull=True).first()
    installations = installations_ready_for_purge(row)
    snapshot = sha256(json.dumps([
        kind, code, row.pk, row.trash_path, installations,
        [(key, digest) for key, (_, digest) in files.items()],
        [projection.pk, projection.sha256] if projection else None,
    ]).encode('utf-8'))
    return row, files, projection, installations, snapshot


def purge_preview(kind: str, code: str):
    with locked():
        row, files, projection, installations, snapshot = _purge_snapshot(kind, code)
        items = [{'kind': 'catalog', 'name': row.code}]
        if installations:
            items.append({'kind': 'installations', 'name': str(len(installations))})
        if projection:
            items.append({'kind': 'projection', 'name': row.trash_path})
        items.extend({'kind': key, 'name': path.name} for key, (path, _) in files.items())
        return {'type': row.type, 'code': row.code, 'items': items, 'preview': snapshot}


def purge(kind: str, code: str, preview: str):
    with locked(), transaction.atomic():
        row, files, projection, installations, snapshot = _purge_snapshot(kind, code)
        require(snapshot == preview, 'action-purge-preview-stale', 409)
        for path, digest in files.values():
            try:
                require(path.resolve() == path and sha256(read_file(path)) == digest,
                        'action-purge-preview-stale', 409)
                path.unlink()
            except FileNotFoundError:
                raise Refused('action-purge-preview-stale', 409) from None
            except OSError:
                raise Refused('action-purge-file-error', 409) from None
        if projection:
            projection.delete()
        if installations:
            row.installations.all().delete()
        row.delete()
    return {'purged': True}


def _checked_version(content: str, *, initialize=False) -> str:
    version = markdown_version(content)
    if not version and initialize:
        return initial_version(content)
    require(bool(VERSION.fullmatch(version)), 'action-version-invalid', 400)
    return content


def edit(kind: str, code: str, content: str | None, expected: str, *,
         version: str | None = None, metadata: tuple[str, str] | None = None):
    require(kind in FOLDERS, 'action-type-invalid', 400)
    if version is not None:
        require(bool(VERSION.fullmatch(version)), 'action-version-invalid', 400)
    if metadata is not None:
        label, scope = metadata
        require(bool(label.strip()) and len(label) <= 275 and len(scope) <= 300
                and not any(symbol in label + scope for symbol in '\r\n\x00'),
                'action-label-invalid', 400)
    with locked():
        root = _seed(kind)
        _project(kind, root)
        row = action(kind, code)
        require(row.status != DELETED, 'action-status-conflict', 409)
        require(row.markdown.sha256 == expected, 'action-markdown-conflict', 409)
        original = row.markdown.content
        body = METADATA.sub('', original if content is None else content)
        if version is not None:
            body = with_version(body, version)
        body = _checked_version(body)
        values = metadata if metadata is not None else markdown_metadata(original)
        if values is not None:
            record = json.dumps(dict(zip(('label', 'scope'), values)), ensure_ascii=False)
            record = record.replace('<', '\\u003c').replace('>', '\\u003e')
            body += f'\n<!-- cab-action-metadata {record} -->\n'
        raw = body.encode('utf-8')
        require(len(raw) <= MAX_FILE_BYTES and '\x00' not in body, 'action-markdown-invalid', 400)
        try:
            publish(root / row.markdown.path, raw, expected)
        except Refused:
            _project(kind, root)
            raise
        _project(kind, root)
        return row_data(action(kind, code), content=True)


def selection(prompts: list[str], mandates: list[str], *, require_prompt=True):
    require(isinstance(prompts, list) and isinstance(mandates, list) and
            len(prompts) + len(mandates) <= 32 and
            all(isinstance(code, str) and CODE.fullmatch(code) for code in [*prompts, *mandates]) and
            len(set(prompts)) == len(prompts) and len(set(mandates)) == len(mandates),
            'action-selection-invalid', 400)
    require(prompts or not require_prompt, 'action-prompt-required', 400)
    synchronize()
    result = []
    for kind, codes in (('prompt', prompts), ('mandat', mandates)):
        for code in codes:
            row = action(kind, code)
            require(row.status == ACTIVE, 'action-not-active', 409)
            require(bool(row.version), 'action-version-invalid', 409)
            if kind == 'mandat':
                require(row.mode == 'run', 'action-mandate-outside-run', 400)
            result.append(row_data(row, content=True))
    return result


def create(kind: str, code: str, label: str, content: str, mode: str, scope: str):
    require(kind in FOLDERS and bool(CODE.fullmatch(code)), 'action-code-invalid', 400)
    require(label.strip() and all(symbol not in label + scope for symbol in '|\r\n`'),
            'action-label-invalid', 400)
    require(mode in ('direct', 'piloté') if kind == 'prompt' else mode in ('run', 'host'),
            'action-mode-invalid', 400)
    raw = _checked_version(content, initialize=True).encode('utf-8')
    require(len(raw) <= MAX_FILE_BYTES and '\x00' not in content, 'action-markdown-invalid', 400)
    section = '## Prompts disponibles' if kind == 'prompt' else '## Mandats disponibles'
    with locked():
        root = _seed(kind)
        index = root / 'INDEX.md'
        require(index.is_file(), 'action-index-missing', 409)
        previous = read_file(index)
        lines = previous.decode('utf-8').splitlines(keepends=True)
        require(not CatalogAction.objects.filter(type=kind, code=code, status=DELETED).exists()
                and not any(row[0] == code for row in index_rows(kind, previous.decode('utf-8'))),
                'action-code-used', 409)
        try:
            start = next(i for i, line in enumerate(lines) if line.strip() == section)
            end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith('|'))
            while end < len(lines) and lines[end].startswith('|'):
                end += 1
        except StopIteration:
            raise Refused('action-index-invalid', 409) from None
        name = code + '.md'
        target = root / name
        if target.exists():
            require(read_file(target) == raw, 'action-code-used', 409)
        else:
            publish(target, raw, None)
        scope_cells = f' {scope} | {mode} |' if kind == 'mandat' else ''
        indexed_label = label if kind == 'mandat' or mode == 'direct' else label + ' — piloté'
        if not lines[end - 1].endswith('\n'):
            lines[end - 1] += '\n'
        lines.insert(end, f'| `{code}` | {indexed_label} | `{name}` |{scope_cells}\n')
        publish(index, ''.join(lines).encode('utf-8'), sha256(previous))
        _project(kind, root)
        return row_data(action(kind, code), content=True)


def native_cadrage(text: str, actions: list[dict], transmitted: list[str]) -> tuple[str, list[str]]:
    hashes = list(transmitted)
    sections = []
    for entry in actions:
        key = f"{entry['type']}:{entry['code']}:{entry['sha256']}"
        if key in hashes:
            continue
        hashes.append(key)
        sections.append(f"### {entry['type'].capitalize()} {entry['code']} ({entry['sha256']})\n\n{entry['content']}")
    if sections:
        text = text + '\n\n## Cadrage du catalogue CAB\n\n' + '\n\n'.join(sections)
    require(len(text) <= 200000, 'action-context-too-large', 400)
    return text, hashes
