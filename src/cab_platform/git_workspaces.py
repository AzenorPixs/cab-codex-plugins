"""Identité et préparation d'un worktree privé, avant toute écriture du RUN."""
import os
from copy import copy
import hashlib
import shutil
import stat
from pathlib import Path

from django.db import transaction

from .core import commands as c


KEY = 'git_worktree'
FULL_DELIVERY_MANDATES = frozenset({'GITF', 'CICDF'})


def requires_worktree(mandates):
    normalized = {item.upper() for item in mandates}
    return bool(normalized & {'GIT', 'CICD'}) and FULL_DELIVERY_MANDATES.isdisjoint(normalized)


def worktree_required(run):
    from .stage_actions import mandates_for

    mandates = {item.upper() for item in mandates_for(run)}
    return bool(run.configuration.get('worktree_required')) and FULL_DELIVERY_MANDATES.isdisjoint(mandates)


def admitted(run):
    from .stage_actions import mandates_for

    return requires_worktree(mandates_for(run))


def identity(run, directory):
    from .native_sources import same_git_worktree

    path = Path(directory)
    if not same_git_worktree(run.actor.uid, run.project.root, str(path)):
        return None
    try:
        info = path.stat()
    except OSError:
        return None
    return {'device': info.st_dev, 'inode': info.st_ino}


def view(run):
    workspace = getattr(run, 'configuration', {}).get(KEY)
    if workspace is None:
        return {'state': 'UNPREPARED', 'eligible': admitted(run)}
    if workspace.get('state') in ('RETIRED', 'TRANSFERRED'):
        return workspace
    observed = identity(run, workspace['root'])
    c.require(observed == workspace['identity'], 'git-worktree-identity-changed')
    return {'state': 'PREPARED', **workspace}


def source_project(run):
    """Conserve l'identité du projet et sélectionne sa copie d'écriture."""
    project = run.project
    workspace = getattr(run, 'configuration', {}).get(KEY)
    if not workspace or workspace.get('state') in ('RETIRED', 'TRANSFERRED'):
        return project
    c.require(identity(run, workspace['root']) == workspace['identity'],
              'git-worktree-identity-changed')
    isolated = copy(project)
    isolated.root = workspace['root']
    return isolated


def source_root(run):
    return Path(source_project(run).root)


def reservation_digest(run, path):
    workspace = getattr(run, 'configuration', {}).get(KEY)
    identity = workspace['root'] + '\0' + path if workspace else path
    return hashlib.sha256(identity.encode('utf-8')).hexdigest()


def initial_files(run):
    """Observe uniquement les préexistants qui entrent dans le mandat."""
    from .session_git import _written_fingerprint, git_snapshot, test_file

    snapshot = git_snapshot(run.project)
    c.require(snapshot['available'], 'git-worktree-baseline-unavailable')
    paths = {}
    for entry in snapshot['entries']:
        path = entry['path']
        if test_file(path) or not any(path == base or path.startswith(base + '/') for base in run.mandate['paths']):
            continue
        prefix = 'openspec/changes/'
        if path.startswith(prefix) and not path.startswith(prefix + run.change + '/'):
            continue
        c.require(entry['status'] in {'.M', ' M', 'M.', 'M ', 'A.', 'A ', '??'}
                  and not entry.get('previous'), 'git-worktree-preexisting-review-required',
                  details={'path': path, 'status': entry['status']})
        observed = _written_fingerprint(run.project, path)
        c.require(observed is not None, 'git-worktree-preexisting-source-changed', details={'path': path})
        paths[path] = observed
    return paths


def import_initial_files(project, root, paths):
    from .session_git import _written_fingerprint

    root_info = root.stat()
    group = root_info.st_gid
    directory_mode = stat.S_IMODE(root_info.st_mode)
    for path, fingerprint in paths.items():
        c.require(_written_fingerprint(project, path) == fingerprint,
                  'git-worktree-preexisting-source-changed', details={'path': path})
        source = c.safe_path(Path(project.root), path)
        destination = c.safe_path(root, path, exists=False)
        missing = [parent for parent in destination.parents
                   if parent.is_relative_to(root) and parent != root and not parent.exists()]
        for parent in reversed(missing):
            parent.mkdir(mode=0o770)
            if os.geteuid() == 0:
                os.chown(parent, project.owner_uid, group)
            parent.chmod(directory_mode)
        shutil.copyfile(source, destination, follow_symlinks=False)
        if os.geteuid() == 0:
            os.chown(destination, project.owner_uid, group)
        destination.chmod(fingerprint['mode'] & 0o777)
        c.require(hashlib.sha256(destination.read_bytes()).hexdigest() == fingerprint['sha256']
                  and _written_fingerprint(project, path) == fingerprint,
                  'git-worktree-preexisting-source-changed', details={'path': path})


def materialization_options(project, root, options):
    """Use the verified worktree sharing policy for Git commands that create sources."""
    parent = Path(root).parent
    info = parent.lstat()
    c.require(parent.resolve() == parent and stat.S_ISDIR(info.st_mode)
              and info.st_uid == project.owner_uid and not info.st_mode & 0o007,
              'git-worktree-parent-owner-invalid')
    shared = bool(info.st_mode & stat.S_IWGRP)
    c.require(not shared or info.st_mode & stat.S_ISGID, 'git-worktree-parent-group-invalid')
    return {**options, 'umask': 0o007 if shared else 0o077}


def pending_index_writes(run, index, base, imported, *, in_worktree=False):
    """Vérifie les écritures d’un RUN bloqué avant de les reporter au worktree."""
    from .core.models import GitDelivery
    from .stage_actions import mandates_for

    previous = index.initial_run
    c.require(run.mode == 'direct' and 'CICD' in mandates_for(run)
              and previous is not None and previous.pk != run.pk
              and previous.mode == 'direct' and previous.actor_id == run.actor_id
              and previous.project_id == run.project_id
              and previous.coding_session_id == run.coding_session_id
              and previous.change_record_id == run.change_record_id
              and previous.state == 'BLOCKED' and not previous.suspension
              and previous.review.get('closure', {}).get('branch') == 'BLOQUÉ'
              and (KEY in previous.configuration) == in_worktree and c.no_pending(previous),
              'git-worktree-already-started')
    c.require(index.state == 'PENDING' and bool(base) and index.base_head == base
              and not (index.index_path or index.keep_ref or index.keep_oid)
              and not index.origin.get('staged_sources')
              and not index.origin.get('adoption')
              and not index.reservations.filter(active=True).exists()
              and not index.effects.exists()
              and not GitDelivery.objects.filter(git_index=index).exists(),
              'git-worktree-pending-index-protected')
    writes = index.origin.get('finished_writes', {})
    c.require(writes and all(imported.get(path) == proof for path, proof in writes.items()),
              'git-worktree-pending-index-source-divergent')
    return writes


def bind_pending_index_source(run, index, proof):
    """Rattache la source de publication au worktree en gardant la filiation."""
    from .core.models import GitDelivery
    from .git_commit_remove import context, run as git
    from .session_git import _index_path

    previous = index.initial_run
    c.require(previous is not None and previous.run_id == proof['previous_run']
              and previous.actor_id == run.actor_id and previous.coding_session_id == run.coding_session_id
              and previous.state == 'BLOCKED' and not previous.suspension and c.no_pending(previous)
              and index.pk == proof['index_id'] and index.base_head == proof['base']
              and run.configuration[KEY]['base'] == proof['base']
              and not index.reservations.filter(active=True).exists()
              and not GitDelivery.objects.filter(git_index=index).exists()
              and not index.effects.exclude(run=run, state='COMPLETED').exists(),
              'git-worktree-pending-index-protected')
    if index.state == 'OPEN':
        project = run.project
        options, env = context(project)
        c.require(index.index_path == _index_path(project, index, options, env)
                  and index.keep_ref and index.keep_oid, 'git-worktree-pending-index-protected')
        kept = git(project, options, env, 'rev-parse', '--verify', index.keep_ref)
        matching = git(project, options, {**env, 'GIT_INDEX_FILE': index.index_path},
                       'diff', '--cached', '--quiet', '--no-ext-diff', index.keep_oid, '--')
        c.require(kept.returncode == 0 and kept.stdout.decode('ascii').strip() == index.keep_oid
                  and matching.returncode == 0, 'git-worktree-pending-index-protected')
    else:
        c.require(index.state == 'PENDING' and not (index.index_path or index.keep_oid or index.keep_ref),
                  'git-worktree-pending-index-protected')
    index.initial_run = run
    index.origin = {**index.origin, 'worktree_admission': {
        'previous_run': previous.run_id, 'run_id': run.run_id, 'base': index.base_head,
    }}
    index.save(update_fields=['initial_run', 'origin', 'updated'])
    c.event(run, 'git-worktree-pending-index-source-bound', index.origin['worktree_admission'])


@transaction.atomic
def prepare(actor, data):
    from .git_commit_remove import context, run as git
    from .resource_reservations import git_guard, resource_guard
    from .session_delivery import _head
    from .session_git import _written_fingerprint

    git_guard()
    resource_guard()
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True)
    c.working(run)
    c.require(set(data) == {'project_id', 'run_id'}, 'git-worktree-fields-invalid', 400)
    if KEY in run.configuration:
        workspace = view(run)
        from .core.models import Event
        adoption = Event.objects.filter(run=run, kind='git-worktree-pending-index-adopted').last()
        if adoption is not None:
            index = run.change_record.git_indexes.select_for_update().get(session_id=run.coding_session_id)
            if index.initial_run_id != run.pk:
                c.require(workspace['state'] == 'PREPARED' and run.stage <= 6 and c.no_pending(run),
                          'git-worktree-pending-index-protected')
                bind_pending_index_source(run, index, adoption.data)
        return workspace
    c.require(admitted(run), 'git-worktree-mandate-invalid')
    c.require(run.stage == 1 and c.no_pending(run)
              and not run.operation_set.exclude(request__kind='native').exists(),
              'git-worktree-already-started')
    index = run.change_record.git_indexes.select_for_update().filter(
        session_id=run.coding_session_id,
    ).first()
    if index is None:
        adopted = adopt_predecessor_worktree(run)
        if adopted:
            return adopted
    elif index.initial_run is not None and KEY in index.initial_run.configuration:
        return adopt_pending_worktree(run, index)
    project = run.project
    options, env = context(project)
    target, base = _head(project, options, env)
    imported = initial_files(run)
    if index is not None:
        original_writes = pending_index_writes(run, index, base, imported)
    raw = git(project, options, env, 'rev-parse', '--path-format=absolute', '--git-common-dir')
    c.require(raw.returncode == 0, 'git-worktree-common-dir-unavailable')
    common = Path(raw.stdout.decode('utf-8', 'strict').strip())
    c.require(common.is_absolute() and common.resolve() == common and common.is_dir(),
              'git-worktree-common-dir-invalid')
    key = c.digest([project.pk, run.change_record_id, run.run_id])[:32]
    parent = common / 'cab-change-worktrees'
    common_info = common.stat()
    shared = bool(common_info.st_mode & 0o020)
    created = False
    try:
        parent.mkdir(mode=0o770 if shared else 0o700)
        created = True
    except FileExistsError:
        pass
    c.require(parent.resolve() == parent and parent.is_dir(), 'git-worktree-parent-invalid')
    if created:
        if os.geteuid() == 0:
            os.chown(parent, project.owner_uid, common_info.st_gid)
        parent.chmod(0o2770 if shared else 0o700)
    info = parent.stat()
    c.require(info.st_uid == project.owner_uid and info.st_gid == common_info.st_gid
              and not info.st_mode & 0o007, 'git-worktree-parent-owner-invalid')
    c.require(c.writable(actor, parent), 'git-worktree-coder-access-required')
    root = parent / key
    c.require(not root.exists() and not root.is_symlink(), 'git-worktree-path-occupied')
    branch = 'cab/change/' + key
    options = materialization_options(project, root, options)
    result = git(project, options, env, '-c', 'core.hooksPath=/dev/null', 'worktree', 'add',
                 '-b', branch, str(root), base)
    c.require(result.returncode == 0, 'git-worktree-create-failed')
    import_initial_files(project, root, imported)
    c.require(c.writable(actor, root), 'git-worktree-coder-access-required')
    observed = identity(run, root)
    c.require(observed is not None, 'git-worktree-identity-invalid')
    workspace = {'root': str(root), 'identity': observed, 'branch': branch,
                 'base': base, 'target': target, 'run_id': run.run_id,
                 'initial_files': imported}
    run.configuration = {**run.configuration, KEY: workspace}
    run.save(update_fields=['configuration', 'updated'])
    if index is not None:
        isolated = source_project(run)
        copied_writes = {path: _written_fingerprint(isolated, path) for path in original_writes}
        c.require(all(item and (item['sha256'], item['mode']) == (original_writes[path]['sha256'],
                                                               original_writes[path]['mode'])
                      for path, item in copied_writes.items()), 'git-worktree-pending-index-source-divergent')
        index.origin = {**index.origin, 'finished_writes': copied_writes}
        proof = {
            'index_id': index.pk, 'previous_run': index.initial_run.run_id,
            'base': base, 'original_writes': original_writes, 'worktree_writes': copied_writes,
        }
        bind_pending_index_source(run, index, proof)
        c.event(run, 'git-worktree-pending-index-adopted', proof)
    c.event(run, 'git-worktree-prepared', workspace)
    return {'state': 'PREPARED', **workspace}



def adopt_pending_worktree(run, index):
    """Transfère ensemble le worktree attesté et son index non publié."""
    from .core.models import Run
    from .core.run_lifecycle import guard
    from .git_commit_remove import context
    from .session_delivery import _head
    from .session_git import _git_content, _written_fingerprint, git_snapshot

    previous = Run.objects.select_for_update().get(pk=index.initial_run_id)
    index.initial_run = previous
    workspace = view(previous)
    closure = previous.review.get('closure', {})
    c.require(workspace.get('state') == 'PREPARED'
              and closure.get('source') == {'root': workspace['root'], 'identity': workspace['identity']}
              and closure.get('terminal_git') is None,
              'git-worktree-pending-index-protected')
    guard(previous)
    isolated = source_project(previous)
    options, env = context(isolated)
    branch, head = _head(isolated, options, env)
    c.require(branch == 'refs/heads/' + workspace['branch'] and head == workspace['base'],
              'git-worktree-pending-index-protected')

    recorded = index.origin.get('finished_writes', {})
    observed = {path: _written_fingerprint(isolated, path) for path in recorded}
    writes = pending_index_writes(run, index, head, observed, in_worktree=True)
    attested = set(writes)
    prefix = 'openspec/changes/' + run.change + '/'
    for report, reference in (
            ('STATISTICS.md', {'path': closure.get('report'), 'sha256': closure.get('sha256')}),
            ('BLOCKERS.md', closure.get('blockers', {}))):
        path = prefix + report
        fingerprint = _written_fingerprint(isolated, path)
        c.require(reference.get('path') == path and fingerprint
                  and fingerprint['sha256'] == reference.get('sha256'),
                  'git-worktree-pending-index-source-divergent', details={'path': path})
        attested.add(path)
    imported = workspace.get('initial_files', {})
    for path in imported.keys() - writes.keys():
        c.require(_git_content(_written_fingerprint(isolated, path)) == _git_content(imported[path]),
                  'git-worktree-pending-index-source-divergent', details={'path': path})
        attested.add(path)
    snapshot = git_snapshot(isolated)
    c.require(snapshot['available'] and not snapshot.get('protected_count')
              and all(entry['path'] in attested and not entry.get('previous')
                      and entry['status'] in ('.M', ' M', '.D', ' D', '??')
                      for entry in snapshot['entries']),
              'git-worktree-pending-index-source-divergent')

    proof = {'index_id': index.pk, 'previous_run': previous.run_id, 'base': head,
             'original_writes': writes, 'worktree_writes': observed}
    adopted = adopt_predecessor_worktree(run)
    c.require(adopted is not None and adopted['identity'] == workspace['identity']
              and adopted['root'] == workspace['root'], 'git-worktree-identity-changed')
    bind_pending_index_source(run, index, proof)
    c.event(run, 'git-worktree-pending-index-adopted', proof)
    return adopted


def publication_workspace(project, options, env, delivery_id, commit, tree):
    from .git_commit_remove import run as git

    common = git(project, options, env, 'rev-parse', '--path-format=absolute', '--git-common-dir')
    root = Path(os.fsdecode(common.stdout.rstrip(b'\n')))
    c.require(common.returncode == 0 and root.is_absolute() and root.resolve() == root
              and root.is_dir(), 'git-worktree-common-dir-invalid')
    return {'root': str(root / f'cab-publication-{delivery_id}'), 'commit': commit, 'tree': tree}


def _publication_checkout(project, options, env, workspace):
    from .branch_alignment import _worktrees
    from .git_commit_remove import run as git

    root = workspace['root']
    registered = _worktrees(project, options, env).get(root)
    c.require(registered is not None and 'detached' in registered
              and 'locked' not in registered and 'prunable' not in registered
              and registered.get('HEAD') == workspace['commit']
              and Path(root).resolve() == Path(root)
              and Path(root).is_dir(), 'publication-worktree-identity-changed')
    checkout = copy(project)
    checkout.root = root
    index = git(checkout, options, env, 'write-tree')
    content = git(checkout, options, env, 'status', '--porcelain=v1', '-z',
                  '--untracked-files=all', '--ignored', '--ignore-submodules=none')
    c.require(index.returncode == 0 and index.stdout.strip() == workspace['tree'].encode('ascii'),
              'publication-worktree-index-divergent')
    c.require(content.returncode == 0 and not content.stdout, 'publication-worktree-local-content')
    return checkout


def materialize_publication_workspace(project, options, env, workspace):
    from .branch_alignment import _worktrees
    from .git_commit_remove import run as git

    root = workspace['root']
    c.require(not os.path.lexists(root) and root not in _worktrees(project, options, env),
              'publication-worktree-path-occupied')
    private = {**options, 'umask': 0o077}
    added = git(project, private, env, '-c', 'core.hooksPath=/dev/null', 'worktree', 'add',
                '--detach', '--', root, workspace['commit'])
    c.require(added.returncode == 0, 'publication-worktree-create-unconfirmed')
    checkout = _publication_checkout(project, options, env, workspace)
    registered = git(checkout, options, env, 'rev-parse', '--absolute-git-dir')
    registration = Path(os.fsdecode(registered.stdout.rstrip(b'\n')))
    c.require(registered.returncode == 0
              and registration.parent == Path(root).parent / 'worktrees'
              and registration.resolve() == registration and registration.is_dir(),
              'publication-worktree-registration-invalid')
    info = Path(root).stat()
    return {**workspace, 'registration': str(registration), 'device': info.st_dev, 'inode': info.st_ino}


def retire_publication_workspace(project, options, env, workspace, target):
    from .branch_alignment import _worktrees
    from .git_commit_remove import run as git

    integrated = git(project, options, env, 'merge-base', '--is-ancestor', workspace['commit'], target)
    c.require(integrated.returncode == 0, 'publication-worktree-integration-unconfirmed')
    root = workspace['root']
    registration = workspace['registration']
    if os.path.lexists(root):
        info = Path(root).lstat()
        c.require(stat.S_ISDIR(info.st_mode)
                  and (info.st_dev, info.st_ino) == (workspace['device'], workspace['inode']),
                  'publication-worktree-identity-changed')
        checkout = _publication_checkout(project, options, env, workspace)
        observed = git(checkout, options, env, 'rev-parse', '--absolute-git-dir')
        c.require(observed.returncode == 0 and os.fsdecode(observed.stdout.rstrip(b'\n')) == registration,
                  'publication-worktree-identity-changed')
        removed = git(project, options, env, 'worktree', 'remove', '--', root)
        c.require(removed.returncode == 0, 'publication-worktree-remove-unconfirmed')
    c.require(not os.path.lexists(root) and not os.path.lexists(registration)
              and root not in _worktrees(project, options, env), 'publication-worktree-removal-unconfirmed')


def adopt_predecessor_worktree(run):
    from .core.models import Run
    from .core.run_replacement import (
        CANCELLED, PREFLIGHT_REPLACEMENT, preflight_predecessor, require_preflight_only,
    )

    related = Run.objects.select_for_update().filter(
        project_id=run.project_id, change_record_id=run.change_record_id,
        configuration__has_key=KEY,
    ).exclude(pk=run.pk)
    candidates = [candidate for candidate in related
                  if candidate.configuration[KEY].get('state') not in ('RETIRED', 'TRANSFERRED')]
    if not candidates:
        return None
    c.require(len(candidates) == 1, 'git-worktree-ownership-ambiguous')
    previous = candidates[0]
    workspace = previous.configuration[KEY]
    if previous.state == CANCELLED:
        pending = run.configuration.get(PREFLIGHT_REPLACEMENT, {})
        c.require(pending.get('state') == 'WAITING_DELIVERY'
                  and pending.get('predecessor_pk') == previous.pk, 'git-worktree-owner-active')
        preflight_predecessor(run, pending)
        intact = require_preflight_only(previous, cancelled=True)
        c.require(intact['state'] == 'eligible' and not initial_files(run),
                  'run-replacement-preflight-worktree-protected')
    else:
        c.require(previous.actor_id == run.actor_id and previous.state == 'BLOCKED'
                  and not previous.suspension and c.no_pending(previous), 'git-worktree-owner-active')
    c.require(identity(run, workspace['root']) == workspace['identity'],
              'git-worktree-identity-changed')
    inherited = {**workspace, 'run_id': run.run_id}
    previous.configuration = {**previous.configuration, KEY: {
        **workspace, 'state': 'TRANSFERRED', 'destination_run': run.run_id,
    }}
    previous.save(update_fields=['configuration', 'updated'])
    run.configuration = {**run.configuration, KEY: inherited}
    run.save(update_fields=['configuration', 'updated'])
    c.event(run, 'git-worktree-adopted', {**inherited, 'previous_run': previous.run_id})
    return {'state': 'PREPARED', **inherited}


def verified_projection_base(project, options, env, isolated, commit, names):
    from .delivery_scope import index_entries, write_entries
    from .git_commit_remove import OID
    from .session_delivery import _git

    literal = {**env, 'GIT_LITERAL_PATHSPECS': '1', 'GIT_OPTIONAL_LOCKS': '0'}
    shared = _git(project, options, literal, 'diff', '--cached', '--quiet',
                  '--no-ext-diff', commit, '--', *names)
    c.require(shared.returncode == 0, 'git-worktree-projection-shared-index-divergent')
    before = index_entries(_git, project, options, isolated, set(names))
    published = index_entries(_git, project, options, literal, set(names))
    filemode = _git(project, options, env, 'config', '--bool', 'core.filemode')
    c.require(filemode.returncode in (0, 1), 'git-worktree-projection-mode-unavailable')
    check_mode = filemode.stdout.strip() != b'false'
    root = Path(project.root)
    keep = {}
    for path in names:
        local = c.safe_path(root, path, exists=False)
        old, new = before.get(path), published.get(path)
        matches = [item for item in (new, old) if item is None]
        if local.exists():
            c.require(local.is_file(), 'git-worktree-local-edits-protected', details={'path': path})
            object_id = _git(project, options, literal, 'hash-object', '--path=' + path, '--', path)
            oid = object_id.stdout.decode('ascii', 'strict').strip()
            c.require(object_id.returncode == 0 and OID.fullmatch(oid),
                      'git-worktree-projection-file-unavailable', details={'path': path})
            mode = '100755' if local.stat().st_mode & 0o100 else '100644'
            matches = [item for item in (new, old) if item and item[1] == oid
                       and item[0] in ('100644', '100755') and (not check_mode or item[0] == mode)]
        c.require(matches, 'git-worktree-local-edits-protected', details={'path': path})
        if matches[0] != old:
            keep[path] = matches[0]
    write_entries(_git, project, options, isolated, keep, len(commit))
    # Les écarts étrangers au delta restent non synchronisés dans cet index temporaire.
    refreshed = _git(project, options, isolated, 'update-index', '-q', '--refresh')
    c.require(refreshed.returncode == 0, 'git-worktree-projection-refresh-failed')
    observed = _git(project, options, isolated, 'write-tree')
    tree = observed.stdout.decode('ascii', 'strict').strip()
    c.require(observed.returncode == 0 and OID.fullmatch(tree), 'git-worktree-projection-baseline-failed')
    return tree, [path for path in names if path not in published]


SOURCE_PROJECTION = 'reconcile-published-worktree'
PROJECTION_EVENT = 'published-worktree-reconciled'


def projection_scope_required(run, scope):
    from .stage_actions import mandates_for

    return scope == 'change' and bool({'GIT', 'CICD'} & set(mandates_for(run)))


def _tree_entries(project, options, env, revision, names):
    from .git_commit_remove import OID
    from .session_delivery import _git

    if not names:
        return {}
    raw = _git(project, options, env, 'ls-tree', '-rz', revision, '--', *names)
    c.require(raw.returncode == 0, 'git-worktree-projection-tree-unavailable')
    result = {}
    for record in raw.stdout.split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, oid = metadata.decode('ascii').split()
        path = name.decode('utf-8')
        c.require(path in names and OID.fullmatch(oid), 'git-worktree-projection-tree-invalid')
        result[path] = (mode, oid) if kind == 'blob' else (kind, oid)
    return result


def _projection_preimage(project, options, env, name, old, target, check_mode):
    from .git_commit_remove import OID
    from .session_delivery import _git

    if any(entry and entry[0] not in ('100644', '100755') for entry in (old, target)):
        return 'unsupported-entry'
    try:
        path = c.safe_path(Path(project.root), name, exists=False)
        if not path.exists():
            return 'current' if target is None else 'pending' if old is None else 'missing-local-file'
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            return 'unsupported-local-file'
        observed = _git(project, options, env, 'hash-object', '--path=' + name, '--', name)
        after = path.lstat()
        if (before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_ctime_ns) != (
                after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_ctime_ns):
            return 'local-file-changed-during-inspection'
    except (OSError, c.Refused):
        return 'local-file-unavailable'
    oid = observed.stdout.decode('ascii').strip()
    if observed.returncode or not OID.fullmatch(oid):
        return 'local-file-unavailable'
    mode = '100755' if before.st_mode & stat.S_IXUSR else '100644'
    for label, entry in (('current', target), ('pending', old)):
        if entry and oid == entry[1] and (not check_mode or mode == entry[0]):
            return label
    return 'local-edits-protected'


def plan_projection(project, options, env, parent, commit, head, names):
    """Classifie uniquement les chemins imputables à la publication."""
    from .session_delivery import _git, _head

    names = sorted(set(names))
    result = {'state': 'SYNCHRONIZED', 'parent': parent, 'commit': commit, 'head': head,
              'paths': names, 'pending': [], 'conflicts': []}
    if not names:
        return result
    literal = {**env, 'GIT_LITERAL_PATHSPECS': '1', 'GIT_OPTIONAL_LOCKS': '0'}
    previous, published, target = (_tree_entries(project, options, literal, rev, names)
                                   for rev in (parent, commit, head))
    index_diff = _git(project, options, literal, 'diff', '--cached', '--name-only', '--no-renames',
                      '--no-ext-diff', '-z', head, '--', *names)
    c.require(index_diff.returncode == 0, 'git-worktree-projection-index-unavailable')
    indexed = set(index_diff.stdout.decode('utf-8').split('\0'))
    mode = _git(project, options, literal, 'config', '--bool', 'core.filemode')
    c.require(mode.returncode in (0, 1), 'git-worktree-projection-mode-unavailable')
    for name in names:
        old, new = previous.get(name), published.get(name)
        if name in indexed:
            observed = 'shared-index-divergent'
        elif target.get(name) != new:
            latest = _projection_preimage(project, options, literal, name, new, target.get(name),
                                          mode.stdout.strip() != b'false')
            observed = 'current' if latest == 'current' else 'published-entry-superseded'
        else:
            observed = _projection_preimage(project, options, literal, name, old, new,
                                            mode.stdout.strip() != b'false')
        if observed == 'pending':
            result['pending'].append(name)
        elif observed != 'current':
            result['conflicts'].append({'path': name, 'reason': observed, 'before': old,
                                        'published': new, 'target': target.get(name)})
    c.require(_head(project, options, literal)[1] == head, 'git-worktree-projection-head-changed')
    if result['pending'] or result['conflicts']:
        result['state'] = 'PENDING'
    return result


def apply_projection_paths(project, options, env, parent, commit, head, names):
    """Projette un delta isolé. L’index commun ne sert qu’à vérifier la cible."""
    from .delivery_scope import write_entries
    from .session_delivery import _git, _gitdir, _temp_index

    proof = plan_projection(project, options, env, parent, commit, head, names)
    pending = proof['pending']
    if not pending:
        return proof
    literal = {**env, 'GIT_LITERAL_PATHSPECS': '1', 'GIT_OPTIONAL_LOCKS': '0'}
    previous, published = (_tree_entries(project, options, literal, rev, pending) for rev in (parent, commit))
    temporary = _temp_index(str(_gitdir(project, options, literal)), project)
    os.unlink(temporary)
    isolated = {**literal, 'GIT_INDEX_FILE': temporary}

    def checked(*argv):
        result = _git(project, options, isolated, *argv)
        c.require(result.returncode == 0, 'git-worktree-projection-command-failed',
                  details={'operation': argv[0]})
        return result.stdout.decode('ascii').strip()

    try:
        checked('read-tree', '--empty')
        write_entries(_git, project, options, isolated, published, len(commit))
        candidate = checked('write-tree')
        checked('read-tree', '--empty')
        write_entries(_git, project, options, isolated, previous, len(commit))
        baseline = checked('write-tree')
        if previous:
            checked('update-index', '-q', '--refresh', '--', *sorted(previous))
        c.require(plan_projection(project, options, env, parent, commit, head, names) == proof,
                  'git-worktree-projection-preview-stale')
        checked('read-tree', '-m', '-u', baseline, candidate)
    finally:
        Path(temporary).unlink(missing_ok=True)
        Path(temporary + '.lock').unlink(missing_ok=True)
    observed = plan_projection(project, options, env, parent, commit, head, names)
    return {**observed, 'applied': sorted(set(pending) - set(observed['pending'])
            - {item['path'] for item in observed['conflicts']})}


def projection_for_delivery(delivery, *, apply=False):
    from .core.models import GitFileReservation, GitSessionEffect
    from .git_commit_remove import context
    from .reports_git import report_path
    from .session_delivery import _git, _head, managed_statistics_path

    project = delivery.project
    options, env = context(project)
    branch, head = _head(project, options, env)
    commit = delivery.commit_oid
    previous = None
    names = []
    try:
        c.require(branch == delivery.plan['git']['branch'] and commit
                  and _git(project, options, env, 'merge-base', '--is-ancestor', commit, head).returncode == 0,
                  'git-worktree-projection-target-changed')
        parent = _git(project, options, env, 'rev-parse', '--verify', commit + '^')
        c.require(parent.returncode == 0, 'git-worktree-published-parent-unavailable')
        previous = parent.stdout.decode('ascii').strip()
        delta = _git(project, options, env, 'diff', '--name-only', '--no-renames',
                     '-z', previous, commit, '--')
        c.require(delta.returncode == 0, 'git-worktree-projection-tree-unavailable')
        names = set(delta.stdout.decode('utf-8').split('\0')) - {''}
        owned = set(delivery.git_index.origin.get('staged_sources', ()))
        names = sorted(name for name in names | owned if not managed_statistics_path(name)
                       and (name in owned or not report_path(name)))
        proof = plan_projection(project, options, env, previous, commit, head, names)
        if not proof['pending']:
            return proof
        reserved = set(GitFileReservation.objects.filter(
            project=project, path__in=proof['pending'], active=True,
        ).exclude(git_index_id=delivery.git_index_id).values_list('path', flat=True))
        uncertain = GitSessionEffect.objects.filter(run__project=project, state='UNKNOWN').exists()
        if uncertain:
            return {**proof, 'state':'PENDING', 'reason':'git-worktree-projection-effect-protected'}
        if apply and set(proof['pending']) - reserved:
            eligible = [name for name in names if name not in reserved]
            result = apply_projection_paths(project, options, env, previous, commit, head, eligible)
            proof = {**plan_projection(project, options, env, previous, commit, head, names),
                     'applied':result.get('applied', [])}
        if reserved:
            proof['conflicts'].extend({'path':path,'reason':'foreign-reservation'}
                                      for path in sorted(reserved))
            proof['pending'] = [path for path in proof['pending'] if path not in reserved]
        return proof
    except (c.Refused, OSError) as error:
        return {'state': 'PENDING', 'reason': getattr(error,'code','git-worktree-projection-unavailable'),
                'commit': commit, 'parent': previous, 'head': head, 'paths': names,
                'pending': [], 'conflicts': [], 'details': getattr(error,'details',None)}


def source_projection_delivery(run):
    from .core.models import GitDelivery

    entry = run.configuration.get('stage_protocol', {}).get('active', {}).get('11', {})
    publication = entry.get('cab', {})
    if not projection_scope_required(run, publication.get('scope')):
        return None
    return GitDelivery.objects.filter(run=run, version=publication.get('version'), state='COMPLETED',
                                      plan__publication_ref=publication.get('reference')).first()


def sealed_publication_matches(delivery, receipt):
    """Recognize the delivery proof that CAB selected when sealing its RUN."""
    from .core.run_evidence import identity

    revision = delivery.plan.get('source_revision')
    if receipt.get('delivered') is not True or not revision:
        return False
    if receipt.get('source_revision') == revision:
        return True
    producer = delivery.plan.get('evidence_producer')
    if producer != 'cab-delivery:' + delivery.project_id:
        return False
    selected = {(proof.get('id'), proof.get('digest'), proof.get('rule_id'))
                for proof in receipt.get('proofs', []) if isinstance(proof, dict)}
    evidence = delivery.run.finalization_evidence.filter(
        source='producer:' + producer, payload__kind='publication', payload__result='passed',
        payload__scope=identity(delivery.run), payload__reference=f'cab-delivery-{delivery.pk}',
        payload__source_revision=revision,
    )
    return any(row.digest == c.digest(row.payload)
               and (row.pk, row.digest, row.payload['rule_id']) in selected for row in evidence)


def verified_publication_successor(delivery, branch, head, options, env):
    """Retrouve une publication terminale qui couvre la tête ayant succédé au reçu."""
    from .core.models import GitDelivery
    from .core.run_lifecycle import terminal_proof
    from .session_delivery import _git

    if branch != delivery.plan.get('git', {}).get('branch'):
        return None
    if _git(delivery.project, options, env, 'merge-base', '--is-ancestor',
            delivery.commit_oid, head).returncode:
        return None
    successors = GitDelivery.objects.filter(
        project=delivery.project, commit_oid=head, state='COMPLETED', run__state='CLOSED',
    ).exclude(pk=delivery.pk).select_related('run')
    for successor in successors:
        if successor.plan.get('git', {}).get('branch') != branch:
            continue
        sealed = terminal_proof(successor.run)['receipt']
        if not sealed_publication_matches(successor, sealed):
            continue
        forges = successor.plan.get('forges', ())
        steps = {step.key: step.receipt for step in successor.steps.filter(state='COMPLETED')}
        if forges and all(
            (receipt := steps.get('verify:' + forge['name'], {})).get('verified') is True
            and receipt.get('commit') == successor.commit_oid and receipt.get('branch') == forge['branch']
            for forge in forges
        ):
            return successor
    return None


def source_projection_issue(run, *, closing=False):
    delivery = source_projection_delivery(run)
    if delivery is None:
        return None
    recorded = delivery.plan.get('workspace_projection') or {}
    if recorded.get('state') != 'SYNCHRONIZED':
        return 'publication-source-projection-pending'
    from .git_commit_remove import context
    from .session_delivery import _head

    try:
        observed = projection_for_delivery(delivery)
        if observed['state'] == 'SYNCHRONIZED':
            return None
        if (closing and recorded.get('commit') == delivery.commit_oid and not observed.get('pending')
                and observed.get('conflicts')
                and all(item['reason'] == 'published-entry-superseded' and item.get('target')
                        for item in observed['conflicts'])):
            options, env = context(delivery.project)
            branch, head = _head(delivery.project, options, env)
            if head == observed['head'] and verified_publication_successor(delivery, branch, head, options, env):
                return None
    except (c.Refused, OSError):
        return 'publication-source-projection-unavailable'
    return 'publication-source-projection-pending'


def published_projection_proof(run):
    delivery = source_projection_delivery(run)
    c.require(delivery is not None and run.stage in (11, 12) and c.no_pending(run)
              and source_projection_issue(run) is not None,
              'publication-source-projection-recovery-not-needed')
    proof = projection_for_delivery(delivery)
    return {'action': SOURCE_PROJECTION, 'delivery_id': delivery.pk, 'projection': proof,
            'commit': delivery.commit_oid, 'source_revision': delivery.plan['source_revision']}


def resume_published_projection(run, proof, request_id):
    from .core.models import Event, GitDelivery

    delivery = GitDelivery.objects.select_for_update().get(pk=proof['delivery_id'], run=run)
    c.require(all(proof.get(key) == value for key, value in published_projection_proof(run).items()),
              'run-recovery-preview-stale')
    result = projection_for_delivery(delivery, apply=True)
    previous = delivery.plan.get('workspace_projection')
    delivery.plan = {**delivery.plan, 'workspace_projection': result}
    delivery.save(update_fields=['plan', 'updated'])
    Event.objects.create(project=run.project, run=run, kind=PROJECTION_EVENT,
                         data={'request_id': request_id, 'delivery_id': delivery.pk,
                               'previous': previous, 'result': result})
    return result


def project_published_tree(run, commit, *, verify_delta=False):
    """Applique le delta publié à la copie principale seulement si Git le permet."""
    from .git_commit_remove import context
    from .preexisting_git import git_guard
    from .session_delivery import _git, _gitdir, _head, _temp_index

    if KEY not in run.configuration:
        return None
    project = run.project
    options, env = context(project)
    with git_guard():
        branch, head = _head(project, options, env)
        if head != commit or branch != run.configuration[KEY]['target']:
            return {'state': 'PENDING', 'reason': 'git-worktree-target-changed', 'commit': commit}
        parent = _git(project, options, env, 'rev-parse', '--verify', commit + '^')
        c.require(parent.returncode == 0, 'git-worktree-published-parent-unavailable')
        previous = parent.stdout.decode('ascii', 'strict').strip()
        temporary = _temp_index(str(_gitdir(project, options, env)), project)
        os.unlink(temporary)
        isolated = {**env, 'GIT_INDEX_FILE': temporary}
        try:
            baseline = _git(project, options, isolated, 'read-tree', previous)
            c.require(baseline.returncode == 0, 'git-worktree-projection-baseline-failed')
            start = previous
            if verify_delta:
                delta = _git(project, options, env, 'diff', '--name-only', '--no-renames',
                             '-z', previous, commit, '--')
                c.require(delta.returncode == 0, 'git-worktree-projection-baseline-failed')
                names = [name.decode('utf-8', 'strict') for name in delta.stdout.split(b'\0') if name]
                if not names:
                    return {'state': 'SYNCHRONIZED', 'reason': None, 'commit': commit, 'parent': previous}
                start, absent = verified_projection_base(project, options, env, isolated, commit, names)
            applied = _git(project, options, isolated, 'read-tree', '-m', '-u', start, commit)
            c.require(applied.returncode == 0, 'git-worktree-local-edits-protected')
            if verify_delta:
                checked = _git(project, options, {**isolated, 'GIT_LITERAL_PATHSPECS': '1'},
                               'diff', '--quiet', '--no-ext-diff', commit, '--', *names)
                shared = _git(project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                              'diff', '--cached', '--quiet', commit, '--', *names)
                c.require(checked.returncode == shared.returncode == 0 and all(
                    not os.path.lexists(Path(project.root)/path) for path in absent
                ), 'git-worktree-projection-unconfirmed')
            return {'state': 'SYNCHRONIZED', 'reason': None, 'commit': commit, 'parent': previous}
        except c.Refused as error:
            if not verify_delta and error.code != 'git-worktree-local-edits-protected':
                raise
            return {'state': 'PENDING', 'reason': error.code, 'commit': commit, 'parent': previous,
                    **({'details': error.details} if error.details else {})}
        finally:
            Path(temporary).unlink(missing_ok=True)
            Path(temporary + '.lock').unlink(missing_ok=True)


def refresh_baseline(run, *, preview=False, resolutions=None, expected_digest=None):
    """Amène le worktree à la cible courante avant une nouvelle qualification."""
    from .core.models import GitSessionIndex
    from .git_commit_remove import context
    from .session_delivery import _git, _head
    from .worktree_reconciliation import checkout

    workspace = run.configuration.get(KEY)
    if not workspace:
        return
    options, env = context(run.project)
    target, head = _head(run.project, options, env)
    c.require(target == workspace['target'], 'git-worktree-target-changed')
    if head == workspace['base']:
        c.require(expected_digest is None or resolutions != {},
                  'git-worktree-reconciliation-preview-stale')
        return {'state': 'CURRENT', 'target': head}
    c.require(c.no_pending(run), 'git-worktree-reconciliation-effects-protected')
    index = GitSessionIndex.objects.select_for_update().filter(
        change_id=run.change_record_id, session_id=run.coding_session_id,
    ).first()
    c.require(index is None or index.state == 'PENDING' and index.base_head == workspace['base'],
              'git-worktree-index-already-frozen')
    source = source_project(run)
    branch, previous = _head(source, options, env)
    c.require(branch == 'refs/heads/' + workspace['branch'] and previous == workspace['base'],
              'git-worktree-branch-changed')
    ancestor = _git(run.project, options, env, 'merge-base', '--is-ancestor', previous, head)
    c.require(ancestor.returncode == 0, 'git-worktree-target-divergent')

    approved_preview = expected_digest is not None
    clean_advance = False
    clean_proof = None
    if (preview or approved_preview) and not resolutions:
        status = _git(source, options, env, 'status', '--porcelain', '-z',
                      '--untracked-files=all', '--ignore-submodules=none')
        c.require(status.returncode == 0, 'git-worktree-reconciliation-status-unavailable')
        if not status.stdout:
            clean_proof = {'state': 'READY', 'strategy': 'fast-forward',
                           'identity': workspace['identity'], 'branch': branch,
                           'previous': previous, 'target_branch': target, 'target': head}
            clean_proof['digest'] = c.digest(clean_proof)
            if preview:
                return clean_proof
            c.require(clean_proof['digest'] == expected_digest
                      and _head(run.project, options, env) == (target, head),
                      'git-worktree-reconciliation-preview-stale')
            clean_advance = True

    def advance_reference():
        moved = _git(source, options, env, 'update-ref', branch, head, previous)
        c.require(moved.returncode == 0, 'git-worktree-reconciliation-unconfirmed')

    evidence = {}
    updated = None
    if clean_advance or not (preview or approved_preview or resolutions):
        checkout_options = materialization_options(source, source.root, options)
        updated = _git(source, checkout_options, env, 'read-tree', '-m', '-u', previous, head)
    if clean_advance:
        c.require(updated is not None and updated.returncode == 0,
                  'git-worktree-reconciliation-preview-stale')
        evidence = {'strategy': 'fast-forward', 'preview_digest': clean_proof['digest']}
    if updated is not None and updated.returncode == 0:
        advance_reference()
    else:
        finished = index.origin.get('finished_writes', {}) if index is not None else {}
        recorded = {**workspace.get('initial_files', {}), **finished}
        with checkout(source, run.project, options, env, target, previous, head, branch, recorded,
                      preview=preview, resolutions=resolutions, expected_digest=expected_digest) as evidence:
            if preview:
                return evidence
            advance_reference()
        if index is not None:
            index.origin = {**index.origin, 'finished_writes': {
                **finished, **{path: value for path, value in evidence['after'].items() if path in finished},
            }}
    if index is not None:
        index.base_head = head
        index.save(update_fields=['base_head', 'origin', 'updated'])
    run.configuration = {**run.configuration, KEY: {**workspace, 'base': head}}
    run.save(update_fields=['configuration', 'updated'])
    receipt = {'state': 'RECONCILED', 'previous': previous, 'target': head}
    c.event(run, 'git-worktree-baseline-refreshed', {**receipt, 'writes': evidence})
    return receipt


def reconcile_open_index(actor, data, resolutions, *, preview):
    """Réconcilie le même index qualifié sans l'effacer ni émettre un commit."""
    from django.db import transaction
    from .core.models import Event, GitDelivery, GitFileReservation, GitSessionEffect, GitSessionIndex, Lease, Run
    from .delivery_scope import index_entries, write_entries
    from .git_commit_remove import context
    from .preexisting_git import git_guard
    from .session_delivery import _changed_paths, _copy_session_index, _git, _head, _index_digest, _temp_index
    from .session_git import _reference_hook_safe, _written_fingerprint
    from .worktree_reconciliation import _checked, _oid, checkout, reconciled_index_entries

    with git_guard():
        with transaction.atomic():
            run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True)
            index = GitSessionIndex.objects.select_for_update().filter(
                change_id=run.change_record_id, session_id=run.coding_session_id, state='OPEN',
            ).first()
            if index is None:
                return None
            initial = run.configuration.get(KEY)
            if not preview:
                request = c.identifier(data['request_id'])
                request_digest = c.digest(data)
                prior = Event.objects.filter(run=run, kind='git-worktree-open-index-reconciled',
                                             data__request_id=request).first()
                if prior:
                    c.require(prior.data['request_digest'] == request_digest,
                              'git-worktree-reconciliation-request-conflict')
                    return prior.data['receipt']
            c.working(run)
            c.require(initial and run.stage is not None and run.stage <= 6 and view(run)['state'] == 'PREPARED'
                      and c.no_pending(run) and not GitDelivery.objects.filter(run=run).exists()
                      and not GitFileReservation.objects.filter(git_index=index, active=True).exists()
                      and not Lease.objects.filter(run=run, state='HELD').exists(),
                      'git-worktree-reconciliation-effects-protected')
            c.require(index.base_head == initial['base'], 'git-worktree-reconciliation-base-divergent')
            c.require(preview or isinstance(resolutions, dict)
                      and isinstance(data['authorization'], str) and data['authorization'].strip(),
                      'git-worktree-reconciliation-authorization-required', 403)
        project = run.project
        source = source_project(run)
        options, env = context(project)
        env = {**env, 'GIT_OPTIONAL_LOCKS': '0'}
        branch, head = _head(project, options, env)
        private, base = _head(source, options, env)
        c.require(branch == initial['target'] and private == 'refs/heads/' + initial['branch'] and base == index.base_head,
                  'git-worktree-branch-changed')
        if head == base:
            return {'state': 'CURRENT', 'target': head}
        c.require(_git(project, options, env, 'merge-base', '--is-ancestor', base, head).returncode == 0,
                  'git-worktree-target-divergent')
        own = {**env, 'GIT_INDEX_FILE': index.index_path}
        before = _index_digest(index.index_path, project.owner_uid)
        names = set(_changed_paths(project, options, own, base))
        staged = index_entries(_git, project, options, own, names)
        c.require(names and own_index_clean(source, options, own)
                  and _git(project, options, own, 'diff', '--cached', '--quiet', index.keep_oid, '--').returncode == 0,
                  'git-worktree-reconciliation-index-dirty')
        recorded = {path: _written_fingerprint(source, path) for path in sorted(names)}
        c.require(all(item is not None for path, item in recorded.items() if path in staged),
                  'git-worktree-reconciliation-file-unavailable')
        args = (source, project, options, env, branch, base, head, private, recorded)
        with checkout(*args, preview=True, resolutions=resolutions) as checked:
            if checked['state'] == 'CONFLICT':
                return checked if preview else _reconciliation_conflict(checked)
        entries = reconciled_index_entries(staged, names, checked['entries'])
        candidate = _temp_index(str(Path(index.index_path).parent), project)
        try:
            os.unlink(candidate)
            target = {**env, 'GIT_INDEX_FILE': candidate}
            _checked(project, options, target, 'read-tree', head)
            write_entries(_git, project, options, target, entries, len(head))
            tree = _oid(project, options, target, 'write-tree')
            proof = {'previous': base, 'target': head, 'index': index.pk,
                     'keep_oid': index.keep_oid, 'tree': tree, 'worktree_digest': checked['digest']}
            fingerprint = c.digest(proof)
            result = {'state': 'READY', **proof, 'digest': fingerprint, 'diffs': checked['diffs'],
                      'paths': sorted(names), 'requalification_required': True}
            if preview:
                return result
            c.require(data['digest'] == fingerprint, 'git-worktree-reconciliation-preview-stale')
            with transaction.atomic():
                locked = GitSessionIndex.objects.select_for_update().get(pk=index.pk)
                c.require(locked.state == 'OPEN' and locked.base_head == base and locked.keep_oid == index.keep_oid
                          and _index_digest(index.index_path, project.owner_uid) == before,
                          'git-worktree-reconciliation-preview-stale')
                c.require(not GitSessionEffect.objects.filter(run=run, request_id=request).exists(),
                          'git-worktree-reconciliation-effect-unresolved')
                effect = GitSessionEffect.objects.create(
                    run=run, git_index=locked, request_id=request, request_digest=request_digest,
                    state='RUNNING', receipt={**proof, 'index_sha256_before': before, 'phase': 'prepared'},
                    origin={'run_id': run.run_id, 'session_id': run.session_id},
                )
            backup = index.index_path + '.reconciliation-' + str(effect.pk)
            backup_ref = 'refs/cab/session-reconciliation/' + Path(index.index_path).stem + '/' + str(effect.pk)
            base_ref = 'refs/cab/session-base/' + Path(index.index_path).stem
            try:
                fd = os.open(backup, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
                try:
                    os.fchown(fd, project.owner_uid, project.owner_gid if project.owner_gid is not None else -1)
                finally:
                    os.close(fd)
                _copy_session_index(index.index_path, backup, project.owner_uid)
                with open(backup, 'rb') as stream:
                    os.fsync(stream.fileno())
                c.require(_index_digest(backup, project.owner_uid) == before,
                          'git-worktree-reconciliation-backup-divergent')
                GitSessionEffect.objects.filter(pk=effect.pk).update(
                    receipt={**effect.receipt, 'backup': backup, 'backup_ref': backup_ref,
                             'index_sha256_candidate': _index_digest(candidate, project.owner_uid)})
                with checkout(*args, resolutions=resolutions, expected_digest=checked['digest']):
                    c.require(own_index_clean(source, options, target), 'git-worktree-reconciliation-index-divergent')
                    _reference_hook_safe(project, options, env)
                    commands = ['start', f'verify {branch} {head}', f'update {private} {head} {base}',
                                f'update {base_ref} {head} {base}', f'update {index.keep_ref} {tree} {index.keep_oid}',
                                f'create {backup_ref} {index.keep_oid}', 'prepare', 'commit']
                    updated = _git(project, options, env, 'update-ref', '--stdin',
                                   data=('\n'.join(commands) + '\n').encode('ascii'))
                    c.require(updated.returncode == 0, 'git-worktree-reconciliation-reference-conflict')
                    c.require(_index_digest(index.index_path, project.owner_uid) == before,
                              'git-worktree-reconciliation-index-divergent')
                    os.replace(candidate, index.index_path)
                    fingerprint = _index_digest(index.index_path, project.owner_uid)
                    finished = {path: _written_fingerprint(source, path) for path in names}
                    with transaction.atomic():
                        locked = GitSessionIndex.objects.select_for_update().get(pk=index.pk)
                        current = Run.objects.select_for_update().get(pk=run.pk)
                        locked.base_head, locked.keep_oid = head, tree
                        locked.origin = {**locked.origin, 'finished_writes': {
                            **locked.origin.get('finished_writes', {}), **finished},
                            'open_index_reconciliation': {'request_id': request, 'backup_ref': backup_ref}}
                        locked.save(update_fields=['base_head','keep_oid','origin','updated'])
                        current.configuration = {**current.configuration, KEY: {**initial, 'base': head}}
                        current.save(update_fields=['configuration','updated'])
                        receipt = {**proof, 'state': 'RECONCILED', 'request_id': request,
                                   'new_index_sha256': fingerprint, 'backup': backup,
                                   'backup_ref': backup_ref, 'requalification_required': True}
                        GitSessionEffect.objects.filter(pk=effect.pk,state='RUNNING').update(state='COMPLETED',receipt=receipt)
                        Event.objects.create(project=project, run=current, kind='git-worktree-open-index-reconciled',
                                             data={'request_id':request,'request_digest':request_digest,
                                                   'authorization':data['authorization'],'receipt':receipt})
                        return receipt
            except Exception:
                GitSessionEffect.objects.filter(pk=effect.pk,state='RUNNING').update(state='UNKNOWN')
                raise
        finally:
            Path(candidate).unlink(missing_ok=True)
            Path(candidate+'.lock').unlink(missing_ok=True)


def own_index_clean(project, options, env):
    from .session_delivery import _git

    return _git(project,options,env,'diff','--quiet','--no-ext-diff','--').returncode == 0


def _reconciliation_conflict(preview):
    raise c.Refused('git-worktree-content-conflict', details={'paths': sorted(preview['conflicts'])})



def interrupted_open_index_proof(run, index, effect):
    """Observe une réconciliation interrompue sans écrire dans Git."""
    from .git_commit_remove import OID, context
    from .session_delivery import _changed_paths, _git, _head, _index_digest, _copy_session_index, _temp_index
    from .session_git import _index_path, _written_fingerprint

    proof = effect.receipt
    workspace = view(run)
    c.require(effect.state == 'UNKNOWN' and effect.origin.get('run_id') == run.run_id
              and effect.origin.get('session_id') == run.session_id and proof.get('phase') == 'prepared'
              and proof.get('index') == index.pk and index.state == 'OPEN'
              and workspace.get('state') == 'PREPARED'
              and proof.get('previous') == index.base_head == workspace.get('base')
              and proof.get('keep_oid') == index.keep_oid, 'git-open-index-recovery-receipt-divergent')
    previous, target, tree, keep_oid = (proof.get(name, '') for name in ('previous', 'target', 'tree', 'keep_oid'))
    c.require(all(isinstance(oid, str) and OID.fullmatch(oid) for oid in (previous, target, tree, keep_oid))
              and previous != target, 'git-open-index-recovery-receipt-divergent')
    project = run.project
    source = source_project(run)
    options, env = context(project)
    env = {**env, 'GIT_OPTIONAL_LOCKS': '0'}
    name = Path(index.index_path).stem
    backup = Path(index.index_path + '.reconciliation-' + str(effect.pk))
    backup_ref = 'refs/cab/session-reconciliation/' + name + '/' + str(effect.pk)
    c.require(index.index_path == _index_path(project, index, options, env, existing_only=True)
              and index.keep_ref == 'refs/cab/session-index/' + name
              and proof.get('backup') == str(backup) and proof.get('backup_ref') == backup_ref,
              'git-open-index-recovery-index-divergent')
    for path in (Path(index.index_path), backup):
        info = path.lstat()
        c.require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == project.owner_uid,
                  'git-open-index-recovery-index-divergent')

    def read_oid(ref):
        result = _git(project, options, env, 'rev-parse', '--verify', ref)
        c.require(result.returncode == 0, 'git-open-index-recovery-reference-divergent')
        return result.stdout.decode('ascii').strip()

    c.require(_head(project, options, env) == (workspace['target'], target)
              and _head(source, options, env) == ('refs/heads/' + workspace['branch'], target)
              and read_oid('refs/cab/session-base/' + name) == target
              and read_oid(index.keep_ref) == tree and read_oid(backup_ref) == keep_oid
              and _git(project, options, env, 'merge-base', '--is-ancestor', previous, target).returncode == 0,
              'git-open-index-recovery-reference-divergent')
    current = {**env, 'GIT_INDEX_FILE': index.index_path}
    saved = {**env, 'GIT_INDEX_FILE': str(backup)}
    current_hash = _index_digest(index.index_path, project.owner_uid)
    backup_hash = _index_digest(str(backup), project.owner_uid)
    c.require(backup_hash == proof.get('index_sha256_before')
              and (not proof.get('index_sha256_candidate') or current_hash == proof['index_sha256_candidate'])
              and _git(project, options, saved, 'diff', '--cached', '--quiet', keep_oid, '--').returncode == 0
              and _git(project, options, current, 'diff', '--cached', '--quiet', tree, '--').returncode == 0,
              'git-open-index-recovery-index-divergent')
    extra = _git(source, options, current, 'ls-files', '--others', '--exclude-standard', '-z')
    temporary = Path(_temp_index(str(Path(index.index_path).parent), project))
    try:
        _copy_session_index(index.index_path, temporary, project.owner_uid)
        compared = own_index_clean(source, options, {**env, 'GIT_INDEX_FILE': str(temporary)})
    finally:
        temporary.unlink(missing_ok=True)
        Path(str(temporary) + '.lock').unlink(missing_ok=True)
    c.require(compared and extra.returncode == 0 and not extra.stdout
              and _git(source, options, env, 'diff', '--cached', '--quiet', target, '--').returncode == 0,
              'git-open-index-recovery-worktree-divergent')
    c.require(_index_digest(index.index_path, project.owner_uid) == current_hash
              and _index_digest(str(backup), project.owner_uid) == backup_hash,
              'git-open-index-recovery-index-divergent')
    names = _changed_paths(project, options, saved, previous)
    c.require(names and set(_changed_paths(project, options, current, target)) <= set(names),
              'git-open-index-recovery-paths-divergent')
    written = {path: _written_fingerprint(source, path) for path in names}
    return {'effect_id': effect.pk, 'index_id': index.pk, 'target': target, 'tree': tree,
            'previous': previous, 'backup_ref': backup_ref, 'index_sha256': current_hash,
            'backup_sha256': backup_hash, 'original_receipt_digest': c.digest(proof),
            'written': written}


def reconcile_interrupted_open_index(actor, data, *, preview):
    """Réconcilie le reçu existant sans rejouer les écritures Git."""
    from .core.models import Event, GitDelivery, GitFileReservation, GitSessionEffect, GitSessionIndex
    from .core.models import Lease, Maintenance, Operation, Project, TerminalGitCommit
    from .delivery_recovery import admin
    from .preexisting_git import git_guard
    from .requested_effects import pending

    admin(actor)
    fields = {'project_id', 'run_id', 'effect_id'}
    if not preview:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(set(data) == fields and type(data['effect_id']) is int and data['effect_id'] > 0,
              'git-open-index-recovery-fields-invalid', 400)
    with git_guard(), transaction.atomic():
        Project.objects.select_for_update(no_key=True).get(pk=data['project_id'])
        run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False, lock=True)
        if not preview:
            key = c.identifier(data['request_id'])
            authorization = data['authorization']
            c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
                      'git-open-index-recovery-authorization-required', 400)
            request_digest = c.digest(data)
            prior = Event.objects.filter(run=run, kind='git-worktree-open-index-recovered',
                                         data__request_id=key).first()
            if prior:
                c.require(prior.data['request_digest'] == request_digest,
                          'git-worktree-reconciliation-request-conflict')
                return prior.data['receipt']
        c.working(run)
        index = GitSessionIndex.objects.select_for_update().filter(
            change_id=run.change_record_id, session_id=run.coding_session_id, state='OPEN').first()
        effect = GitSessionEffect.objects.select_for_update().filter(
            run=run, git_index=index, pk=data['effect_id'], state='UNKNOWN').first() if index else None
        c.require(effect is not None, 'git-open-index-recovery-receipt-unavailable')
        c.require(run.mode == 'direct' and run.stage is not None and run.stage <= 6 and not run.suspension
                  and not run.review and not run.mandate.get('native_frozen_at')
                  and not run.mandate.get('legacy_snapshot_id')
                  and not Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists()
                  and not pending(run) and not GitDelivery.objects.filter(run=run).exists()
                  and not TerminalGitCommit.objects.filter(run=run).exists()
                  and not Operation.objects.filter(run=run).exclude(state__in=c.TERMINAL).exists()
                  and not GitSessionEffect.objects.filter(git_index=index,
                      state__in=('INTENT', 'RUNNING', 'UNKNOWN')).exclude(pk=effect.pk).exists()
                  and not GitFileReservation.objects.filter(git_index=index, active=True).exists()
                  and not Lease.objects.filter(run=run, state='HELD').exists(),
                  'git-open-index-recovery-effects-protected')
        try:
            proof = interrupted_open_index_proof(run, index, effect)
        except (OSError, UnicodeError) as error:
            raise c.Refused('git-open-index-recovery-file-unavailable') from error
        fingerprint = c.digest(proof)
        if preview:
            return {'state': 'READY', 'proof': proof, 'expected_digest': fingerprint, 'effects_issued': False}
        c.require(data['expected_digest'] == fingerprint, 'git-open-index-recovery-preview-stale')
        original = effect.receipt
        index.base_head, index.keep_oid = proof['target'], proof['tree']
        index.origin = {**index.origin, 'finished_writes': {
            **index.origin.get('finished_writes', {}), **proof['written']},
            'open_index_reconciliation': {'request_id': key, 'backup_ref': proof['backup_ref']}}
        index.save(update_fields=['base_head', 'keep_oid', 'origin', 'updated'])
        run.configuration = {**run.configuration, KEY: {
            **run.configuration[KEY], 'base': proof['target']}}
        run.save(update_fields=['configuration', 'updated'])
        receipt = {'state': 'RECONCILED', 'request_id': key, 'run_id': run.run_id,
                   'effect_id': effect.pk, 'original_state': 'UNKNOWN', 'proof_digest': fingerprint,
                   'previous': proof['previous'], 'target': proof['target'], 'tree': proof['tree'],
                   'backup_ref': proof['backup_ref'], 'git_replayed': False, 'requalification_required': True}
        effect.state = 'COMPLETED'
        effect.receipt = {**original, **receipt}
        effect.save(update_fields=['state', 'receipt', 'updated'])
        c.event(run, 'git-worktree-open-index-recovered', {
            'request_id': key, 'request_digest': request_digest, 'authority': actor.pk,
            'authorization': authorization, 'original_receipt': original, 'proof': proof, 'receipt': receipt})
        return receipt


def reconcile(actor, data, *, preview):
    from .preexisting_git import git_guard

    required = {'project_id', 'run_id'}
    if not preview:
        required |= {'request_id', 'digest', 'authorization'}
    c.require(required <= set(data) <= required | {'resolutions'}, 'git-worktree-reconciliation-fields-invalid', 400)
    resolutions = data.get('resolutions')
    result = reconcile_open_index(actor, data, resolutions, preview=preview)
    if result is not None:
        return result
    with git_guard(), transaction.atomic():
        run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True)
        if not preview:
            from .core.models import Event
            request_id = c.identifier(data['request_id'])
            fingerprint = c.digest(data)
            prior = Event.objects.filter(run=run, kind='git-worktree-reconciliation-applied',
                                         data__request_id=request_id).first()
            if prior:
                c.require(prior.data['fingerprint'] == fingerprint, 'git-worktree-reconciliation-request-conflict')
                return prior.data['receipt']
            c.require(isinstance(resolutions, dict) and isinstance(data['authorization'], str)
                      and bool(data['authorization'].strip()), 'git-worktree-reconciliation-authorization-required', 403)
            digest = data['digest']
            c.require(isinstance(digest, str) and len(digest) == 64,
                      'git-worktree-reconciliation-preview-stale')
        c.working(run)
        c.require(run.stage is not None and run.stage <= 6 and view(run)['state'] == 'PREPARED',
                  'git-worktree-reconciliation-stage-invalid')
        from .stage_reservations import current, recovery_status

        recovery = recovery_status(run, current(run))
        c.require(not recovery, 'stage-write-recovery-required', details=recovery)
        receipt = refresh_baseline(run, preview=preview, resolutions=resolutions,
                                   expected_digest=data.get('digest'))
        if not preview:
            c.event(run, 'git-worktree-reconciliation-applied', {
                'request_id': request_id, 'fingerprint': fingerprint,
                'authorization': data['authorization'], 'receipt': receipt,
            })
        return receipt


def retire_closed(run_id):
    """Réévalue l'intention de retrait de la publication à la clôture du RUN."""
    from .branch_alignment import resume_publication_retirements

    resume_publication_retirements(run_id)
