"""Convergence Git vérifiée des copies de session gérées par CAB."""
import os
import re
import subprocess
import tarfile
import tempfile
from types import SimpleNamespace
from pathlib import Path

from django.db import transaction
from django.db.models import Q

from .core import commands as c
from .core.models import Event, GitDelivery, Project, Run
from .git_commit_remove import context
from .preexisting_git import git_guard

EVENT = 'git-branch-alignment'
SESSION_REF = re.compile(r'refs/heads/cab/change/[a-f0-9]{32}')
INACTIVE = ('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START', 'CLOSURE_INVALID')
PROTECTED = {'git-alignment-session-active', 'git-alignment-change-open', 'git-alignment-external-branch'}


def local_heads(project, options, env, trees=None):
    command = ['/usr/bin/git', '-C', project.root, 'for-each-ref',
               '--format=%(refname)%00%(objectname)', 'refs/heads']
    try:
        result = subprocess.run(command, cwd='/', env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=15, **options)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise c.Refused('git-alignment-references-unavailable') from error
    c.require(result.returncode == 0 and not result.stderr,
              'git-alignment-references-unavailable')
    trees = _worktrees(project, options, env) if trees is None else trees
    checkouts = {fields['branch']: root for root, fields in trees.items() if 'branch' in fields}
    return {
        name: (revision, checkouts.get(name, ''))
        for name, revision in
        (line.decode('utf-8', 'strict').split('\0') for line in result.stdout.splitlines())
    }


def _integrated(project, options, env, revision, target):
    from .session_delivery import _git

    result = _git(project, options, env, 'merge-base', '--is-ancestor', revision, target)
    c.require(result.returncode in (0, 1), 'git-alignment-ancestry-unavailable')
    return result.returncode == 0


def _workspace(run):
    from .git_workspaces import KEY

    return run.configuration.get(KEY, {})


def _shared_workspace(run, branch):
    return Run.objects.filter(project=run.project,
                              configuration__git_worktree__branch=branch).exclude(
        pk=run.pk).filter(Q(suspension='PAUSE') | ~Q(state__in=INACTIVE)).exists()


def integrated_report_paths(delivery, revision, options, env):
    """Identifie les rapports ajoutés depuis l’index commun au commit attesté."""
    from .core.models import GitSessionEffect
    from .reports_git import report_path
    from .session_delivery import _git

    snapshot = delivery.plan['git'].get('publication_reports', {}).get('snapshot') or {}
    paths = snapshot.get('paths', [])
    if not paths or snapshot.get('head') != revision:
        return []
    effect = GitSessionEffect.objects.filter(
        run_id=delivery.run_id, git_index_id=delivery.git_index_id,
        request_id=f'delivery-{delivery.pk}-commit', state='COMPLETED',
    ).first()
    c.require(effect is not None and effect.receipt.get('commit') == delivery.commit_oid
              and set(effect.receipt.get('system_paths', ())) == set(paths)
              and all(report_path(path) for path in paths), 'git-alignment-reports-unproven')
    from .git_workspaces import _tree_entries

    committed = _tree_entries(delivery.project, options, env, delivery.commit_oid, paths)
    expected = _tree_entries(delivery.project, options, env, snapshot['tree'], paths)
    c.require(committed == expected, 'git-alignment-reports-unproven')
    return paths


def imported_preimages(delivery, revision, options, env):
    """Retient les importations dues à une projection précédente et attestée."""
    import hashlib

    from .core.models import GitDelivery
    from .git_workspaces import _tree_entries, source_project
    from .session_delivery import _git
    from .session_git import _written_fingerprint

    workspace = _workspace(delivery.run)
    initial = workspace.get('initial_files', {})
    if not initial or revision != workspace.get('base'):
        return {}
    previous = GitDelivery.objects.filter(
        project=delivery.project, commit_oid=revision, state='COMPLETED',
        plan__workspace_projection__state='SYNCHRONIZED',
    ).exclude(pk=delivery.pk).order_by('-pk').first()
    if previous is None:
        return {}
    projection = previous.plan['workspace_projection']
    parent = _git(delivery.project, options, env, 'rev-parse', '--verify', revision + '^')
    if parent.returncode or projection.get('parent') != parent.stdout.decode('ascii').strip():
        return {}
    forges = {target['name'] for target in previous.plan.get('forges', ())}
    verified = {step.key.removeprefix('verify:') for step in previous.steps.all()
                if step.state == 'COMPLETED' and step.receipt.get('verified')}
    if not forges or not forges <= verified:
        return {}
    paths = sorted(set(initial) & set(projection.get('paths', ())))
    source = source_project(delivery.run)
    old, base, integrated = (
        _tree_entries(delivery.project, options, env, ref, paths)
        for ref in (projection['parent'], revision, delivery.commit_oid)
    )
    safe = {}
    for path in paths:
        entry = old.get(path)
        captured = initial[path]
        observed = _written_fingerprint(source, path)
        if not entry or entry == base.get(path) or base.get(path) != integrated.get(path) or not observed:
            continue
        blob = _git(delivery.project, options, env, 'cat-file', 'blob', entry[1])
        if (blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == captured['sha256']
                and observed['sha256'] == captured['sha256']
                and bool(observed['mode'] & 0o100) == bool(captured['mode'] & 0o100)
                and bool(observed['mode'] & 0o100) == (entry[0] == '100755')):
            safe[path] = entry
    return safe


def _path_list(result):
    c.require(result.returncode == 0, 'git-alignment-worktree-status-unavailable')
    return {os.fsdecode(path) for path in result.stdout.split(b'\0') if path}


def _local_status(source, options, env):
    from .session_delivery import _git

    result = _git(source, options, env, 'status', '--porcelain', '-z', '--no-renames',
                  '--untracked-files=all', '--ignored')
    c.require(result.returncode == 0, 'git-alignment-worktree-status-unavailable')
    return {os.fsdecode(row[3:]): row[:2].decode('ascii')
            for row in result.stdout.split(b'\0') if row}


def _decision_details(source, revision, integrated, status, reasons):
    files, observations = [], []
    for path, reason in sorted(reasons.items()):
        root = Path(source.root)
        filename = root / path
        c.require(filename.is_relative_to(root) and '..' not in Path(path).parts,
                  'git-alignment-worktree-path-unsafe')
        try:
            meta = filename.lstat()
            observed = [meta.st_ino, meta.st_mode, meta.st_size, meta.st_mtime_ns, meta.st_ctime_ns]
        except FileNotFoundError:
            observed = None
        name = os.fsencode(path).decode('utf-8', 'backslashreplace')
        files.append({'path': name, 'status': status.get(path, ''), 'reason': reason})
        observations.append([name, reason, status.get(path), observed])
    return {'files': files[:200], 'file_count': len(files),
            'decision_digest': c.digest([source.root, revision, integrated, observations])}


def _clean_checkout(run, checkout, options, env, revision, integrated, *, delivery=None, defer=None):
    from .git_workspaces import source_project, _tree_entries
    from .delivery_scope import write_entries
    from .session_delivery import _git, _gitdir, _head, _temp_index

    source = source_project(run)
    c.require(source.root == checkout and _head(source, options, env) ==
              ('refs/heads/' + _workspace(run)['branch'], revision),
              'git-alignment-worktree-identity-changed')
    status = _local_status(source, options, env)
    if not status:
        c.require(not defer, 'git-alignment-decision-stale')
        return
    if not integrated:
        details = _decision_details(source, revision, integrated, status,
                                    {path: 'preuve-absente' for path in status})
        if defer and defer == details['decision_digest']:
            details['decision'] = 'DEFERRED'
        raise c.Refused('git-alignment-worktree-local-content', details=details)

    staged_at_tip = _path_list(_git(source, options, env, 'diff', '--cached', '--name-only', '-z',
                                    '--no-renames', revision, '--'))
    staged_at_delivery = _path_list(_git(source, options, env, 'diff', '--cached', '--name-only', '-z',
                                         '--no-renames', integrated, '--'))
    staged = staged_at_tip & staged_at_delivery
    temporary = Path(_temp_index(str(_gitdir(source, options, env)), run.project))
    temporary.unlink()
    isolated = {**env, 'GIT_INDEX_FILE': str(temporary), 'GIT_LITERAL_PATHSPECS': '1'}
    try:
        index = _git(source, options, isolated, 'read-tree', integrated)
        c.require(index.returncode == 0, 'git-alignment-commit-unavailable')
        diff_args = ('diff', '--name-only', '-z', '--no-renames', '--no-ext-diff', '--')
        extra_args = ('ls-files', '--others', '-z')
        changed = _path_list(_git(source, options, isolated, *diff_args))
        extra = _path_list(_git(source, options, isolated, *extra_args))
        differences = changed | extra
        if differences and delivery:
            try:
                allowed = set(integrated_report_paths(delivery, revision, options, env))
            except c.Refused as error:
                if error.code != 'git-alignment-reports-unproven':
                    raise
                allowed = set()
            imported = {} if differences <= allowed else imported_preimages(delivery, revision, options, env)
            paths = sorted(differences & (allowed | imported.keys()) - staged)
            if paths:
                prior = _tree_entries(source, options, env, revision, paths)
                write_entries(_git, source, options, isolated,
                              {path: imported.get(path, prior.get(path)) for path in paths}, len(revision))
                changed = _path_list(_git(source, options, isolated, *diff_args))
                extra = _path_list(_git(source, options, isolated, *extra_args))

        reasons = {path: 'contenu-local' for path in changed}
        reasons.update({path: 'fichier-ignoré' if status.get(path) == '!!' else 'fichier-non-suivi'
                        for path in extra})
        reasons.update({path: 'index-local' for path in staged})
        if reasons:
            details = _decision_details(source, revision, integrated, status, reasons)
            details['attested_count'] = len((differences | status.keys()) - reasons.keys())
            if defer and defer == details['decision_digest']:
                details['decision'] = 'DEFERRED'
            raise c.Refused('git-alignment-worktree-local-content', details=details)
        if defer:
            raise c.Refused('git-alignment-decision-stale')
        tree = _git(source, options, isolated, 'write-tree')
        c.require(tree.returncode == 0, 'git-alignment-commit-unavailable')
        if differences:
            # read-tree met à jour seulement les chemins entre la préimage attestée et la livraison.
            updated = _git(source, options, isolated, 'read-tree', '-m', '-u',
                           tree.stdout.decode('ascii').strip(), integrated)
            c.require(updated.returncode == 0 and not _path_list(_git(source, options, isolated, *diff_args)),
                      'git-alignment-worktree-reports-unconfirmed')
        c.require(_head(source, options, env) ==
                  ('refs/heads/' + _workspace(run)['branch'], revision),
                  'git-alignment-worktree-identity-changed')
        reset = _git(source, options, env, 'read-tree', integrated)
        c.require(reset.returncode == 0, 'git-alignment-worktree-index-unconfirmed')
        ref = 'refs/heads/' + _workspace(run)['branch']
        moved = _git(source, options, env, 'update-ref', ref, integrated, revision)
        c.require(moved.returncode == 0, 'git-alignment-worktree-reset-unconfirmed')
    finally:
        temporary.unlink(missing_ok=True)
        Path(str(temporary) + '.lock').unlink(missing_ok=True)


def retire_workspace(run, target, *, integrated=None, intent=None, delivery=None, defer=None):
    """S’exécute sous le verrou Git. Chaque retrait est confirmé par relecture."""
    from .git_workspaces import KEY
    from .session_delivery import _git

    project = run.project
    options, env = context(project)
    env = {**env, 'GIT_OPTIONAL_LOCKS': '0'}
    workspace = _workspace(run)
    branch = workspace.get('branch', '')
    ref = 'refs/heads/' + branch
    root = workspace.get('root')
    c.require(SESSION_REF.fullmatch(ref) and workspace.get('target') == target
              and workspace.get('state') != 'TRANSFERRED' and root,
              'git-alignment-worktree-authority-unproven')
    c.require(not _shared_workspace(run, branch), 'git-alignment-worktree-in-use')
    heads = local_heads(project, options, env)
    c.require(target in heads, 'git-alignment-primary-unavailable')
    if integrated:
        c.require(_integrated(project, options, env, integrated, heads[target][0]),
                  'git-alignment-delivery-commit-not-integrated')
    if ref in heads:
        revision, checkout = heads[ref]
        c.require(_integrated(project, options, env, revision, heads[target][0]),
                  'git-alignment-branch-not-integrated')
        c.require(not defer or checkout, 'git-alignment-decision-stale')
        if checkout:
            observed = _worktrees(project, options, env)
            c.require(checkout == root and [path for path, fields in observed.items()
                                           if fields.get('branch') == ref] == [root],
                      'git-alignment-worktree-identity-changed')
            _clean_checkout(run, checkout, options, env, revision, integrated, delivery=delivery, defer=defer)
            revision = local_heads(project, options, env)[ref][0]
            removed = _git(project, options, env, 'worktree', 'remove', '--', root)
            c.require(removed.returncode == 0, 'git-worktree-remove-refused')
        c.require(root not in _worktrees(project, options, env),
                  'git-alignment-worktree-registration-remains')
        c.require(not os.path.lexists(root), 'git-alignment-worktree-path-remains')
        current = local_heads(project, options, env)
        c.require(current.get(ref) == (revision, '') and target in current and
                  _integrated(project, options, env, revision, current[target][0]),
                  'git-alignment-branch-changed')
        deleted = _git(project, options, env, 'update-ref', '-d', ref, revision)
        c.require(deleted.returncode == 0, 'git-alignment-branch-removal-unconfirmed')
    c.require(ref not in local_heads(project, options, env) and not os.path.lexists(root),
              'git-alignment-retirement-unconfirmed')
    c.require(root not in _worktrees(project, options, env),
              'git-alignment-worktree-registration-remains')
    run.refresh_from_db(fields=['configuration'])
    run.configuration = {**run.configuration, KEY: {
        **workspace, 'state': 'RETIRED', 'commit': integrated, 'retirement': intent,
    }}
    run.save(update_fields=['configuration', 'updated'])
    return {'state': 'COMPLETED', 'branch': branch, 'worktree': root, 'commit': integrated}


def _archived(run):
    from .core.run_lifecycle import archive_state

    try:
        archive_state(run)
    except (c.Refused, OSError, UnicodeError):
        return False
    return True


def _open_change(run):
    c.identifier(run.change)
    root = Path(run.project.root)
    if os.path.lexists(root / 'openspec' / 'changes' / run.change):
        return True
    checkout = _workspace(run).get('root')
    return bool(checkout and os.path.lexists(Path(checkout) / 'openspec' / 'changes' / run.change))


def archive_retirement_status(run):
    workspace = _workspace(run)
    if not workspace:
        return None
    root = workspace.get('root')
    ref = 'refs/heads/' + workspace.get('branch', '')
    c.require(root and Path(root).is_absolute() and SESSION_REF.fullmatch(ref),
              'session-worktree-retirement-unavailable')
    if _open_change(run):
        return {'state': 'CHANGE_OPEN'}

    project = run.project
    options, env = context(project)
    trees = _worktrees(project, options, env)
    heads = local_heads(project, options, env, trees=trees)
    try:
        Path(root).lstat()
    except FileNotFoundError:
        on_disk = False
    else:
        on_disk = True
    registered = root in trees or any(row.get('branch') == ref for row in trees.values())
    private_ref = ref in heads
    return {
        'state': 'PENDING' if on_disk or registered or private_ref else 'RETIRED',
        'root': root, 'branch': workspace['branch'],
        'on_disk': on_disk, 'registered': registered, 'private_ref': private_ref,
    }


def _worktrees(project, options, env):
    from .session_delivery import _git

    result = _git(project, options, env, 'worktree', 'list', '--porcelain', '-z')
    c.require(result.returncode == 0, 'git-alignment-worktrees-unavailable')
    trees = {}
    for entry in result.stdout.split(b'\0\0'):
        fields = dict(os.fsdecode(value).partition(' ')[::2] for value in entry.split(b'\0') if value)
        if 'worktree' in fields:
            root = fields.pop('worktree')
            trees[root] = fields
    return trees


def _owners(project):
    records = Run.objects.filter(project=project, configuration__has_key='git_worktree').select_related(
        'change_record', 'project', 'actor').order_by('-pk')
    by_ref, by_root = {}, {}
    for run in records:
        workspace = _workspace(run)
        if workspace.get('state') in ('TRANSFERRED', 'RETIRED'):
            continue
        if workspace.get('branch'):
            by_ref.setdefault('refs/heads/' + workspace['branch'], []).append(run)
        if workspace.get('root'):
            by_root.setdefault(workspace['root'], []).append(run)
    return by_ref, by_root


def _restriction(owners):
    if any(run.state not in INACTIVE or run.suspension for run in owners):
        return 'git-alignment-session-active'
    if any(run.change and _open_change(run) for run in owners):
        return 'git-alignment-change-open'
    if len(owners) > 1:
        return 'git-alignment-worktree-authority-unproven'
    return None


def _entry(ref, revision, root, relation, reason=None):
    item = {'relation': relation}
    if ref:
        item['branch'] = ref.removeprefix('refs/heads/')
    if revision:
        item['commit'] = revision
    if root:
        item['worktree'] = root
    if reason:
        item['reason'] = reason
    return item


def _inventory(project, options, env, target):
    trees = _worktrees(project, options, env)
    heads = local_heads(project, options, env, trees=trees)
    c.require(target in heads, 'git-alignment-primary-unavailable')
    primary = heads[target][0]
    by_ref, by_root = _owners(project)
    candidates, entries, seen = {}, [], set()
    for ref, (revision, checkout) in sorted(heads.items()):
        if ref == target:
            continue
        owners = by_ref.get(ref, [])
        registered = _workspace(owners[0]).get('root') if len(owners) == 1 else None
        root = checkout or registered
        if root in trees and trees[root].get('branch') == ref:
            seen.add(root)
        reason = _restriction(owners) or _restriction(by_root.get(root, []))
        if not SESSION_REF.fullmatch(ref):
            reason = reason or ('git-alignment-external-worktree' if checkout else
                                'git-alignment-external-branch')
            relation = 'OUTSIDE_SCOPE'
        else:
            relation = 'INTEGRATED' if _integrated(project, options, env, revision, primary) else (
                'FAST_FORWARD' if _integrated(project, options, env, primary, revision) else 'DIVERGENT')
            if not reason:
                if not owners or owners[0].state != 'CLOSED':
                    reason = 'git-alignment-session-not-eligible'
                elif checkout and ('locked' in trees.get(checkout, {}) or 'prunable' in trees.get(checkout, {})):
                    reason = 'git-alignment-worktree-registration-protected'
                elif checkout and checkout != registered:
                    reason = 'git-alignment-worktree-identity-changed'
                elif not _archived(owners[0]):
                    reason = 'git-alignment-archive-unverified'
                elif not c.no_pending(owners[0]):
                    reason = 'git-alignment-session-pending'
                elif relation == 'DIVERGENT':
                    reason = 'git-alignment-fast-forward-unavailable'
                else:
                    candidates[ref] = owners[0]
        item = _entry(ref, revision, root, relation, reason)
        if (reason == 'git-alignment-session-not-eligible' and relation == 'INTEGRATED'
                and not root and not owners and not any(fields.get('branch') == ref for fields in trees.values())):
            item['action'] = 'RETIRE_MERGED_REF'
        if reason == 'git-alignment-session-not-eligible' and relation == 'INTEGRATED' and checkout and not owners:
            item['orphan_candidate'] = True
        entries.append(item)
    project_root = str(Path(project.root).resolve())
    for root, fields in sorted(trees.items()):
        if root == project_root or root in seen:
            continue
        owners = by_root.get(root, [])
        reason = _restriction(owners)
        if not reason:
            reason = ('git-alignment-worktree-registration-protected'
                      if 'locked' in fields or 'prunable' in fields else
                      'git-alignment-worktree-authority-unproven' if owners else
                      'git-alignment-external-worktree')
        entries.append(_entry(fields.get('branch'), fields.get('HEAD'), root, 'WORKTREE', reason))
    for root, owners in sorted(by_root.items()):
        if root in trees or root == project_root or any(
                ref in heads for ref in ('refs/heads/' + _workspace(run).get('branch', '') for run in owners)):
            continue
        reason = _restriction(owners) or 'git-alignment-worktree-registration-protected'
        entries.append(_entry(None, None, root, 'REGISTRY_ONLY', reason))
    return {'branch_count': len(heads), 'worktree_count': len(trees) - (project_root in trees),
            'inventory': entries}, candidates


def _target(project):
    return 'refs/heads/' + project.public_metadata.get('values', {}).get('LOCAL_DEFAULT_BRANCH', '')


def preview(project):
    options, env = context(project)
    result, _ = _inventory(project, options, env, _target(project))
    return result


def _retire_merged_ref(project, options, env, target, branch, revision):
    from .session_delivery import _git

    ref = 'refs/heads/' + branch
    observed, _ = _inventory(project, options, env, target)
    c.require(any(item.get('branch') == branch and item.get('commit') == revision
                  and item.get('action') == 'RETIRE_MERGED_REF' for item in observed['inventory']),
              'git-alignment-decision-stale')
    result = _git(project, options, env, 'update-ref', '-d', ref, revision)
    c.require(result.returncode == 0 and ref not in local_heads(project, options, env),
              'git-alignment-branch-removal-unconfirmed')


def _delivery_proof(run, target_revision, options, env):
    completed = GitDelivery.objects.filter(run=run, project=run.project, state='COMPLETED',
                                            commit_oid__gt='').order_by('-pk')
    for delivery in completed:
        if _integrated(run.project, options, env, delivery.commit_oid, target_revision):
            return delivery
    return None


def _event(project, request_id, state, steps, result=None, *, revision=1):
    return Event.objects.create(project=project, kind=EVENT, data={
        'request_id': request_id, 'state': state, 'steps': steps, 'revision': revision, **(result or {}),
    }).data


def _row(label, state, **detail):
    return {'label': label, 'state': state, **detail}


def _fast_forward(run, project, options, env, target, previous, revision):
    from .session_delivery import _git, _head

    c.require(GitDelivery.objects.filter(run=run, commit_oid=revision, state='COMPLETED',
                                         steps__key='commit', steps__state='COMPLETED').exists(),
              'git-alignment-qualification-unproven')
    c.require(not Run.objects.filter(project=project).exclude(
        state__in=('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START')).exists(),
        'git-alignment-project-in-use')
    c.require(_integrated(project, options, env, previous, revision),
              'git-alignment-fast-forward-unavailable')
    c.require(_head(project, options, env) == (target, previous), 'git-alignment-primary-not-checked-out')
    status = _git(project, options, env, 'status', '--porcelain', '-z', '--untracked-files=all')
    c.require(status.returncode == 0 and not status.stdout, 'git-alignment-primary-local-content')
    result = _git(project, options, env, '-c', 'core.hooksPath=/dev/null', 'merge',
                  '--ff-only', '--no-overwrite-ignore', '--', revision)
    c.require(result.returncode == 0 and _head(project, options, env) == (target, revision),
              'git-alignment-merge-unconfirmed')


def status(project, request_id):
    c.identifier(request_id)
    row = Event.objects.filter(project=project, kind=EVENT,
                               data__request_id=request_id).order_by('-pk').first()
    return row.data if row else {'request_id': request_id, 'state': 'PENDING', 'steps': []}


def align(project, request_id, *, resume=None, retire_branch=None, expected_commit=None, defer=None):
    """Continue un alignement manuel sous le même reçu après relecture."""
    c.identifier(request_id)
    with git_guard():
        prior = status(project, request_id)
        if resume is not None:
            if prior.get('revision', 1) != resume or prior['state'] != 'WARNING':
                return prior
        elif prior['state'] != 'PENDING':
            return prior
        c.require(bool(retire_branch) == bool(expected_commit) and (resume is not None or not retire_branch),
                  'git-alignment-decision-invalid')
        defer = defer or {}
        c.require(not defer or (resume is not None and not retire_branch and len(defer) <= 128 and
                  all(SESSION_REF.fullmatch('refs/heads/' + branch) and re.fullmatch('[a-f0-9]{64}', digest)
                      for branch, digest in defer.items())), 'git-alignment-decision-invalid')
        previous_decisions = {item.get('branch'): item.get('decision_digest')
                              for item in prior.get('inventory', [])}
        c.require(not defer or all(previous_decisions.get(branch) == digest
                                  for branch, digest in defer.items()),
                  'git-alignment-decision-stale')
        revision = resume + 1 if resume is not None else 1
        steps = []
        label = 'Inventorier'
        result = None
        try:
            target = _target(project)
            options, env = context(project)
            result, candidates = _inventory(project, options, env, target)
            initial = {item.get('branch'): item for item in result['inventory'] if item['relation'] != 'WORKTREE'}
            if retire_branch:
                previous = next((item for item in prior.get('inventory', []) if item.get('branch') == retire_branch
                                 and item.get('action') == 'RETIRE_MERGED_REF'), None)
                item = initial.get(retire_branch)
                c.require(previous and item and item.get('action') == previous['action']
                          and item.get('commit') == previous.get('commit') == expected_commit,
                          'git-alignment-decision-stale')
            steps.append(_row(label, 'COMPLETED', branch_count=result['branch_count'],
                              worktree_count=result['worktree_count']))
            _event(project, request_id, 'RUNNING', steps, result, revision=revision)
            if retire_branch:
                _retire_merged_ref(project, options, env, target, retire_branch, expected_commit)
                steps.append(_row('Nettoyer', 'COMPLETED', branch=retire_branch))
            blocked, file_details = {}, {}
            uncertain = False
            attempted = set()
            while pending := [(ref, run) for ref, run in candidates.items() if ref not in attempted]:
                for ref, run in pending:
                    attempted.add(ref)
                    branch = ref.removeprefix('refs/heads/')
                    label = 'Qualifier'
                    with transaction.atomic():
                        run = Run.objects.select_for_update().get(pk=run.pk)
                        reason = _restriction([run])
                        if reason or not c.no_pending(run) or _shared_workspace(run, branch):
                            blocked[branch] = reason or 'git-alignment-session-pending'
                            continue
                        steps.append(_row(label, 'COMPLETED', branch=branch))
                        try:
                            label = 'Intégrer'
                            current = local_heads(project, options, env)
                            c.require(ref in current and target in current, 'git-alignment-branch-changed')
                            tip = current[ref][0]
                            if not _integrated(project, options, env, tip, current[target][0]):
                                c.require(branch not in defer, 'git-alignment-decision-stale')
                                _fast_forward(run, project, options, env, target, current[target][0], tip)
                            steps.append(_row(label, 'COMPLETED', branch=branch, commit=tip))
                            label = 'Nettoyer'
                            current = local_heads(project, options, env)
                            c.require(target in current, 'git-alignment-primary-unavailable')
                            delivery = _delivery_proof(run, current[target][0], options, env)
                            proof = delivery.commit_oid if delivery else None
                            receipt = retire_workspace(run, target, integrated=proof, intent=request_id,
                                                       delivery=delivery, defer=defer.get(branch))
                            steps.append(_row(label, 'COMPLETED', branch=branch, worktree=receipt['worktree']))
                        except c.Refused as error:
                            blocked[branch] = error.code
                            if error.code == 'git-alignment-worktree-local-content' and error.details:
                                file_details[branch] = error.details
                            uncertain = (error.code.endswith(('unconfirmed', 'uncertain', 'unknown'))
                                         or error.code in ('git-worktree-remove-refused',
                                                           'git-alignment-worktree-registration-remains'))
                            steps.append(_row(label, 'FAILED' if uncertain else 'WARNING', branch=branch,
                                              reason=error.code))
                    _event(project, request_id, 'RUNNING', steps, result, revision=revision)
                    if uncertain:
                        break
                if uncertain:
                    break
                _, candidates = _inventory(project, options, env, target)
            label = 'Vérifier'
            result, _ = _inventory(project, options, env, target)
            for item in result['inventory']:
                branch = item.get('branch')
                if branch in blocked:
                    item['reason'] = blocked[branch]
                if branch in file_details:
                    item.update(file_details[branch])
                if branch in defer and item.get('decision') != 'DEFERRED':
                    item['decision'] = 'STALE'
                if 'reason' not in item:
                    item['reason'] = 'git-alignment-recheck-required'
            remaining = sum(item.get('reason') not in PROTECTED for item in result['inventory'])
            result.update(remaining=remaining, converged=not remaining and not uncertain)
            steps.append(_row(label, 'COMPLETED' if result['converged'] else 'WARNING',
                              branch_count=result['branch_count'], worktree_count=result['worktree_count'],
                              **({'reason': 'git-alignment-branches-remain'} if not result['converged'] else {})))
        except (c.Refused, OSError, UnicodeError) as error:
            code = getattr(error, 'code', type(error).__name__)
            if code == 'git-alignment-decision-stale':
                raise
            steps.append(_row(label, 'FAILED', reason=code))
            return _event(project, request_id, 'FAILED', steps, result, revision=revision)
        return _event(project, request_id, 'FAILED' if uncertain else 'WARNING' if remaining else 'COMPLETED',
                      steps, result, revision=revision)


def _record_cleanup(delivery, state, receipt):
    from .stage_substeps import phase

    run = delivery.run
    reference = 'worktree-cleanup-' + str(delivery.pk)
    phase(run, 'cleanup', reference, state, receipt)
    if state == 'RUNNING':
        stage, name = 10, 'CLEANUP'
    elif state == 'COMPLETED':
        stage, name = 11, 'PUBLICATION'
    else:
        return
    if (run.stage, run.phase) != (stage, name):
        run.stage, run.phase = stage, name
        run.save(update_fields=['stage', 'phase', 'updated'])
        c.event(run, 'run-progress', {
            'stage': stage, 'phase': name, 'delivery_id': delivery.pk, 'receipt': receipt,
        })
        c.projection(run, refresh_stage_progress=True)


RETIREMENT = 'worktree_retirement'


def _defer_publication_retirement(delivery, result):
    workspace = _workspace(delivery.run)
    intent = {
        'state': 'PENDING', 'deferral': result, 'target': workspace['target'],
        'identity': workspace['identity'],
    }
    delivery.plan = {**delivery.plan, 'worktree_cleanup': result, RETIREMENT: intent}
    delivery.save(update_fields=['plan', 'updated'])


def _record_retirement(delivery, intent, state, **details):
    result = {**intent, 'state': state, **details}
    if result == delivery.plan[RETIREMENT]:
        return
    delivery.plan = {**delivery.plan, RETIREMENT: result}
    if state == 'COMPLETED':
        delivery.plan['worktree_cleanup'] = details['receipt']
    delivery.save(update_fields=['plan', 'updated'])
    c.event(delivery.run, 'git-worktree-retirement-reconciled', {
        'delivery_id': delivery.pk, 'state': state, **details,
    })


def _resume_publication_retirement(delivery):
    from .git_workspaces import projection_for_delivery, source_projection_delivery

    run = delivery.run
    intent = delivery.plan[RETIREMENT]
    original = intent['deferral']
    target, commit = intent['target'], delivery.commit_oid
    workspace = _workspace(run)
    c.require(commit and target == delivery.plan['git']['branch']
              and original['commit'] == commit and original['branch'] == workspace.get('branch')
              and original['worktree'] == workspace.get('root')
              and target == workspace.get('target') and intent['identity'] == workspace.get('identity')
              and workspace.get('state') != 'TRANSFERRED',
              'git-alignment-delivery-proof-divergent')
    if run.suspension or run.stage not in (11, 12) or not c.no_pending(run):
        return
    selected = source_projection_delivery(run)
    if selected is None or selected.pk != delivery.pk:
        return

    projection = delivery.plan.get('workspace_projection') or {}
    if projection.get('state') != 'SYNCHRONIZED':
        if (run.state not in ('WORKING', 'FINALIZATION_PENDING', 'FINALIZING')
                or original['reason'] != 'git-alignment-projection-reserved'):
            return
        observed = projection_for_delivery(delivery)
        if observed.get('reason') or observed.get('conflicts'):
            return
        projection = projection_for_delivery(delivery, apply=True) if observed.get('pending') else observed
        if projection.get('state') != 'SYNCHRONIZED' or projection.get('commit') != commit:
            return
        delivery.plan = {**delivery.plan, 'workspace_projection': projection}
        delivery.save(update_fields=['plan', 'updated'])
        c.event(run, 'published-worktree-reconciled', {
            'delivery_id': delivery.pk, 'result': projection, 'origin': RETIREMENT,
        })

    if run.state != 'CLOSED':
        return
    c.require(projection.get('commit') == commit and not _open_change(run),
              'git-alignment-delivery-proof-divergent')
    project = delivery.project
    options, env = context(project)
    ref = 'refs/heads/' + workspace['branch']
    c.require(SESSION_REF.fullmatch(ref), 'git-alignment-worktree-authority-unproven')
    heads = local_heads(project, options, env)
    revision, checkout = heads.get(ref, (None, ''))
    if intent['state'] == 'PENDING':
        c.require(checkout == workspace['root'] and _archived(run),
                  'git-alignment-worktree-authority-unproven')
        _record_retirement(delivery, intent, 'RUNNING', revision=revision)
        intent = delivery.plan[RETIREMENT]
    c.require(revision in (None, intent['revision'], commit),
              'git-alignment-branch-changed')
    receipt = retire_workspace(run, target, integrated=commit, intent=delivery.pk, delivery=delivery)
    _record_retirement(delivery, intent, 'COMPLETED', receipt=receipt)


def resume_publication_retirements(run_id=None):
    """Réévalue les seules intentions inscrites par la publication courante."""
    deliveries = GitDelivery.objects.filter(
        state='COMPLETED', plan__worktree_retirement__state__in=('PENDING', 'RUNNING'),
    )
    if run_id is not None:
        deliveries = deliveries.filter(run_id=run_id)
    for key in deliveries.order_by('pk').values_list('pk', flat=True).iterator():
        with git_guard():
            delivery = deliveries.select_related('run', 'project').filter(pk=key).first()
            if delivery is None:
                continue
            try:
                _resume_publication_retirement(delivery)
            except c.Refused as error:
                if error.code == 'session-delivery-result-unknown':
                    # Relire les preuves physiques avant de poursuivre le même retrait.
                    continue
                _record_retirement(delivery, delivery.plan[RETIREMENT], 'RETAINED', reason=error.code)


def complete_publication_cleanup(delivery_id, commit, *, retention=None):
    """Retire le worktree ou atteste sa conservation avant les effets externes."""
    from .session_delivery import _set_delivery_state

    with git_guard():
        delivery = GitDelivery.objects.select_related('run__project', 'run__actor').get(pk=delivery_id)
        run = delivery.run
        workspace = _workspace(run)
        if not workspace or not delivery.plan.get('publication_ref'):
            return True
        previous = delivery.plan.get('worktree_cleanup', {})
        if previous.get('state') == 'COMPLETED':
            c.require(previous.get('commit') == commit and workspace.get('state') == 'RETIRED',
                      'git-alignment-delivery-proof-divergent')
            options, env = context(delivery.project)
            trees = _worktrees(delivery.project, options, env)
            heads = local_heads(delivery.project, options, env, trees=trees)
            c.require(not os.path.lexists(workspace['root']) and workspace['root'] not in trees
                      and 'refs/heads/' + workspace['branch'] not in heads,
                      'git-alignment-retirement-unconfirmed')
            return True
        if previous.get('state') == 'DEFERRED' and previous.get('reason') == retention:
            return True
        if previous.get('state') == 'DEFERRED' and previous.get('reason') in (
                'git-alignment-worktree-local-content', 'git-alignment-projection-reserved'):
            c.require(previous.get('commit') == commit and previous.get('worktree') == workspace['root']
                      and previous.get('branch') == workspace['branch'],
                      'git-alignment-delivery-proof-divergent')
            return True
        if workspace.get('state') in ('TRANSFERRED', 'RETIRED') and not previous:
            return True
        if not previous and not _archived(run):
            return True
        proof = {'commit': commit, 'branch': workspace['branch'], 'worktree': workspace['root']}
        with transaction.atomic():
            delivery.plan = {**delivery.plan, 'worktree_cleanup': {**proof, 'state': 'RUNNING'}}
            delivery.save(update_fields=['plan', 'updated'])
            _record_cleanup(delivery, 'RUNNING', proof)
        if retention:
            result = {**proof, 'state': 'DEFERRED', 'reason': retention}
            with transaction.atomic():
                delivery.plan = {**delivery.plan, 'worktree_cleanup': result}
                delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'COMPLETED', result)
            return True
        projection = delivery.plan.get('workspace_projection') or {}
        conflicts = projection.get('conflicts', [])
        if (projection.get('state') == 'PENDING' and projection.get('head') == projection.get('commit') == commit
                and not projection.get('reason') and conflicts
                and all(item.get('reason') == 'foreign-reservation' for item in conflicts)):
            result = {**proof, 'state': 'DEFERRED', 'reason': 'git-alignment-projection-reserved',
                      'conflicts': conflicts}
            with transaction.atomic():
                _defer_publication_retirement(delivery, result)
                _record_cleanup(delivery, 'COMPLETED', result)
            return True
        try:
            c.require(projection.get('state') == 'SYNCHRONIZED' and projection.get('commit') == commit,
                      projection.get('reason') or 'git-alignment-projection-unconfirmed')
            result = retire_workspace(run, workspace['target'], integrated=commit, intent=delivery.pk, delivery=delivery)
        except (c.Refused, OSError, UnicodeError) as error:
            reason = getattr(error, 'code', type(error).__name__)
            deferred = reason == 'git-alignment-worktree-local-content'
            result = {**proof, 'state': 'DEFERRED' if deferred else 'RETAINED', 'reason': reason}
            with transaction.atomic():
                if deferred:
                    _defer_publication_retirement(delivery, result)
                else:
                    delivery.plan = {**delivery.plan, 'worktree_cleanup': result}
                    delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'COMPLETED' if deferred else 'FAILED', result)
            if deferred:
                return True
            _set_delivery_state(delivery.pk, 'UNKNOWN' if reason.endswith('unconfirmed') else 'PARTIAL')
            return False
        with transaction.atomic():
            delivery.plan = {**delivery.plan, 'worktree_cleanup': result}
            delivery.save(update_fields=['plan', 'updated'])
            _record_cleanup(delivery, 'COMPLETED', result)
        return True

GUIDED = 'git-branch-alignment-guided'


def guided_status(project, request_id):
    c.identifier(request_id)
    rows = Event.objects.filter(project=project, kind=GUIDED,
                                data__request_id=request_id).order_by('-pk')
    receipts = {}
    for row in rows:
        receipts.setdefault(row.data['branch'], row.data)
    return list(receipts.values())


def _guided_evidence(project, request_id, plan, **fields):
    value = {'request_id': request_id, 'branch': plan['branch'], 'plan': plan, **fields}
    return Event.objects.create(project=project, kind=GUIDED, data=value).data


def _file_changes(project, options, env, start, end):
    from .session_delivery import _git

    result = _git(project, options, env, 'diff', '--name-status', '-z', '--no-renames',
                  '--no-ext-diff', start, end, '--')
    c.require(result.returncode == 0, 'git-alignment-guided-diff-unavailable')
    fields = result.stdout.split(b'\0')[:-1]
    return [{'status': code.decode('ascii'), 'path': file.decode('utf-8', 'backslashreplace')}
            for code, file in zip(fields[::2], fields[1::2], strict=True)]


def _git_common(project, options, env):
    from .session_delivery import _git

    common = _git(project, options, env, 'rev-parse', '--path-format=absolute', '--git-common-dir')
    c.require(common.returncode == 0, 'git-alignment-worktrees-unavailable')
    return Path(os.fsdecode(common.stdout.rstrip(b'\n'))).resolve()


def _merge_tree(project, options, env, target, tip):
    from .session_delivery import _git

    merged = _git(project, options, env, 'merge-tree', '--write-tree', target, tip)
    c.require(merged.returncode in (0, 1), 'git-alignment-merge-preview-unavailable')
    return merged.stdout.splitlines()[0].decode('ascii') if merged.returncode == 0 else None


def _preview_merge(project, options, env, primary, tip):
    from .session_delivery import _git

    with tempfile.TemporaryDirectory(prefix='cab-alignment-preview-') as name:
        scratch = SimpleNamespace(root=name)
        initialized = _git(scratch, {}, env, 'init', '--template=',
                           '--object-format=' + ('sha256' if len(tip) == 64 else 'sha1'))
        c.require(initialized.returncode == 0, 'git-alignment-merge-preview-unavailable')
        objects = _git_common(project, options, env) / 'objects'
        c.require('\n' not in str(objects), 'git-alignment-merge-preview-unavailable')
        (Path(name) / '.git' / 'objects' / 'info' / 'alternates').write_bytes(os.fsencode(objects) + b'\n')
        tree = _merge_tree(scratch, {}, env, primary, tip)
        return tree, (_file_changes(scratch, {}, env, primary, tree) if tree else [])


def _guided_idle(project, source):
    from .session_delivery import _gitdir

    options, env = context(project)
    gitdir = _gitdir(source, options, env)
    c.require(not any(os.path.lexists(gitdir / item) for item in
                      ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'rebase-apply',
                       'rebase-merge', 'sequencer', 'BISECT_LOG')),
              'git-alignment-guided-protected')


def _guided_owner(project, ref, checkout, trees, *, orphan=False):
    by_ref, by_root = _owners(project)
    owners = by_ref.get(ref, [])
    c.require(not _restriction(owners) and not _restriction(by_root.get(checkout, [])),
              'git-alignment-guided-protected')
    if orphan:
        c.require(not owners and not by_root.get(checkout), 'git-alignment-guided-protected')
        if checkout:
            entry = trees.get(checkout, {})
            c.require(entry.get('branch') == ref and not ({'locked', 'prunable'} & entry.keys())
                      and [path for path, row in trees.items() if row.get('branch') == ref] == [checkout],
                      'git-alignment-guided-protected')
            _guided_idle(project, SimpleNamespace(root=checkout))
        return None
    c.require(len(owners) == 1 or not checkout, 'git-alignment-guided-protected')
    if not owners:
        return None
    run, = owners
    root = _workspace(run).get('root')
    c.require(run.state == 'CLOSED' and c.no_pending(run) and not _shared_workspace(run, ref.removeprefix('refs/heads/')),
              'git-alignment-guided-protected')
    if checkout:
        c.require(checkout == root and [path for path, entry in trees.items() if entry.get('branch') == ref] == [root]
                  and not ({'locked', 'prunable'} & trees[root].keys()) and _archived(run),
                  'git-alignment-guided-protected')
        from .git_workspaces import source_project

        source = source_project(run)
        c.require(source.root == checkout, 'git-alignment-guided-protected')
        _guided_idle(project, source)
    elif root:
        c.require(not os.path.lexists(root) and root not in trees, 'git-alignment-guided-protected')
    return run


def _orphan_successor(project, target, tip, primary, options, env, change, successor_run):
    from .core.models import SessionArchive
    from .core.run_lifecycle import archive_state, terminal_proof
    from .git_workspaces import sealed_publication_matches

    c.identifier(change)
    c.identifier(successor_run)
    c.require(not os.path.lexists(Path(project.root) / 'openspec' / 'changes' / change)
              and not Run.objects.filter(project=project, change=change).filter(
                  Q(suspension='PAUSE') | ~Q(state__in=INACTIVE)).exists(),
              'git-alignment-orphan-change-open')
    delivery_rows = GitDelivery.objects.filter(
        project=project, run__run_id=successor_run, run__state='CLOSED', state='COMPLETED',
    ).select_related('run')
    candidates = []
    for delivery in delivery_rows:
        if (delivery.plan.get('git', {}).get('branch') != target or not delivery.commit_oid
                or not _integrated(project, options, env, delivery.commit_oid, primary)
                or not _integrated(project, options, env, tip, delivery.commit_oid)):
            continue
        receipt = terminal_proof(delivery.run)['receipt']
        if not sealed_publication_matches(delivery, receipt):
            continue
        steps = {step.key: step.receipt for step in delivery.steps.filter(state='COMPLETED')}
        forges = delivery.plan.get('forges')
        if forges and all(
            (proof := steps.get('verify:' + forge['name'], {})).get('verified') is True
            and proof.get('commit') == delivery.commit_oid and proof.get('branch') == forge['branch']
            for forge in forges
        ):
            candidates.append(delivery)
    c.require(len(candidates) == 1, 'git-alignment-orphan-successor-unverified')
    delivery, = candidates
    c.require(SessionArchive.objects.filter(run=delivery.run).exists() and c.no_pending(delivery.run),
              'git-alignment-orphan-successor-unverified')
    archive, _ = archive_state(delivery.run)
    return {'change': change, 'run_id': successor_run, 'delivery': delivery.pk,
            'commit': delivery.commit_oid, 'archive': archive}


def _delta_blocks(contents):
    operation = None
    blocks = {}
    key = None
    for line in contents.splitlines():
        if line.startswith('## '):
            operation = line.strip()
            key = None
        elif line.startswith('### Requirement: '):
            key = (operation, line.strip())
            c.require(operation in ('## ADDED Requirements', '## MODIFIED Requirements', '## REMOVED Requirements')
                      and key not in blocks, 'git-alignment-orphan-delta-unverified')
            blocks[key] = []
        elif key is not None:
            blocks[key].append(line.rstrip())
    return {name: '\n'.join(lines).strip() for name, lines in blocks.items()}


def _orphan_delta(project, checkout, proof, options, env):
    from .core.monitor import observe_tasks
    from .session_delivery import _git
    from .statistics_documents import read_source

    root = Path(checkout)
    common_changes = root / 'openspec' / 'changes'
    change = proof['change']
    local = c.safe_path(root, 'openspec/changes/' + change, exists=False)
    c.require(all(item.name in ('archive', change) or not item.is_dir() for item in common_changes.iterdir()),
              'git-alignment-orphan-change-open')
    if not local.exists():
        root = Path(project.root)
        archives = list((root / 'openspec' / 'changes' / 'archive').glob('????-??-??-' + change))
        c.require(len(archives) == 1, 'git-alignment-orphan-delta-unverified')
        local = c.safe_path(root, archives[0].relative_to(root).as_posix())
    relative = local.relative_to(root).as_posix()
    tasks = observe_tasks(SimpleNamespace(project=project, identifier=change, source_path=relative + '/tasks.md'),
                          root=root)
    c.require(tasks.get('source_path') == relative + '/tasks.md', 'git-alignment-orphan-delta-unverified')
    c.require(tasks.get('tasks_total', 0) > 0 and tasks['tasks_done'] == tasks['tasks_total'],
              'git-alignment-orphan-delta-unverified')
    paths = sorted((local / 'specs').glob('*/spec.md'))
    c.require(0 < len(paths) <= 64, 'git-alignment-orphan-delta-unverified')
    snapshots = {}
    for path in paths:
        path = c.safe_path(root, path.relative_to(root).as_posix())
        name = path.relative_to(local).as_posix()
        raw, _ = read_source(root, path, 1024 * 1024)
        committed = _git(project, options, env, 'show', proof['commit'] + ':' + proof['archive'] + '/' + name)
        c.require(committed.returncode == 0 and len(committed.stdout) <= 1024 * 1024,
                  'git-alignment-orphan-delta-unverified')
        original = _delta_blocks(raw.decode('utf-8'))
        published = _delta_blocks(committed.stdout.decode('utf-8'))
        c.require(original and all(published.get(key) == value for key, value in original.items()),
                  'git-alignment-orphan-delta-unverified', details={'path': name})
        snapshots[name] = c.digest(raw.decode('utf-8'))
    return {'tasks': tasks['tasks_sha256'], 'specs': snapshots}


def guided_preview(project, branch, *, file=None, local=False, orphan_change=None, successor_run=None):
    from .branch_alignment_recovery import worktree_fingerprint
    from .session_delivery import _git

    ref = 'refs/heads/' + branch
    c.require(SESSION_REF.fullmatch(ref), 'git-alignment-guided-protected')
    target = _target(project)
    options, env = context(project)
    trees = _worktrees(project, options, env)
    heads = local_heads(project, options, env, trees=trees)
    c.require(target in heads and ref in heads and ref != target, 'git-alignment-guided-protected')
    tip, checkout = heads[ref]
    root = str(Path(project.root).resolve())
    c.require(not checkout or str(Path(checkout).resolve()) != root, 'git-alignment-guided-protected')
    orphan = orphan_change is not None or successor_run is not None
    c.require(not orphan or (checkout and orphan_change and successor_run),
              'git-alignment-orphan-successor-unverified', 400)
    owner = _guided_owner(project, ref, checkout, trees, orphan=orphan)
    if checkout:
        parent = Path(checkout).parent
        common = _git_common(project, options, env)
        c.require(parent == common / 'cab-change-worktrees' and parent.resolve() == parent and
                  Path(checkout).resolve() == Path(checkout), 'git-alignment-guided-protected')
    primary = heads[target][0]
    plan = {'branch': branch, 'target': target, 'tip': tip, 'primary': primary, 'checkout': checkout,
            'owner': owner.pk if owner else None,
            'fingerprint': worktree_fingerprint(checkout, options, env)}
    if orphan:
        proof = _orphan_successor(project, target, tip, primary, options, env, orphan_change, successor_run)
        plan['orphan'] = {**proof, 'delta': _orphan_delta(project, checkout, proof, options, env)}
    base = _git(project, options, env, 'merge-base', primary, tip)
    c.require(base.returncode == 0, 'git-alignment-guided-diff-unavailable')
    base = base.stdout.decode('ascii').strip()
    if base == tip:
        merge_tree, files = tip, []
    elif base == primary:
        merge_tree, files = tip, _file_changes(project, options, env, primary, tip)
    else:
        merge_tree, files = _preview_merge(project, options, env, primary, tip)
    plan['merge_tree'] = merge_tree
    source = SimpleNamespace(root=checkout) if checkout else None
    local_rows = [{'path': os.fsencode(path).decode('utf-8', 'backslashreplace'), 'status': code}
                  for path, code in (_local_status(source, options, env).items() if source else ())]
    commits = _git(project, options, env, 'rev-list', '--count', primary + '..' + tip)
    c.require(commits.returncode == 0, 'git-alignment-guided-diff-unavailable')
    result = {**plan, 'digest': c.digest(plan), 'merge_files': files,
              'branch_files': _file_changes(project, options, env, base, tip),
              'local_files': local_rows, 'commits': int(commits.stdout)}
    if file:
        c.require(not c.SECRET.search(file) and '\0' not in file, 'git-alignment-guided-diff-protected')
        possible = {item['path'] for item in (local_rows if local else result['branch_files'])}
        c.require(file in possible and (not local or source), 'git-alignment-guided-diff-unavailable')
        patch = _git(source if local else project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                     'diff', '--no-ext-diff', '--no-textconv', *([tip] if local else [base, tip]), '--', file)
        c.require(patch.returncode == 0, 'git-alignment-guided-diff-unavailable')
        result.update(patch=patch.stdout[:12000].decode('utf-8', 'replace'), truncated=len(patch.stdout) > 12000)
    return result


def _merge_goal(project, plan, options, env):
    from .session_delivery import _git

    primary, tip, tree = (plan[key] for key in ('primary', 'tip', 'merge_tree'))
    c.require(tree, 'git-alignment-guided-merge-conflict')
    if _integrated(project, options, env, tip, primary):
        return primary
    if tree == tip:
        return tip
    c.require(_merge_tree(project, options, env, primary, tip) == tree, 'git-alignment-guided-stale')
    identity = {**env, 'GIT_AUTHOR_NAME': 'CAB', 'GIT_COMMITTER_NAME': 'CAB',
                'GIT_AUTHOR_EMAIL': 'cab@localhost', 'GIT_COMMITTER_EMAIL': 'cab@localhost'}
    result = _git(project, options, identity, '-c', 'commit.gpgsign=false', 'commit-tree', tree,
                  '-p', primary, '-p', tip, '-m', 'Alignement CAB de ' + plan['branch'])
    c.require(result.returncode == 0, 'git-alignment-guided-merge-unavailable')
    return result.stdout.decode('ascii').strip()


def _apply_guided_merge(project, plan, desired, options, env):
    from .session_delivery import _git, _head

    target = plan['target']
    current = local_heads(project, options, env)[target][0]
    if current == desired:
        return
    c.require(current == plan['primary'] and _head(project, options, env) == (target, current),
              'git-alignment-guided-stale')
    status = _git(project, options, env, 'status', '--porcelain', '-z', '--untracked-files=all')
    c.require(not Run.objects.filter(project=project).exclude(state__in=INACTIVE).exists()
              and status.returncode == 0 and not status.stdout, 'git-alignment-primary-local-content')
    result = _git(project, options, env, '-c', 'core.hooksPath=/dev/null', 'merge', '--ff-only',
                  '--no-overwrite-ignore', '--', desired)
    c.require(result.returncode == 0 and _head(project, options, env) == (target, desired),
              'git-alignment-merge-unconfirmed')


def _guided_staging(checkout, options):
    directory = Path(tempfile.mkdtemp(dir=Path(checkout).parent, prefix='.cab-removal-'))
    try:
        if options:
            os.chown(directory, options['user'], options['group'])
    except OSError:
        directory.rmdir()
        raise
    return str(directory / 'worktree')


def _verify_guided_retirement(project, options, env, ref, checkout, staging):
    trees = _worktrees(project, options, env)
    c.require(ref not in local_heads(project, options, env, trees=trees)
              and all(row.get('branch') != ref for row in trees.values())
              and all(not root or (root not in trees and not os.path.lexists(root)) for root in (checkout, staging)),
              'git-alignment-retirement-unconfirmed')


def guided_apply(project, request_id, branch, digest, choice, *, orphan_change=None, successor_run=None):
    from .branch_alignment_recovery import capture, plan_purge, purge, verify, worktree_fingerprint
    from .session_delivery import _git

    c.identifier(request_id)
    c.require(choice in ('KEEP', 'REMOVE', 'MERGE_REMOVE', 'REMOVE_PURGE'), 'git-alignment-guided-choice-invalid')
    with git_guard():
        prior = next((row for row in guided_status(project, request_id) if row['branch'] == branch), None)
        if prior:
            proof = prior['plan'].get('orphan') or {}
            supplied = orphan_change is not None or successor_run is not None
            c.require(prior['digest'] == digest and prior['choice'] == choice and
                      (not supplied or (orphan_change, successor_run) == (proof.get('change'), proof.get('run_id'))),
                      'git-alignment-guided-stale')
            if prior['state'] == 'COMPLETED':
                return prior
        options, env = context(project)
        if prior:
            plan = prior['plan']
        else:
            other = Event.objects.filter(project=project, kind=GUIDED, data__branch=branch).order_by('-pk').first()
            c.require(not other or other.data['state'] == 'COMPLETED', 'git-alignment-guided-other-receipt')
            preview = guided_preview(project, branch, orphan_change=orphan_change, successor_run=successor_run)
            c.require(preview['digest'] == digest, 'git-alignment-guided-stale')
            plan = {key: preview[key] for key in ('branch', 'target', 'tip', 'primary', 'checkout',
                                                 'owner', 'fingerprint', 'merge_tree')}
            c.require(choice != 'MERGE_REMOVE' or plan['merge_tree'], 'git-alignment-guided-merge-conflict')
            if 'orphan' in preview:
                plan['orphan'] = preview['orphan']
        orphan = plan.get('orphan')
        c.require(not orphan or choice == 'REMOVE', 'git-alignment-orphan-backup-required')
        if choice == 'KEEP':
            return _guided_evidence(project, request_id, plan, state='COMPLETED', choice=choice, digest=digest)
        fields = {'choice': choice, 'digest': digest}
        if prior:
            fields.update({key: prior[key] for key in ('backup', 'desired', 'staging', 'purge_identity') if key in prior})
        ref, tip, checkout = 'refs/heads/' + branch, plan['tip'], plan['checkout']

        def checkpoint(state, **extra):
            fields.pop('error', None)
            fields.update(extra)
            return _guided_evidence(project, request_id, plan, state=state, **fields)

        purge_pending = prior is not None and prior['state'] == 'PURGE_PENDING'

        def finish_purge():
            _verify_guided_retirement(project, options, env, ref, checkout, fields.get('staging'))
            saved = fields['backup']
            if 'purge_identity' not in fields:
                checkpoint('PURGE_PENDING', purge_identity=plan_purge(project, saved, env))
            purge(project, saved['id'], fields['purge_identity'])
            return checkpoint('COMPLETED', backup_purged=True)

        try:
            if purge_pending:
                c.require(choice == 'REMOVE_PURGE', 'git-alignment-guided-choice-invalid')
                return finish_purge()
            if orphan:
                trees = _worktrees(project, options, env)
                heads = local_heads(project, options, env, trees=trees)
                c.require(plan['target'] == _target(project) and plan['target'] in heads,
                          'git-alignment-guided-stale')
                location = heads.get(ref, (None, ''))[1]
                _guided_owner(project, ref, location, trees, orphan=True)
                observed = _orphan_successor(project, plan['target'], tip, heads[plan['target']][0],
                                             options, env, orphan['change'], orphan['run_id'])
                c.require(observed == {key: value for key, value in orphan.items() if key != 'delta'},
                          'git-alignment-guided-stale')
                if location:
                    c.require(location in (checkout, fields.get('staging')) and
                              _orphan_delta(project, location, observed, options, env) == orphan['delta'],
                              'git-alignment-guided-stale')
            if 'backup' not in fields:
                backup = capture(project, plan, options, env, c.digest([request_id, digest]))
                checkpoint('BACKED_UP', backup=backup)
            else:
                backup = verify(project, fields['backup']['id'], env)
                c.require(backup == fields['backup'], 'git-alignment-recovery-unverified')
            trees = _worktrees(project, options, env)
            heads = local_heads(project, options, env, trees=trees)
            if ref in heads:
                c.require(plan['target'] == _target(project) and plan['target'] in heads
                          and heads[ref][0] == tip, 'git-alignment-guided-stale')
                location = heads[ref][1]
                if not fields.get('staging') or location == checkout:
                    owner = _guided_owner(project, ref, checkout, trees, orphan=bool(orphan))
                    c.require((owner.pk if owner else None) == plan['owner'], 'git-alignment-guided-stale')
                elif plan['owner']:
                    owner = Run.objects.get(pk=plan['owner'], project=project)
                    c.require(not _restriction([owner]) and c.no_pending(owner)
                              and not _shared_workspace(owner, branch), 'git-alignment-guided-protected')
                if choice == 'MERGE_REMOVE':
                    if 'desired' not in fields:
                        c.require(heads[plan['target']][0] == plan['primary'], 'git-alignment-guided-stale')
                        checkpoint('MERGE_READY', desired=_merge_goal(project, plan, options, env))
                    _apply_guided_merge(project, plan, fields['desired'], options, env)
                else:
                    current_primary = heads[plan['target']][0]
                    c.require(_integrated(project, options, env, plan['primary'], current_primary),
                              'git-alignment-guided-stale')
                if checkout:
                    if 'staging' not in fields:
                        c.require(location == checkout and worktree_fingerprint(checkout, options, env) ==
                                  plan['fingerprint'], 'git-alignment-guided-stale')
                        checkpoint('REMOVAL_READY', staging=_guided_staging(checkout, options))
                    staging = fields['staging']
                    if location == checkout:
                        result = _git(project, options, env, 'worktree', 'move', '--', checkout, staging)
                        c.require(result.returncode == 0, 'git-alignment-worktree-move-unconfirmed')
                    trees = _worktrees(project, options, env)
                    if staging in trees:
                        c.require(not os.path.lexists(checkout) and trees[staging].get('branch') == ref
                                  and trees[staging].get('HEAD') == tip and
                                  worktree_fingerprint(staging, options, env) == plan['fingerprint'],
                                  'git-alignment-worktree-removal-unconfirmed')
                        result = _git(project, options, env, 'worktree', 'remove', '--force', '--', staging)
                        c.require(result.returncode == 0, 'git-alignment-worktree-removal-unconfirmed')
                    if Path(staging).parent.is_dir():
                        Path(staging).parent.rmdir()
                    c.require(not os.path.lexists(staging) and not os.path.lexists(checkout),
                              'git-alignment-worktree-removal-unconfirmed')
                c.require(local_heads(project, options, env).get(ref) == (tip, ''),
                          'git-alignment-branch-removal-unconfirmed')
                removed = _git(project, options, env, 'update-ref', '-d', ref, tip)
                c.require(removed.returncode == 0, 'git-alignment-branch-removal-unconfirmed')
            _verify_guided_retirement(project, options, env, ref, checkout, fields.get('staging'))
            if plan['owner']:
                from .git_workspaces import KEY

                owner = Run.objects.get(pk=plan['owner'], project=project)
                owner.configuration = {**owner.configuration, KEY: {
                    **_workspace(owner), 'state': 'RETIRED', 'retirement': request_id,
                    'recovery': backup['id'],
                }}
                owner.save(update_fields=['configuration', 'updated'])
            if choice == 'REMOVE_PURGE':
                checkpoint('PURGE_PENDING')
                purge_pending = True
                return finish_purge()
            return checkpoint('COMPLETED')
        except (c.Refused, OSError, ValueError, tarfile.TarError, subprocess.SubprocessError) as error:
            state = 'PURGE_PENDING' if purge_pending else 'PROTECTED'
            return checkpoint(state, error=getattr(error, 'code', type(error).__name__))


def guided_restore(project, request_id, branch):
    from .branch_alignment_recovery import verify

    with git_guard():
        row = next((item for item in guided_status(project, request_id) if item['branch'] == branch), None)
        c.require(row and row.get('backup'), 'git-alignment-recovery-unavailable')
        c.require(not row.get('backup_purged') and row['state'] != 'PURGE_PENDING',
                  'git-alignment-recovery-purge-selected')
        _, env = context(project)
        return verify(project, row['backup']['id'], env, restore=True)
