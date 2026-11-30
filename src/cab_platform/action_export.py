"""Export Markdown confirmé à partir des fichiers actifs du catalogue."""

import difflib
import json
import os
import pwd
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from . import action_catalog as catalog
from .core import commands
from .core.models import ActionMarkdown, CatalogAction, Configuration, GitFileReservation, Project
from .paths import STATE, private_dir
from .preexisting_git import git_guard


def settings(actor, destination=None):
    commands.require(actor.role == 'admin', 'administrator-required', 403)
    key = 'action-export-' + str(actor.pk)
    if destination is not None:
        _target(actor, destination)
        Configuration.objects.update_or_create(key=key, defaults={'value': {'destination': destination}})
    row = Configuration.objects.filter(pk=key).first()
    return row.value if row else {'destination': str(STATE / 'exports')}


def _target(actor, destination):
    commands.require(actor.role == 'admin', 'administrator-required', 403)
    root = Path(destination)
    commands.require(len(destination) <= 1500 and root.is_absolute() and root.resolve() == root,
                     'action-export-destination-invalid', 400)
    exports = STATE / 'exports'
    if root == exports or root.is_relative_to(exports):
        private_dir(root)
        return root, None
    projects = Project.objects.filter(creation_state='READY').order_by('root')
    selected = max((p for p in projects if root.is_relative_to(p.root)), key=lambda p: len(p.root), default=None)
    commands.require(selected is not None and selected.owner_uid != 0 and root.is_dir()
                     and not any(part.startswith('.') for part in root.relative_to(selected.root).parts),
                     'action-export-project-required', 400)
    return root, selected


def _as_owner(project, script, packet):
    user = pwd.getpwuid(project.owner_uid)
    if os.geteuid() == project.owner_uid:
        account = {}
    else:
        account = {'user': user.pw_uid, 'group': project.owner_gid or user.pw_gid,
                   'extra_groups': os.getgrouplist(user.pw_name, user.pw_gid)}
    outcome = subprocess.run([sys.executable, '-c', script], input=json.dumps(packet),
                             text=True, capture_output=True, timeout=8, cwd='/', **account)
    commands.require(outcome.returncode == 0, 'action-export-write-failed', 409)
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


def _plan(root, project, kind, mode, codes):
    commands.require(kind in catalog.FOLDERS and mode in ('selection', 'revised', 'all'),
                     'action-export-selection-invalid', 400)
    commands.require(mode != 'selection' or bool(codes), 'action-export-selection-invalid', 400)
    corpus = ActionMarkdown.objects.filter(type=kind).order_by('path')
    if mode == 'selection':
        actions = [catalog.action(kind, code) for code in codes]
        commands.require(all(action.status != catalog.DELETED for action in actions),
                         'action-export-deleted', 409)
        selected = [action.markdown_id for action in actions]
        if any(not (catalog.BUNDLED / catalog.FOLDERS[kind] / action.markdown.path).is_file()
               for action in actions):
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
    return result


def export(actor, body):
    root, project = _target(actor, body.destination)
    catalog.synchronize()
    with git_guard():
        if body.type == 'both':
            plan = _plan(root / 'prompts', project, 'prompt', body.mode, body.codes)
            plan += _plan(root / 'mandates', project, 'mandat', body.mode, body.mandate_codes)
        else:
            plan = _plan(root, project, body.type, body.mode, body.codes)
        digest = commands.digest([str(root), *[(path.relative_to(root).as_posix(), f.sha256, expected)
                                               for f, path, expected, _, _ in plan]])
        if not body.preview:
            return {'preview': digest, 'files': [
                {'path': path.relative_to(root).as_posix(), 'state': 'conflict' if conflict else 'create' if expected is None else 'update',
                 'diff': ''.join(difflib.unified_diff(current.splitlines(keepends=True),
                    f.content.splitlines(keepends=True), fromfile=str(path), tofile=path.relative_to(root).as_posix()))}
                for f, path, expected, conflict, current in plan
            ]}
        commands.require(body.preview == digest, 'action-export-preview-stale', 409)
        results = []
        for file, path, expected, conflict, _ in plan:
            relative = path.relative_to(root).as_posix()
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
