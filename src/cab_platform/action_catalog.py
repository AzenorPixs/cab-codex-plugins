"""Référentiels Markdown du catalogue Actions et leur projection PostgreSQL."""

import fcntl
import hashlib
import os
import stat
import re
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.db import transaction

from .action_version import markdown_version
from .core.commands import Refused, require
from .core.models import ActionMarkdown, CatalogAction
from .paths import STATE, private_dir


BUNDLED = Path('/usr/share/cab')
FOLDERS = {'prompt': 'prompts', 'mandat': 'mandats'}
CODE = re.compile(r'[A-Z0-9][A-Z0-9_.:-]{0,79}')
MAX_FILE_BYTES = 2 * 1024 * 1024


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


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
    if (root / '.installed').exists():
        if kind == 'mandat':
            _initialize_mandate_versions(source, root)
        return root
    for relative, path in documents(source):
        target = root / relative
        if not target.exists():
            publish(target, read_file(path), None)
    if (source / 'LICENSE').is_file() and not (root / 'LICENSE').exists():
        publish(root / 'LICENSE', (source / 'LICENSE').read_bytes(), None)
    (root / '.installed').touch()
    if kind == 'mandat':
        (root / '.initial-versions').touch()
    return root


def _initialize_mandate_versions(source: Path, root: Path):
    marker = root / '.initial-versions'
    if marker.exists():
        return
    # Seuls les documents actifs identiques à la version livrée initialement sont complétés.
    for code in ('CAB', 'CABD', 'CABU', 'CCAB', 'CICD', 'CICDF'):
        target = root / (code + '.md')
        supplied = source / target.name
        if not target.is_file() or not supplied.is_file():
            continue
        bundled = read_file(supplied)
        original = bundled.replace(b'Version : 1.0.0\n\n', b'', 1)
        if original != bundled and read_file(target) == original:
            publish(target, bundled, sha256(original))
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


@transaction.atomic
def _project(kind: str, root: Path):
    current = {f.path: f for f in ActionMarkdown.objects.filter(type=kind).defer('content')}
    observed = {}
    changed_versions = {}
    for relative, path in documents(root):
        raw = read_file(path)
        digest = sha256(raw)
        file = current.get(relative)
        if file is None or file.sha256 != digest:
            content = raw.decode('utf-8')
            changed_versions[relative] = markdown_version(content)
            file, _ = ActionMarkdown.objects.update_or_create(
                type=kind, path=relative, defaults={'sha256': digest, 'content': content},
            )
        observed[relative] = file
    ActionMarkdown.objects.filter(pk__in=[file.pk for path, file in current.items() if path not in observed]).delete()
    if 'INDEX.md' not in observed:
        CatalogAction.objects.filter(type=kind).delete()
        return
    actions = {row.code: row for row in CatalogAction.objects.filter(type=kind)}
    for code, label, path, scope, mode in index_rows(kind, observed['INDEX.md'].content):
        if path not in observed or len(label) > 300 or len(scope) > 300 or len(mode) > 20:
            continue
        row = actions.pop(code, None)
        file = observed[path]
        version = changed_versions.get(path)
        if version is None:
            version = row.version if row and row.markdown_id == file.pk else markdown_version(file.content)
        values = {'label': label, 'markdown_id': file.pk, 'scope': scope, 'mode': mode, 'version': version}
        if row is None or any(getattr(row, key) != value for key, value in values.items()):
            CatalogAction.objects.update_or_create(type=kind, code=code, defaults=values)
    CatalogAction.objects.filter(pk__in=[row.pk for row in actions.values()]).delete()


def synchronize():
    with locked():
        for kind in FOLDERS:
            _project(kind, _seed(kind))


def row_data(row, *, content=False):
    result = {
        'type': row.type, 'code': row.code, 'label': row.label, 'scope': row.scope,
        'mode': row.mode, 'version': row.version, 'path': row.markdown.path, 'sha256': row.markdown.sha256,
        'updated': row.markdown.updated.isoformat(),
    }
    if content:
        result['content'] = row.markdown.content
    return result


def rows(kind: str):
    require(kind in FOLDERS, 'action-type-invalid', 400)
    return [row_data(row) for row in CatalogAction.objects.filter(type=kind).select_related('markdown')
            .defer('markdown__content').order_by('code')]


def action(kind: str, code: str):
    require(kind in FOLDERS and bool(CODE.fullmatch(code)), 'action-code-invalid', 400)
    row = CatalogAction.objects.filter(type=kind, code=code).select_related('markdown').first()
    require(row is not None, 'action-not-found', 404)
    return row


def detail(kind: str, code: str):
    synchronize()
    return row_data(action(kind, code), content=True)


def edit(kind: str, code: str, content: str, expected: str):
    raw = content.encode('utf-8')
    require(len(raw) <= MAX_FILE_BYTES and '\x00' not in content, 'action-markdown-invalid', 400)
    require(kind in FOLDERS, 'action-type-invalid', 400)
    with locked():
        root = _seed(kind)
        _project(kind, root)
        row = action(kind, code)
        require(row.markdown.sha256 == expected, 'action-markdown-conflict', 409)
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
    result = [row_data(action('prompt', code), content=True) for code in prompts]
    for code in mandates:
        row = action('mandat', code)
        require(row.mode == 'run', 'action-mandate-outside-run', 400)
        result.append(row_data(row, content=True))
    return result


def create(kind: str, code: str, label: str, content: str, mode: str, scope: str):
    require(kind in FOLDERS and bool(CODE.fullmatch(code)), 'action-code-invalid', 400)
    require(label.strip() and all(symbol not in label + scope for symbol in '|\r\n`'),
            'action-label-invalid', 400)
    require(mode in ('direct', 'piloté') if kind == 'prompt' else mode in ('run', 'host'),
            'action-mode-invalid', 400)
    raw = content.encode('utf-8')
    require(len(raw) <= MAX_FILE_BYTES and '\x00' not in content, 'action-markdown-invalid', 400)
    section = '## Prompts disponibles' if kind == 'prompt' else '## Mandats disponibles'
    with locked():
        root = _seed(kind)
        index = root / 'INDEX.md'
        require(index.is_file(), 'action-index-missing', 409)
        previous = read_file(index)
        lines = previous.decode('utf-8').splitlines(keepends=True)
        require(not any(row[0] == code for row in index_rows(kind, previous.decode('utf-8'))),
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
