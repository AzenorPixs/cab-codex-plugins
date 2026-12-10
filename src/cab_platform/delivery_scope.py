"""Capture d'une livraison complète, sans écriture dans les index de travail."""
import hashlib
import os

from .core.commands import Refused, require
from .core.models import GitSessionEffect, GitSessionIndex
from .git_commit_remove import OID
from .artifact_paths import HISTORICAL_TEST_ROOTS, test_artifact_path
from .session_git import (
    _visible_entry, git_snapshot, obsolete_archive_index_paths, shared_scope_digest, test_file,
)


def index_entries(git, project, options, env, paths):
    selected = {}
    if not paths:
        return selected
    result = git(project, options, env, 'ls-files', '--stage', '-z')
    require(result.returncode == 0, 'session-delivery-index-invalid', 409)
    for record in result.stdout.split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        path = name.decode('utf-8')
        if path not in paths:
            continue
        mode, oid, stage = metadata.decode('ascii').split()
        require(stage == '0' and mode in ('100644', '100755', '120000') and OID.fullmatch(oid),
                'session-delivery-full-index-conflict', 409)
        selected[path] = mode, oid
    return selected


def working_paths(snapshot):
    work, staged = set(), set()
    for entry in snapshot['entries']:
        status, path = entry['status'], entry['path']
        require('U' not in status and status not in ('AA', 'DD'), 'session-delivery-full-index-conflict', 409)
        names = {path}
        if 'previous' in entry:
            names.add(entry['previous'])
        if status == '??' or status[1] != '.':
            work.update(names)
        if status != '??' and status[0] != '.':
            staged.update(names)
    return work, staged


def write_entries(git, project, options, env, entries, oid_width):
    if not entries:
        return
    lines = []
    for path, value in sorted(entries.items()):
        metadata = '0 ' + '0' * oid_width if value is None else ' '.join(value)
        lines.append(metadata.encode('ascii') + b'\t' + path.encode('utf-8') + b'\0')
    result = git(project, options, env, 'update-index', '-z', '--index-info', data=b''.join(lines))
    require(result.returncode == 0, 'session-delivery-index-invalid', 409)


def publication_report(path):
    return path.rsplit('/',1)[-1] in ('STATISTICS.md','BLOCKERS.md')


def unprojected_preimages(git, project, options, env, head, paths):
    """Repère les copies antérieures laissées par des livraisons en worktree."""
    from .core.models import GitDelivery

    origins = {}
    cursor = head
    for _ in range(64):
        delivery = GitDelivery.objects.filter(
            project=project, commit_oid=cursor, state='COMPLETED',
            plan__workspace_projection__state='PENDING',
        ).first()
        if delivery is None:
            break
        parent = delivery.plan.get('git', {}).get('head', '')
        if not OID.fullmatch(parent):
            break
        result = git(project, options, env, 'rev-parse', '--verify', cursor+'^')
        if result.returncode != 0 or result.stdout.decode('ascii').strip() != parent:
            break
        result = git(project, options, env, 'diff-tree', '-r', '--no-commit-id', '--no-renames',
                     '--name-only', '-z', parent, cursor)
        require(result.returncode == 0, 'session-delivery-index-invalid', 409)
        for raw in result.stdout.split(b'\0'):
            name = raw.decode('utf-8')
            if name in paths and not publication_report(name):
                origins[name] = parent
        cursor = parent
    by_parent = {}
    for path, parent in origins.items():
        by_parent.setdefault(parent, []).append(path)
    entries = dict.fromkeys(origins)
    for parent, paths in by_parent.items():
        result = git(project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                     'ls-tree', '-z', parent, '--', *sorted(paths))
        require(result.returncode == 0, 'session-delivery-index-invalid', 409)
        for raw in result.stdout.split(b'\0'):
            if not raw:
                continue
            fields, name = raw.split(b'\t', 1)
            mode, kind, oid = fields.decode('ascii').split()
            path = name.decode('utf-8')
            if kind == 'blob' and path in entries:
                entries[path] = mode, oid
    return entries


def session_index_in_scope(index, own):
    if index.pk == own.pk or index.initial_run_id is None:
        return True
    run = index.initial_run
    return run.state != 'CLOSED' and not run.configuration.get('git_worktree')


def capture_full(project, own, options, env, head, gitdir,*,exclude_reports=False,reports_only=False):
    from .session_delivery import _changed_paths, _git, _index_digest, _temp_index

    require(not GitSessionEffect.objects.filter(run__project=project, state__in=('INTENT', 'RUNNING', 'UNKNOWN'))
            .exclude(git_index=own).exists(), 'session-delivery-full-effect-protected', 409)
    snapshot = git_snapshot(project)
    require(snapshot.get('head') == head, 'session-delivery-head-changed', 409)
    if not reports_only:
        require(not any(
            test_artifact_path(entry['path']) and entry['status'] != 'D.'
            or test_artifact_path(entry.get('previous', ''))
            for entry in snapshot['entries']
        ),'session-delivery-test-artifact-present',409)
    snapshot = {**snapshot, 'entries': [
        entry for entry in snapshot['entries']
        if entry['status'] != '??' or not test_file(entry['path'])
    ]}
    if reports_only:
        snapshot={**snapshot,'entries':[entry for entry in snapshot['entries']
                  if publication_report(entry['path']) or publication_report(entry.get('previous',''))]}
    work, staged = working_paths(snapshot)
    if reports_only:
        work={p for p in work if publication_report(p)};staged={p for p in staged if publication_report(p)}
    from .reports_git import report_path
    if exclude_reports:work={p for p in work if not report_path(p)};staged={p for p in staged if not report_path(p)}
    if not reports_only:
        deletions = _git(project, options, env, 'diff', '--cached', '--name-only', '--diff-filter=D',
                         '--no-renames', '-z', head, '--', *sorted(HISTORICAL_TEST_ROOTS))
        require(deletions.returncode==0,'session-delivery-index-invalid',409)
        staged.update(path.decode('utf-8','strict') for path in deletions.stdout.split(b'\0') if path)
    entries = index_entries(_git, project, options, env, staged - work)
    selected = {path: entries.get(path) for path in staged - work}
    provenance = {path: 'index-commun' for path in selected}
    private_overlaps = {}
    require(not any(value is not None and test_artifact_path(path) for path,value in selected.items()),
            'session-delivery-test-artifact-present',409)
    current_head = {}
    tree_rows = _git(project, options, env, 'ls-tree', '-rz', head)
    require(tree_rows.returncode == 0, 'session-delivery-index-invalid', 409)
    for record in tree_rows.stdout.split(b'\0'):
        if record:
            fields, path = record.split(b'\t', 1)
            mode, _kind, oid = fields.decode('ascii').split()
            current_head[path] = mode, oid
    isolated = GitSessionIndex.objects.filter(change__project=project, state__in=('OPEN', 'COMMITTING'))
    for index in isolated.select_related('initial_run__project').order_by('pk'):
        if not session_index_in_scope(index, own):
            continue
        token = hashlib.sha256((str(index.change_id)+':'+str(index.session_id)).encode()).hexdigest()
        source = gitdir / 'cab-session-index' / (token + '.index')
        require(str(source) == index.index_path, 'session-delivery-index-invalid', 409)
        before = _index_digest(source, project.owner_uid)
        private = {**env, 'GIT_INDEX_FILE': str(source)}
        own_worktree = (index.pk == own.pk and index.initial_run_id is not None
                        and bool(index.initial_run.configuration.get('git_worktree')))
        changed = {path for path in _changed_paths(project, options, private, index.base_head)
                   if _visible_entry('M.', path) is not None}
        if not own_worktree:
            changed -= work
        if index.initial_run_id is not None:
            changed -= obsolete_archive_index_paths(index.initial_run, index, changed, options, env)
        if reports_only:changed={p for p in changed if publication_report(p)}
        if exclude_reports:changed={p for p in changed if not report_path(p)}
        drift = set()
        if own_worktree and index.base_head != head:
            observed_drift = _git(project, options, env, 'diff', '--name-only', '--no-renames',
                                  '-z', index.base_head, head)
            require(observed_drift.returncode == 0, 'session-delivery-head-changed', 409)
            drift = {path.decode('utf-8', 'strict') for path in observed_drift.stdout.split(b'\0') if path}
        blobs = index_entries(_git, project, options, private, changed)
        require(_index_digest(source, project.owner_uid) == before, 'session-delivery-index-changed', 409)
        for path in changed:
            value = blobs.get(path)
            if value == current_head.get(path.encode('utf-8')):
                continue
            require(path not in drift, 'session-delivery-full-index-conflict', 409,
                    details={'path': path, 'reason': 'qualified-base-changed'})
            require(value is None or not test_artifact_path(path),'session-delivery-test-artifact-present',409)
            if path in work:
                private_overlaps[path] = value
                continue
            if path in selected and selected[path] != value:
                raise Refused('session-delivery-full-index-conflict', 409)
            selected[path] = value
            provenance[path] = f'index:{index.pk}'
    names = sorted(work | set(selected))
    if reports_only and not names:
        return None
    require(names, 'session-delivery-full-empty', 409)
    temporary = _temp_index(str(gitdir / 'cab-session-index'), project)
    os.unlink(temporary)
    try:
        candidate = {**env, 'GIT_INDEX_FILE': temporary, 'GIT_LITERAL_PATHSPECS': '1'}
        require(_git(project, options, candidate, 'read-tree', head).returncode == 0,
                'session-delivery-index-invalid', 409)
        write_entries(_git, project, options, candidate, selected, len(head))
        work_entries = {path for path in work if path.encode('utf-8') in current_head
                        or os.path.lexists(os.path.join(project.root,path))}
        if reports_only:
            from pathlib import Path
            from .core.commands import safe_path
            for path in work_entries:
                safe_path(Path(project.root),path,exists=False)
        require(not any(os.path.isdir(os.path.join(project.root,path)) and
                        not os.path.islink(os.path.join(project.root,path)) for path in work_entries),
                'session-delivery-full-source-changed', 409)
        if work_entries:
            pathspec = b'\0'.join(path.encode('utf-8') for path in sorted(work_entries)) + b'\0'
            require(_git(project, options, candidate, 'add', '-A', '-f', '--pathspec-from-file=-',
                         '--pathspec-file-nul', data=pathspec).returncode == 0, 'session-delivery-index-invalid', 409)
        if private_overlaps:
            observed = index_entries(_git, project, options, candidate, set(private_overlaps))
            for path, value in private_overlaps.items():
                require(observed.get(path) == value, 'session-delivery-full-index-conflict', 409,
                        details={'path': path, 'sources': ['worktree-principal', 'index-du-run']})
        changed = _changed_paths(project, options, candidate, head)
        if reports_only and not changed:
            return None
        require(changed and set(changed).issubset(names), 'session-delivery-full-index-conflict', 409)
        captured=index_entries(_git, project, options, candidate, set(changed))
        if reports_only:
            require(all(mode in ('100644','100755') for mode,_ in captured.values()),
                    'session-delivery-report-type-invalid',409)
        tree = _git(project, options, candidate, 'write-tree')
        oid = tree.stdout.decode('ascii').strip()
        require(tree.returncode == 0 and OID.fullmatch(oid), 'session-delivery-index-invalid', 409)
        if not reports_only:
            from .session_delivery import validate_publication_tree
            validate_publication_tree(project,options,candidate,oid)
        require(git_snapshot(project)['status_sha256'] == snapshot['status_sha256'],
                'session-delivery-full-source-changed', 409)
        paths = sorted(set(changed) | (staged & work))
        result = {'head': head, 'tree': oid, 'paths': paths,
                  'adoption': {'complete': True, 'paths': paths,
                               'shared_digest': shared_scope_digest(project, options, env, paths)}}
        if not reports_only:
            result['entries'] = {
                path: {'source': provenance.get(path, 'worktree-principal'), 'entry': captured.get(path)}
                for path in paths
            }
        return result
    finally:
        for file in (temporary, temporary + '.lock'):
            try:
                os.unlink(file)
            except FileNotFoundError:
                pass
