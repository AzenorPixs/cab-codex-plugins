"""Reprise administrative d'un index privé ouvert avant le premier commit."""

import os
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import shutil
import stat

from django.db import transaction

from .core import commands as c
from .core.models import (
    Event, GitDelivery, GitFileReservation, GitSessionEffect, GitSessionIndex,
    ProjectArtifactBuild, ProjectForgeArtifactPublication, Run,
)
from .delivery_scope import write_entries
from .git_commit_remove import OID, context
from .preexisting_git import git_guard
from .session_delivery import _git, _gitdir, _head, _index_digest, _temp_index
from .session_git import _index_path, _reference_hook_safe, _visible_entry, _written_fingerprint, test_file


PROTECTED = ('INTENT', 'RUNNING', 'UNKNOWN')
DELIVERY_PROTECTED = ('PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN')
RECEIPT = 'unborn-session-index-rebound'


@transaction.atomic
def attach_pending_indexes(project, head):
    """Rattache les index encore sans fichier au premier commit créé sous verrou Git."""
    indexes = GitSessionIndex.objects.select_for_update().filter(
        change__project=project, base_head='', state='PENDING', index_path='', keep_ref='', keep_oid='',
        initial_run__state='WORKING')
    for index in indexes:
        if index.effects.filter(state__in=PROTECTED).exists():
            continue
        index.base_head = head
        index.save(update_fields=['base_head', 'updated'])
        c.event(index.initial_run, 'session-index-first-commit-attached', {'index_id': index.pk, 'head': head})


def _entries(project, options, env, *args, indexed=False):
    observed = _git(project, options, env, *args)
    c.require(observed.returncode == 0 and len(observed.stdout) <= 4194304,
              'unborn-index-entries-unavailable')
    entries = {}
    try:
        for row in observed.stdout.split(b'\0'):
            if not row:
                continue
            metadata, name = row.split(b'\t', 1)
            path = name.decode('utf-8')
            if indexed:
                mode, oid, stage = metadata.decode('ascii').split()
                c.require(stage == '0', 'unborn-index-unmerged')
            else:
                mode, _, oid = metadata.decode('ascii').split()
            c.require(path not in entries and OID.fullmatch(oid), 'unborn-index-entries-invalid')
            entries[path] = mode, oid
    except (ValueError, UnicodeError) as error:
        raise c.Refused('unborn-index-entries-invalid', 409) from error
    return entries


def _stage(run, version):
    from .stage_reservations import current

    entry = current(run)
    cab = entry.get('cab', {})
    c.require(entry.get('stage') == 11 and cab.get('state') == 'FAILED'
              and cab.get('execution_finished') is True
              and cab.get('error') == 'session-delivery-index-invalid'
              and cab.get('scope') == 'project' and cab.get('version') == version,
              'unborn-index-publication-ineligible')
    return entry


def _empty_forges(project):
    from .forge_push import FORGES, context as forge_context, remote_git
    from .forge_repository import identity
    from .project_metadata import read_metadata

    metadata = read_metadata(project.root)
    c.require(metadata['state'] == 'ready', 'unborn-index-project-config-invalid')
    values = metadata['values']
    registered = (project.public_metadata or {}).get('values', {})
    forges = {}
    for forge in FORGES:
        prefix = 'REMOTE_' + forge + '_'
        if not any(values.get(prefix + key) for key in ('OWNER', 'REPOSITORY', 'BRANCH', 'NAME')):
            continue
        signature = identity(project, values, forge)
        c.require(signature == identity(project, registered, forge), 'unborn-index-project-config-changed')
        _, owner, branch, url, group, options, env = forge_context(project, forge)
        result = remote_git(project, forge, owner, group, options, env, 'ls-remote', '--refs', url)
        c.require(result.returncode == 0, 'unborn-index-remote-refs-unavailable')
        c.require(not result.stdout, 'unborn-index-unexpected-remote-refs', details={'forge': forge})
        forges[forge] = {'branch': branch, 'identity_sha256': c.digest(signature)}
    return forges


def require_publication_guard(run, index, version):
    receipt = index.origin.get('unborn_recovery')
    if receipt is None:
        return
    c.require(receipt['version'] == version, 'unborn-index-publication-version-divergent')
    options, env = context(run.project)
    _, head = _head(run.project, options, env)
    c.require(head == receipt['head'], 'unborn-index-first-head-divergent')
    c.require(_empty_forges(run.project) == receipt['forges'], 'unborn-index-unexpected-remote-refs')


def reuse_changelog(run, previous, plan):
    from .publication_changelog import validate_index

    receipt = Event.objects.filter(run=run, kind=RECEIPT).order_by('-pk').first()
    if receipt is None or previous.get('attempt') != receipt.data['previous_attempt']:
        return plan
    old = previous.get('changelog', {})
    if (old.get('state') != 'COMPLETED' or old.get('basis') != plan.get('basis')
            or old.get('history_commit') != plan.get('history_commit')):
        return plan
    c.require(validate_index(run, old) == old.get('sha256'), 'changelog-publication-divergent')
    return old


def _index_lineage(run, index):
    if index.initial_run_id == run.pk:
        return None
    initial = index.initial_run
    c.require(initial is not None and initial.state == 'BLOCKED'
              and initial.project_id == run.project_id and initial.change_record_id == run.change_record_id
              and initial.coding_session_id == run.coding_session_id and initial.session_id == run.session_id
              and initial.actor_id == run.actor_id
              and index.change_id == run.change_record_id and index.session_id == run.coding_session_id,
              'unborn-index-lineage-divergent', 409)
    closure = initial.review.get('closure', {})
    c.require(closure.get('branch') == 'BLOQUÉ', 'unborn-index-lineage-unproven', 409)
    closed = Event.objects.filter(run=initial, kind='run-closed', data=closure).first()
    staged = index.effects.filter(run=run, state='COMPLETED', receipt__staged_count__gt=0).order_by('-pk').first()
    c.require(closed is not None and staged is not None, 'unborn-index-lineage-unproven', 409)
    return {'initial_run': initial.run_id, 'closure_event': closed.pk, 'stage_effect': staged.pk,
            'session_id': run.session_id, 'actor_id': run.actor_id}


def _removed_blocker(run, index, path, archive_event, finished, previous, indexed, entry, project, options, env):
    if (archive_event is None or path != archive_event.data['archive'] + '/BLOCKERS.md'
            or path not in finished or finished[path] is not None or previous is not None
            or entry is None or entry[0] != '100644' or indexed not in (None, entry)):
        return None
    initial = index.initial_run
    if initial is None or initial.state != 'BLOCKED':
        return None
    closure = initial.review.get('closure', {})
    blocker = closure.get('blockers', {})
    if closure.get('branch') != 'BLOQUÉ' or blocker.get('path') != archive_event.data['source'] + '/BLOCKERS.md':
        return None
    event = Event.objects.filter(run=initial, kind='run-closed', data=closure).first()
    cleanup = run.configuration.get('stage_protocol', {}).get('active', {}).get('10', {})
    check = cleanup.get('cab', {})
    inventory = check.get('inventory', {})
    entries = inventory.get('entries', [])
    if (event is None or not cleanup.get('validated') or check.get('state') != 'COMPLETED'
            or inventory.get('digest') != c.digest(entries) or {'path': path, 'status': 'AD'} not in entries):
        return None
    blob = _git(project, options, env, 'cat-file', 'blob', entry[1])
    if blob.returncode != 0 or sha256(blob.stdout).hexdigest() != blocker.get('sha256'):
        return None
    return {'closure_event': event.pk, 'archive_event': archive_event.pk, 'cleanup_attempt': cleanup['attempt'],
            'inventory_digest': inventory['digest'], 'sha256': blocker['sha256']}


def _changelog_expiry(run, index, stage, changes):
    from .publication_changelog import PATH, validate_index
    from .stage_reservations import EXPIRED_WRITE, expired_writes, write_snapshot

    changelog = stage.get('changelog', {})
    if changelog.get('state') != 'COMPLETED':
        return None
    expiry = expired_writes(run, stage).get(PATH)
    if expiry is None:
        return None
    change = changes.get(PATH)
    c.require(expiry == write_snapshot(run, index, PATH)
              and (change is None or change['private'] == change['after'])
              and validate_index(run, changelog) == changelog.get('sha256'),
              'unborn-index-changelog-expiry-divergent', 409)
    event = Event.objects.filter(run=run, kind=EXPIRED_WRITE, data__attempt=stage['attempt'],
                                 data__proof=expiry).order_by('-pk').first()
    c.require(event is not None, 'unborn-index-changelog-expiry-divergent', 409)
    return {'event': event.pk, 'reservation': event.data['reservation'], 'before': expiry}


def _qualified_entries(run, index, head, private, shared, project, options, env):
    finished = index.origin.get('finished_writes', {})
    staged = set(index.origin.get('staged_sources', ()))
    moves = index.origin.get('archive_publication_moves', {})
    move_sources = {}
    event = None
    if moves:
        event = Event.objects.filter(run=run, kind='archive-publication-moves-recorded',
                                     data__files=moves).order_by('-pk').first()
        c.require(event is not None, 'unborn-index-archive-proof-required')
        source = event.data['source']
        archive = event.data['archive']
        for destination in moves:
            c.require(destination.startswith(archive + '/'), 'unborn-index-archive-proof-invalid')
            move_sources[f'{source}/{destination[len(archive) + 1:]}'] = destination

    changes = {}
    selected = staged | finished.keys() | moves.keys() | move_sources.keys()
    unexplained = {path for path, entry in private.items() if path not in selected and head.get(path) != entry}
    c.require(not unexplained, 'unborn-index-unqualified-entries', details={'paths': sorted(unexplained)})
    for path in sorted(selected):
        c.require(_visible_entry('M.', path) is not None and not test_file(path),
                  'unborn-index-protected-path')
        local = _written_fingerprint(project, path)
        previous = head.get(path)
        indexed = private.get(path)
        if path in finished:
            c.require(local == finished[path], 'unborn-index-qualified-file-changed', details={'path': path})
        if path in moves:
            c.require(local == moves[path], 'unborn-index-archive-file-changed', details={'path': path})
        if local is None:
            c.require(path in move_sources or (path in finished and finished[path] is None)
                      or (path in staged and indexed is None), 'unborn-index-unverified-removal',
                      details={'path': path})
            candidate = None
        else:
            mode = '100755' if local['mode'] & 0o111 else '100644'
            hashed = _git(project, options, env, 'hash-object', '--no-filters', '--', path)
            oid = hashed.stdout.decode('ascii').strip()
            c.require(hashed.returncode == 0 and OID.fullmatch(oid), 'unborn-index-qualified-file-unavailable')
            candidate = mode, oid
            c.require(candidate in (indexed, previous) or path in finished or path in moves,
                      'unborn-index-qualified-file-changed', details={'path': path})
        residual = None
        if shared.get(path) not in (previous, candidate) and candidate is None:
            residual = _removed_blocker(run, index, path, event, finished, previous, indexed,
                                        shared.get(path), project, options, env)
        c.require(shared.get(path) in (previous, candidate) or residual is not None,
                  'unborn-index-shared-entry-changed', details={'path': path})
        if candidate != previous or residual is not None:
            changes[path] = {'before': previous, 'private': indexed, 'shared': shared.get(path),
                             'after': candidate, 'file': local, 'archive_destination': move_sources.get(path)}
            if residual is not None:
                changes[path]['removed_blocker'] = residual
    return changes


def _snapshot(run, index, version, expected_head):
    from .git_workspaces import KEY as WORKTREE

    c.working(run)
    stage = _stage(run, version)
    lineage = _index_lineage(run, index) if index.initial_run_id is not None else None
    revision = c.revision(run)
    c.require(stage['cab'].get('source_revision') == revision, 'unborn-index-qualified-revision-changed')
    project = run.project
    c.require(index.state == 'OPEN' and not index.base_head and not run.configuration.get(WORKTREE),
              'unborn-index-open-required')
    c.require(not GitDelivery.objects.filter(run=run).exists()
              and not GitDelivery.objects.filter(project=project, state__in=DELIVERY_PROTECTED).exists()
              and not GitSessionEffect.objects.filter(run__project=project, state__in=PROTECTED).exists()
              and not ProjectArtifactBuild.objects.filter(project=project, state__in=DELIVERY_PROTECTED).exists()
              and not ProjectForgeArtifactPublication.objects.filter(project=project, state__in=DELIVERY_PROTECTED).exists()
              and c.no_pending(run), 'unborn-index-effects-protected')
    options, env = context(project)
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    branch, head = _head(project, options, env)
    parents = _git(project, options, env, 'rev-list', '--parents', '-1', head)
    c.require(head == expected_head and parents.returncode == 0 and parents.stdout.strip() == head.encode(),
              'unborn-index-first-head-divergent')
    _reference_hook_safe(project, options, env)
    gitdir = _gitdir(project, options, env)
    path = Path(_index_path(project, index, options, env, existing_only=True))
    keep_ref = 'refs/cab/session-index/' + path.stem
    base_ref = 'refs/cab/session-base/' + path.stem
    c.require(index.index_path == str(path) and index.keep_ref == keep_ref and OID.fullmatch(index.keep_oid),
              'unborn-index-identity-divergent')
    keep = _git(project, options, env, 'rev-parse', '--verify', keep_ref)
    base = _git(project, options, env, 'show-ref', '--verify', '--quiet', base_ref)
    tag = _git(project, options, env, 'show-ref', '--verify', '--quiet', 'refs/tags/' + version)
    c.require(keep.returncode == 0 and keep.stdout.strip() == index.keep_oid.encode()
              and base.returncode == tag.returncode == 1, 'unborn-index-refs-divergent')
    private_digest = _index_digest(path, project.owner_uid)
    shared_digest = _index_digest(gitdir / 'index', project.owner_uid)
    private = _entries(project, options, {**env, 'GIT_INDEX_FILE': str(path)}, 'ls-files', '--stage', '-z', indexed=True)
    retained = _entries(project, options, env, 'ls-tree', '-rz', index.keep_oid)
    c.require(private == retained, 'unborn-index-keep-divergent')
    first = _entries(project, options, env, 'ls-tree', '-rz', head)
    shared = _entries(project, options, env, 'ls-files', '--stage', '-z', indexed=True)
    changes = _qualified_entries(run, index, first, private, shared, project, options, env)
    expiry = _changelog_expiry(run, index, stage, changes)
    c.require(not GitFileReservation.objects.filter(project=project, active=True, path__in=changes)
              .exclude(git_index=index).exists(), 'unborn-index-foreign-reservation')
    forges = _empty_forges(project)
    c.require(_head(project, options, env) == (branch, head)
              and _index_digest(path, project.owner_uid) == private_digest
              and _index_digest(gitdir / 'index', project.owner_uid) == shared_digest,
              'unborn-index-snapshot-changed')
    return {'index_id': index.pk, 'head': head, 'branch': branch, 'version': version,
            'attempt': stage['attempt'], 'publication': stage['cab']['reference'],
            'keep_ref': keep_ref, 'keep_oid': index.keep_oid, 'base_ref': base_ref,
            'private_sha256': private_digest, 'shared_sha256': shared_digest,
            'source_revision': revision, 'forges': forges, 'changes': changes,
            'lineage': lineage, 'changelog_expiry': expiry}


@contextmanager
def _lock_file(path):
    with path.open('xb') as lock:
        identity = os.fstat(lock.fileno())
        try:
            yield
        finally:
            current = path.lstat()
            if (identity.st_dev, identity.st_ino) == (current.st_dev, current.st_ino):
                path.unlink()


def _install(run, index, proof, request_id, request_digest):
    project = run.project
    options, env = context(project)
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    path = Path(index.index_path)
    gitdir = _gitdir(project, options, env)
    temporary = Path(_temp_index(str(path.parent), project))
    temporary.unlink()
    candidate = {**env, 'GIT_INDEX_FILE': str(temporary)}
    try:
        c.require(_git(project, options, candidate, 'read-tree', proof['head']).returncode == 0,
                  'unborn-index-candidate-unavailable')
        entries = {}
        for name, change in proof['changes'].items():
            after = change['after']
            if after is not None:
                blob = _git(project, options, env, 'hash-object', '-w', '--no-filters', '--', name)
                c.require(blob.returncode == 0 and blob.stdout.strip() == after[1].encode(),
                          'unborn-index-qualified-file-changed', details={'path': name})
            entries[name] = after
        write_entries(_git, project, options, candidate, entries, len(proof['head']))
        tree = _git(project, options, candidate, 'write-tree')
        tree_oid = tree.stdout.decode('ascii').strip()
        c.require(tree.returncode == 0 and OID.fullmatch(tree_oid), 'unborn-index-candidate-unavailable')

        with _lock_file(gitdir / 'index.lock'), _lock_file(path.with_suffix('.index.lock')):
            with transaction.atomic():
                run = Run.objects.select_for_update().get(pk=run.pk)
                index = GitSessionIndex.objects.select_for_update().get(pk=index.pk)
                c.require(_snapshot(run, index, proof['version'], proof['head']) == proof,
                          'unborn-index-preview-stale')
                operation = GitSessionEffect.objects.create(
                    run=run, git_index=index, request_id=request_id, request_digest=request_digest,
                    state='RUNNING', receipt={'preview_sha256': c.digest(proof)})
                backup = path.with_suffix(f'.unborn-{operation.pk}.index')
                retained_ref = proof['keep_ref'] + '-unborn-' + str(operation.pk)
                operation.receipt.update(backup=backup.name, retained_ref=retained_ref,
                                         previous_keep_oid=proof['keep_oid'], candidate_tree=tree_oid)
                operation.save(update_fields=['receipt', 'updated'])
            with path.open('rb') as original:
                descriptor = os.open(backup, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                with os.fdopen(descriptor, 'wb') as copy:
                    shutil.copyfileobj(original, copy)
                    original_stat = os.fstat(original.fileno())
                    os.fchmod(copy.fileno(), stat.S_IMODE(original_stat.st_mode))
                    if os.geteuid() == 0:
                        os.fchown(copy.fileno(), original_stat.st_uid, original_stat.st_gid)
                    copy.flush()
                    os.fsync(copy.fileno())
            c.require(_index_digest(backup, project.owner_uid) == proof['private_sha256'],
                      'unborn-index-backup-invalid')
            old = proof['keep_oid']
            refs = ['start', f'verify {proof["branch"]} {proof["head"]}',
                    f'create {retained_ref} {old}', f'update {proof["keep_ref"]} {tree_oid} {old}',
                    f'create {proof["base_ref"]} {proof["head"]}', 'prepare', 'commit']
            result = _git(project, options, env, 'update-ref', '--stdin',
                          data=('\n'.join(refs) + '\n').encode())
            c.require(result.returncode == 0, 'unborn-index-ref-update-unconfirmed')
            os.replace(temporary, path)
            with transaction.atomic():
                receipt = {**operation.receipt, 'state': 'COMPLETED', 'request_id': request_id,
                           'index_id': index.pk, 'head': proof['head'], 'version': proof['version'],
                           'previous_attempt': proof['attempt'], 'publication': proof['publication'],
                           'source_revision': proof['source_revision'], 'forges': proof['forges'],
                           'original_index_sha256': proof['private_sha256'],
                           'index_sha256': _index_digest(path, project.owner_uid),
                           'paths': sorted(proof['changes'])}
                index.base_head = proof['head']
                index.keep_oid = tree_oid
                transfers = set(proof['changes'])
                index.origin = {**index.origin, 'unborn_recovery': receipt,
                                'staged_sources': sorted(set(index.origin.get('staged_sources', ())) | transfers),
                                'finished_writes': {name: evidence for name, evidence in
                                                    index.origin.get('finished_writes', {}).items()
                                                    if name not in transfers}}
                index.save(update_fields=['base_head', 'keep_oid', 'origin', 'updated'])
                expiry = proof.get('changelog_expiry')
                if expiry:
                    from .stage_reservations import EXPIRED_WRITE

                    c.event(run, EXPIRED_WRITE, {
                        'attempt': proof['attempt'], 'reservation': expiry['reservation'],
                        'origin': 'unborn-index-rebased', 'previous_event': expiry['event'],
                        'repair_request_id': request_id,
                        'proof': {**expiry['before'], 'base_head': index.base_head,
                                  'index_sha256': receipt['index_sha256']}})
                receipt['lineage'] = proof.get('lineage')
                receipt['removed_blockers'] = {name: change['removed_blocker'] for name, change in
                                               proof['changes'].items() if 'removed_blocker' in change}
                operation.state = 'COMPLETED'
                operation.receipt = receipt
                operation.save(update_fields=['state', 'receipt', 'updated'])
                c.event(run, RECEIPT, receipt)
                return receipt
    finally:
        temporary.unlink(missing_ok=True)


def dispatch(actor, data, *, apply=False):
    from .session_delivery import version_tuple

    c.require(actor.active and actor.pk == 'system-admin' and actor.uid == 0 and actor.role == 'admin',
              'unborn-index-administrator-required', 403)
    fields = {'project_id', 'run_id', 'version', 'expected_head'}
    c.require(set(data) == fields | ({'request_id', 'preview_sha256'} if apply else set()),
              'unborn-index-fields-invalid', 400)
    c.require(isinstance(data['expected_head'], str) and OID.fullmatch(data['expected_head']),
              'unborn-index-head-invalid', 400)
    version_tuple(data['version'])
    with git_guard():
        with transaction.atomic():
            run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False, lock=True)
            index = GitSessionIndex.objects.select_for_update().filter(
                change__project_id=run.project_id, change_id=run.change_record_id,
                session_id=run.coding_session_id).first()
            c.require(index is not None and index.initial_run_id is not None, 'unborn-index-open-required')
            _index_lineage(run, index)
            if apply:
                request_id = c.identifier(data['request_id'])
                request_digest = c.digest(data)
                prior = index.effects.filter(run=run, request_id=request_id).first()
                if prior:
                    c.require(prior.request_digest == request_digest, 'unborn-index-request-conflict')
                    c.require(prior.state == 'COMPLETED', 'unborn-index-effect-unresolved')
                    return prior.receipt
            proof = _snapshot(run, index, data['version'], data['expected_head'])
            preview_sha256 = c.digest(proof)
            if not apply:
                return {'state': 'PREVIEW', 'preview_sha256': preview_sha256, 'proof': proof}
            c.require(data['preview_sha256'] == preview_sha256, 'unborn-index-preview-stale')
        try:
            return _install(run, index, proof, request_id, request_digest)
        except Exception as error:
            changed = index.effects.filter(run=run, request_id=request_id, state='RUNNING').update(state='UNKNOWN')
            if changed:
                raise c.Refused('unborn-index-effect-unresolved', 409) from error
            if isinstance(error, FileExistsError):
                raise c.Refused('unborn-index-git-lock-busy', 409) from error
            raise
