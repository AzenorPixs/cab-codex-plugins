"""Export Markdown confirmé à partir des fichiers actifs du catalogue."""

import difflib
import json
import os
import pwd
import re
import secrets
import subprocess
import sys
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path

from django.db import transaction
from django.utils import timezone

from . import action_catalog as catalog
from .core import commands
from .core.models import ActionMarkdown, CatalogAction, Configuration, GitFileReservation, Project
from .paths import STATE, private_dir
from .project_templates import EXPORT_TEMPLATE_FILES, export_template_documents
from .preexisting_git import git_guard


ACTION_FAMILIES = ('prompt', 'mandat')
FAMILY_DIRS = {'prompt': 'prompts', 'mandat': 'mandates', 'template': 'templates'}
FOLDER_TICKET_PREFIX = 'action-export-folder-'
FOLDER_TICKET_AGE = timedelta(seconds=90)


def default_template_destination(actor):
    root = (Project.objects.filter(identifier='cab', creation_state='READY')
            .values_list('root', flat=True).first())
    if root is not None:
        target = Path(root) / 'integrations' / 'templates'
        if target.is_dir():
            try:
                _target(actor, str(target), create=False)
            except commands.Refused:
                pass
            else:
                return str(target)
    return str(STATE / 'exports' / 'templates')


def settings(actor, destination=None, destinations=None):
    commands.require(actor.role == 'admin', 'administrator-required', 403)
    key = 'action-export-' + str(actor.pk)
    if destination is not None or destinations is not None:
        with transaction.atomic():
            row, _ = Configuration.objects.select_for_update().get_or_create(key=key, defaults={'value': {}})
            saved = dict(row.value)
            previous = saved.get('destinations', {})
            if destinations is None:
                _target(actor, destination)
                saved = {'destination': destination}
                selected = {}
            else:
                commands.require(destination is None and set(ACTION_FAMILIES) <= destinations.keys() <= FAMILY_DIRS.keys(),
                                 'action-export-destination-invalid', 400)
                selected = dict(destinations)
            if 'template' in previous:
                selected.setdefault('template', previous['template'])
            roots = [_target(actor, path, create=False)[0] for path in selected.values()]
            commands.require(len(set(roots)) == len(roots), 'action-export-destination-conflict', 400)
            row.value = {**saved, 'destinations': selected}
            row.save(update_fields=['value', 'updated'])
    else:
        row = Configuration.objects.filter(pk=key).first()
    saved = row.value if row else {}
    common = saved.get('destination', str(STATE / 'exports'))
    configured = saved.get('destinations', {})
    active = {kind: configured.get(kind, str(Path(common) / FAMILY_DIRS[kind])) for kind in ACTION_FAMILIES}
    active['template'] = configured.get('template') or default_template_destination(actor)
    return {'destination': common, 'destinations': active,
            'templates': [{'name': name, 'label': label} for name, label in EXPORT_TEMPLATE_FILES.items()]}


def _target(actor, destination, *, create=True):
    commands.require(actor.role == 'admin', 'administrator-required', 403)
    commands.require(0 < len(destination) <= 1500 and '\0' not in destination,
                     'action-export-destination-invalid', 400)
    root = Path(destination)
    try:
        canonical = root.is_absolute() and root.resolve() == root
    except (OSError, RuntimeError):
        canonical = False
    commands.require(canonical, 'action-export-destination-invalid', 400)
    exports = STATE / 'exports'
    if root == exports or root.is_relative_to(exports):
        commands.require(not root.exists() or root.is_dir(), 'action-export-destination-invalid', 400)
        if create:
            private_dir(exports)
            private_dir(root)
        return root, None
    projects = Project.objects.filter(creation_state='READY').order_by('root')
    selected = max((p for p in projects if root.is_relative_to(p.root)), key=lambda p: len(p.root), default=None)
    existing = next((path for path in (root, *root.parents) if path.exists()), root)
    commands.require(selected is not None and selected.owner_uid != 0 and existing.is_dir()
                     and (not create or root == existing)
                     and not any(part.startswith('.') for part in root.relative_to(selected.root).parts),
                     'action-export-project-required', 400)
    return root, selected


def _as_owner(project, script, packet, *, error='action-export-write-failed'):
    account = {}
    if project and os.geteuid() != project.owner_uid:
        user = pwd.getpwuid(project.owner_uid)
        account = {'user': user.pw_uid, 'group': project.owner_gid or user.pw_gid,
                   'extra_groups': os.getgrouplist(user.pw_name, user.pw_gid)}
    outcome = subprocess.run([sys.executable, '-c', script], input=json.dumps(packet),
                             text=True, capture_output=True, timeout=8, cwd='/', **account)
    commands.require(outcome.returncode == 0, error, 409)
    return outcome.stdout


READ = '''
import json, os, pathlib, sys
result = {}
for name in json.load(sys.stdin):
    path = pathlib.Path(name)
    if path.resolve() != path or (path.exists() and not path.is_file()):
        sys.exit(2)
    try:
        with open(path, encoding='utf-8', newline='') as stream:
            content = stream.read(2097153)
    except FileNotFoundError:
        continue
    if len(content) > 2097152:
        sys.exit(2)
    result[name] = content
json.dump(result, sys.stdout)
'''

WRITE = '''
import hashlib, json, os, pathlib, stat, sys, tempfile
name, content, expected = json.load(sys.stdin)
target = pathlib.Path(name)
if target.resolve() != target:
    sys.exit(2)
target.parent.mkdir(parents=True, exist_ok=True)
with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
    temporary = pathlib.Path(stream.name)
    try:
        stream.write(content.encode('utf-8'))
        stream.flush()
        if expected is None:
            os.fchmod(stream.fileno(), 0o644)
            os.fsync(stream.fileno())
            os.link(temporary, target)
        else:
            if target.resolve() != target or not stat.S_ISREG(target.lstat().st_mode):
                sys.exit(2)
            if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
                sys.exit(2)
            os.fchmod(stream.fileno(), target.stat().st_mode & 0o777)
            os.fsync(stream.fileno())
            os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
'''


@dataclass(frozen=True)
class ExportDocument:
    path: str
    content: str
    sha256: str


EXPLORE = '''
import errno, json, os, stat, sys
from contextlib import ExitStack
from pathlib import Path

root, paths, read = json.load(sys.stdin)
directory = os.O_DIRECTORY | os.O_NOFOLLOW
missing = (errno.ENOENT, errno.ENOTDIR, errno.ELOOP, errno.EACCES)
result = {}
for relative in paths:
    parts = Path(root, relative).parts
    try:
        with ExitStack() as stack:
            parent = None
            for name in parts[:-1]:
                parent = os.open(name, directory, dir_fd=parent)
                stack.callback(os.close, parent)
            info = os.stat(parts[-1], dir_fd=parent, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode):
                continue
            if read:
                fd = os.open(parts[-1], os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
                with os.fdopen(fd, 'rb') as stream:
                    if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                        continue
                    content = stream.read(2097153)
                if len(content) > 2097152:
                    sys.exit(2)
                result[relative] = content.decode('utf-8')
            else:
                result[relative] = info.st_size
    except OSError as error:
        if error.errno not in missing:
            raise
json.dump(result, sys.stdout)
'''


def explore(actor, kind, destination, path=None):
    root, project = _target(actor, destination, create=False)
    corpus = ActionMarkdown.objects.filter(type=kind)
    if path is not None:
        corpus = corpus.filter(path=path)
    paths = [name for name in corpus.order_by('path').values_list('path', flat=True)
             if not Path(name).is_absolute() and Path(name).suffix == '.md'
             and not any(part.startswith('.') for part in Path(name).parts)]
    try:
        result = json.loads(_as_owner(project, EXPLORE, [str(root), paths, path is not None],
                                      error='action-export-read-failed')) if paths else {}
    except (OSError, subprocess.TimeoutExpired):
        raise commands.Refused('action-export-read-failed', 409) from None
    if path is not None:
        commands.require(path in result, 'action-export-file-unavailable', 404)
        return {'path': path, 'content': result[path]}
    return {'destination': str(root), 'files': [{'path': name, 'size': size} for name, size in result.items()]}


def issue_folder_ticket(actor, kind, destination):
    root, project = _target(actor, destination, create=False)
    if root == STATE / 'exports' / FAMILY_DIRS[kind] and not root.is_dir():
        root, project = _target(actor, str(root))
    commands.require(root.is_dir(), 'action-export-folder-missing', 404)
    token = secrets.token_hex(32)
    Configuration.objects.filter(key__startswith=FOLDER_TICKET_PREFIX,
                                 updated__lt=timezone.now() - FOLDER_TICKET_AGE).delete()
    Configuration.objects.create(key=FOLDER_TICKET_PREFIX + catalog.sha256(token.encode()),
                                 value={'destination': str(root), 'private': project is None})
    return {'uri': f'cab-export-folder://open/{token}'}


def redeem_folder_ticket(peer, token):
    commands.require(peer and peer.get('uid', 0) > 0, 'action-export-local-desktop-required', 403)
    commands.require(re.fullmatch(r'[0-9a-f]{64}', token), 'action-export-folder-ticket-invalid', 400)
    key = FOLDER_TICKET_PREFIX + catalog.sha256(token.encode())
    with transaction.atomic():
        ticket = Configuration.objects.select_for_update().filter(
            pk=key, updated__gte=timezone.now() - FOLDER_TICKET_AGE,
        ).first()
        commands.require(ticket is not None, 'action-export-folder-ticket-unavailable', 404)
        value = ticket.value
        ticket.delete()
    path = Path(value['destination'])
    commands.require(path.is_dir() and path.resolve() == path, 'action-export-folder-missing', 404)
    return value


def _public_index(content: str, deleted: set[str]) -> str:
    if not deleted:
        return content
    result = []
    catalogue = False
    for line in content.splitlines(keepends=True):
        if line.startswith('## '):
            catalogue = line.strip() in ('## Prompts disponibles', '## Mandats disponibles',
                                         '## Versions des sept prompts de codage — état courant')
        if catalogue and line.startswith('|') and line.split('|', 2)[1].strip().strip('`') in deleted:
            continue
        result.append(line)
    return ''.join(result)


def _plan(root, project, kind, mode, codes, *, include_index=True):
    commands.require(kind in catalog.FOLDERS and mode in ('selection', 'revised', 'all'),
                     'action-export-selection-invalid', 400)
    commands.require(mode != 'selection' or bool(codes), 'action-export-selection-invalid', 400)
    corpus = ActionMarkdown.objects.filter(type=kind).order_by('path')
    if mode == 'selection':
        actions = [catalog.action(kind, code) for code in codes]
        commands.require(all(action.status != catalog.DELETED for action in actions),
                         'action-export-deleted', 409)
        selected = [action.markdown_id for action in actions]
        if include_index and any(
            not (catalog.BUNDLED / catalog.FOLDERS[kind] / action.markdown.path).is_file()
            for action in actions
        ):
            selected += list(corpus.filter(path='INDEX.md').values_list('pk', flat=True))
        corpus = corpus.filter(pk__in=selected)
    files = []
    deleted = set(CatalogAction.objects.filter(type=kind, status=catalog.DELETED).values_list('code', flat=True))
    for file in corpus:
        if file.path == 'INDEX.md' and deleted:
            content = _public_index(file.content, deleted)
            file = ExportDocument(file.path, content, catalog.sha256(content.encode('utf-8')))
        path = root / file.path
        commands.require(path.is_relative_to(root) and path.resolve() == path
                         and not any(part.startswith('.') for part in Path(file.path).parts),
                         'action-export-destination-invalid', 400)
        bundled = catalog.BUNDLED / catalog.FOLDERS[kind] / file.path
        baseline = catalog.sha256(catalog.read_file(bundled)) if bundled.is_file() else None
        if mode != 'revised' or baseline != file.sha256:
            files.append((file, path, baseline))
    return _compare_export_files(project, files)


def _template_plan(root, project, selection):
    commands.require(selection is None or selection in EXPORT_TEMPLATE_FILES,
                     'action-export-template-invalid', 400)
    files = []
    for name, content, bundled in export_template_documents(selection):
        path = root / name
        commands.require(path.resolve() == path, 'action-export-destination-invalid', 400)
        document = ExportDocument(name, content, catalog.sha256(content.encode('utf-8')))
        files.append((document, path, catalog.sha256(bundled.encode('utf-8'))))
    return _compare_export_files(project, files)


def _compare_export_files(project, files):
    if project:
        originals = json.loads(_as_owner(project, READ, [str(path) for _, path, _ in files]))
    else:
        originals = {str(path): catalog.read_file(path).decode('utf-8') for _, path, _ in files if path.is_file()}
    result = []
    for file, path, baseline in files:
        current = originals.get(str(path))
        existing = catalog.sha256(current.encode('utf-8')) if current is not None else None
        if existing != file.sha256:
            result.append((file, path, existing, existing is not None and existing != baseline, current or ''))
    return result, {path for _, path, _ in files}


def export(actor, body):
    families = body.families
    if families is None:
        commands.require(body.type is not None, 'action-export-selection-invalid', 400)
        kinds = ACTION_FAMILIES if body.type == 'both' else (body.type,)
    else:
        commands.require(body.type is None and body.destination is None
                         and 1 <= len(families) == len(set(families)),
                         'action-export-selection-invalid', 400)
        kinds = tuple(kind for kind in FAMILY_DIRS if kind in families)
    commands.require(body.template is None or 'template' in kinds, 'action-export-template-invalid', 400)
    action_selection = body.action_selection
    if action_selection is not None:
        selected_families = set(kinds).intersection(ACTION_FAMILIES)
        commands.require(families is not None and action_selection.keys() == selected_families
                         and body.mode == 'all' and not body.codes and not body.mandate_codes,
                         'action-export-selection-invalid', 400)
    legacy = body.destination is not None
    if legacy:
        commands.require(body.destinations is None, 'action-export-destination-invalid', 400)
        root, project = _target(actor, body.destination)
        targets = {kind: (root / FAMILY_DIRS[kind] if body.type == 'both' else root, project)
                   for kind in kinds}
    else:
        commands.require(body.destinations is not None and set(kinds) <= body.destinations.keys(),
                         'action-export-destination-invalid', 400)
        targets = {kind: _target(actor, body.destinations[kind], create=False) for kind in kinds}
        commands.require(len({root for root, _ in targets.values()}) == len(targets),
                         'action-export-destination-conflict', 400)
    if any(kind in ACTION_FAMILIES for kind in kinds):
        catalog.synchronize()
    with git_guard():
        plan = []
        planned_paths = set()
        for kind, (root, project) in targets.items():
            if kind == 'template':
                changes, paths = _template_plan(root, project, body.template)
            elif action_selection is not None:
                code = action_selection[kind]
                mode, codes = ('all', []) if code is None else ('selection', [code])
                changes, paths = _plan(root, project, kind, mode, codes, include_index=False)
            else:
                separate_mandates = kind == 'mandat' and (families is not None or body.type == 'both')
                codes = body.mandate_codes if separate_mandates else body.codes
                changes, paths = _plan(root, project, kind, body.mode, codes)
            commands.require(planned_paths.isdisjoint(paths), 'action-export-destination-conflict', 400)
            planned_paths.update(paths)
            for file, path, expected, conflict, current in changes:
                relative = path.relative_to(root).as_posix()
                if len(kinds) > 1:
                    relative = f'{FAMILY_DIRS[kind]}/{relative}'
                plan.append((relative, file, path, project, expected, conflict, current))
        selection = body.type if families is None else [kinds, body.template]
        if action_selection is not None:
            selection = [selection, sorted(action_selection.items())]
        digest = commands.digest([
            selection,
            body.mode, [(kind, str(root)) for kind, (root, _) in targets.items()],
            [(relative, str(path), file.sha256, expected) for relative, file, path, _, expected, _, _ in plan],
        ])
        if not body.preview:
            return {'preview': digest, 'files': [
                {'path': relative, 'state': 'conflict' if conflict else 'create' if expected is None else 'update',
                 'diff': ''.join(difflib.unified_diff(current.splitlines(keepends=True),
                    file.content.splitlines(keepends=True), fromfile=str(path), tofile=relative))}
                for relative, file, path, _, expected, conflict, current in plan
            ]}
        commands.require(body.preview == digest, 'action-export-preview-stale', 409)
        if not legacy:
            for root, project in targets.values():
                if project is None and not root.is_dir():
                    _target(actor, str(root))
        results = []
        for relative, file, path, project, expected, conflict, _ in plan:
            if conflict and relative not in body.overwrite:
                state = 'conflict'
            elif project and GitFileReservation.objects.filter(
                project=project, path=str(path.relative_to(project.root)), active=True,
            ).exists():
                state = 'reserved'
            else:
                try:
                    if project:
                        _as_owner(project, WRITE, [str(path), file.content, expected])
                    else:
                        catalog.publish(path, file.content.encode('utf-8'), expected)
                    state = 'written'
                except (commands.Refused, OSError, subprocess.TimeoutExpired):
                    state = 'failed'
            results.append({'path': relative, 'state': state})
        return {'files': results}
