"""Restitution d'un index privé après clôture vérifiée de son RUN."""

from hashlib import sha256
from pathlib import Path

from .core import commands as c
from .core.models import GitDelivery, GitFileReservation, GitSessionIndex, SessionArchive
from .core.run_lifecycle import archive_state, terminal_proof
from .publication_changelog import MAX_BYTES, PATH, git_blob

MAX_FILES = 256


def mapped_path(run, root, name):
    origin = f'openspec/changes/{run.change}/'
    candidate = c.safe_path(root, name, exists=False)
    if name.startswith(origin) and not candidate.exists():
        archive, _ = archive_state(run)
        return archive + '/' + name[len(origin):]
    return name


def fingerprint_bytes(content):
    return sha256(content).hexdigest()


def local_file(root, name):
    from .preexisting_git import fingerprint

    path = c.safe_path(root, name, exists=False)
    if not path.exists():
        return None, None
    observed = fingerprint(root, name)
    return observed['sha256'], observed['mode']


def tracks_filemode(project, options, env):
    from .session_delivery import _git

    result = _git(project, options, env, 'config', '--type=bool', '--get', 'core.filemode')
    value = result.stdout.strip()
    if result.returncode == 1 and not value:
        return True
    c.require(result.returncode == 0 and value in (b'true', b'false'),
              'closed-index-filemode-unavailable')
    return value == b'true'


def git_mode(mode):
    # Git normalise le bit d’exécution du propriétaire.
    return '100755' if mode & 0o100 else '100644'


def read_journal(root):
    from .statistics_documents import read_source

    try:
        raw, _ = read_source(root, c.safe_path(root, PATH), limit=MAX_BYTES)
    except (OSError, ValueError) as error:
        raise c.Refused('closed-index-journal-divergent') from error
    return raw


def journal_proof(run, head, staged, options, env):
    from .session_delivery import _git
    from .shared_delivery_recovery import KEY, reconcile_journal, verified_delivery

    shared = run.configuration.get(KEY)
    c.require(shared and fingerprint_bytes(staged) == shared['reconciled_journal_sha256'],
              'closed-index-journal-divergent')
    c.require(_git(run.project, options, env, 'merge-base', '--is-ancestor',
                   shared['head'], head).returncode == 0, 'closed-index-journal-divergent')
    old = git_blob(_git, run.project, options, env, shared['head'] + ':' + PATH, required=True)
    published = git_blob(_git, run.project, options, env, head + ':' + PATH, required=True)
    c.require(fingerprint_bytes(old) == shared['published_journal_sha256'],
              'closed-index-journal-divergent')
    proof = reconcile_journal(old, published, read_journal(Path(run.project.root)),
                              shared['draft_change'], fingerprint_bytes(staged))
    return {**proof, **verified_delivery(run, head), 'disposition': 'reconciled-local'}


def published_write(run, head, name, expected, expected_mode, options, env, tracks_mode):
    """Retrouve les octets livrés et refuse une dérive locale non publiée."""
    from .session_delivery import _git

    local, mode = local_file(Path(run.project.root), name)
    head_blob = git_blob(_git, run.project, options, env, head + ':' + name)
    current = None if head_blob is None else fingerprint_bytes(head_blob)
    c.require(local == current, 'closed-index-local-divergence', details={'path': name})
    if local is not None:
        latest = _git(run.project, options, env, 'ls-tree', '-z', head, '--', name)
        head_mode = latest.stdout.partition(b' ')[0]
        c.require(latest.returncode == 0 and head_mode in (b'100644', b'100755')
                  and (not tracks_mode or head_mode == git_mode(mode).encode()),
                  'closed-index-local-divergence', details={'path': name})
    digests = {head: current}
    deliveries = GitDelivery.objects.filter(
        project=run.project, state='COMPLETED', run__state='CLOSED',
    ).exclude(commit_oid='').select_related('run').order_by('-pk')[:64]
    for delivery in deliveries:
        commit = delivery.commit_oid
        if commit not in digests:
            blob = git_blob(_git, run.project, options, env, commit + ':' + name)
            digests[commit] = None if blob is None else fingerprint_bytes(blob)
        if digests[commit] != expected:
            continue
        if expected is not None:
            entry = _git(run.project, options, env, 'ls-tree', '-z', commit, '--', name)
            recorded_mode = entry.stdout.partition(b' ')[0]
            if (entry.returncode != 0 or recorded_mode not in (b'100644', b'100755')
                    or expected_mode is not None and recorded_mode != expected_mode.encode()):
                continue
        if _git(run.project, options, env, 'merge-base', '--is-ancestor', commit, head).returncode != 0:
            continue
        receipt = terminal_proof(delivery.run)['receipt']
        if (receipt.get('delivered') is True
                and receipt.get('source_revision') == delivery.plan.get('source_revision')):
            return {'disposition': 'published', 'delivery_id': delivery.pk, 'commit': commit,
                    'sha256': expected}
    raise c.Refused('closed-index-write-unproven', details={'path': name})


def pending_write(run, root, head, name, observed, options, env, tracks_mode):
    destination = mapped_path(run, root, name) if observed is not None else name
    expected = observed['sha256'] if observed is not None else None
    local, mode = local_file(root, destination)
    mask = 0o7777 if tracks_mode else 0o7666
    if local == expected and (observed is None or observed['mode'] & mask == mode & mask):
        status = {'disposition': 'preserved-local', 'sha256': local}
    else:
        expected_mode = git_mode(observed['mode']) if observed is not None and tracks_mode else None
        status = published_write(run, head, destination, expected, expected_mode, options, env, tracks_mode)
    return {'path': name, 'destination': destination, **status}


def staged_write(run, source, root, head, name, mode_oid, options, env, private, tracks_mode):
    from .session_delivery import _git

    local, mode = local_file(root, name)
    indexed = git_blob(_git, source, options, private, ':' + name,
                       required=mode_oid is not None) if mode_oid else None
    digest = None if indexed is None else fingerprint_bytes(indexed)
    same_mode = not tracks_mode or mode_oid is None or (mode is not None and mode_oid[0] == git_mode(mode))
    if local == digest and same_mode:
        return {'path': name, 'disposition': 'preserved-local', 'sha256': digest}
    if name == PATH and indexed is not None:
        c.require(local is not None and same_mode, 'closed-index-journal-divergent')
        return {'path': name, 'sha256': digest, **journal_proof(run, head, indexed, options, env)}
    expected_mode = mode_oid[0] if mode_oid else None
    status = published_write(run, head, name, digest, expected_mode, options, env, tracks_mode)
    return {'path': name, **status}


def checked_snapshot(run):
    from .delivery_scope import index_entries
    from .git_commit_remove import context
    from .git_workspaces import source_project
    from .session_delivery import _changed_paths, _git, _head, _index_digest
    from .session_git import _index_path

    c.require(run.state == 'CLOSED' and run.change_record_id and run.coding_session_id
              and not SessionArchive.objects.filter(run=run).exists(), 'closed-index-run-required')
    proof = terminal_proof(run)
    c.require(proof['kind'] == 'normal' and proof['receipt'].get('branch') == 'TERMINÉ',
              'closed-index-closure-unverified')
    index = GitSessionIndex.objects.filter(
        change_id=run.change_record_id, session_id=run.coding_session_id, initial_run=run,
        state='OPEN',
    ).first()
    c.require(index is not None and index.keep_ref and index.keep_oid and index.base_head,
              'closed-index-open-required')
    c.require(not GitFileReservation.objects.filter(git_index=index, active=True).exists()
              and not index.effects.filter(state__in=('INTENT','RUNNING','UNKNOWN')).exists()
              and not GitDelivery.objects.filter(project=run.project, state__in=(
                    'PENDING','RUNNING','PARTIAL','UNKNOWN')).exists(), 'closed-index-effects-protected')
    options, env = context(run.project)
    tracks_mode = tracks_filemode(run.project, options, env)
    branch, head = _head(run.project, options, env)
    c.require(head and index.index_path == _index_path(run.project, index, options, env, existing_only=True),
              'closed-index-identity-divergent')
    ref = _git(run.project, options, env, 'rev-parse', '--verify', index.keep_ref)
    c.require(ref.returncode == 0 and ref.stdout.decode('ascii').strip() == index.keep_oid,
              'closed-index-keep-divergent')
    before = _index_digest(Path(index.index_path), run.project.owner_uid)
    private = {**env, 'GIT_INDEX_FILE': index.index_path, 'GIT_LITERAL_PATHSPECS': '1'}
    paths = sorted(_changed_paths(run.project, options, private, index.base_head))
    staged = set(index.origin.get('staged_sources', []))
    pending = index.origin.get('finished_writes', {})
    c.require(set(paths) == staged and len(staged | set(pending)) <= MAX_FILES,
              'closed-index-paths-divergent')
    tree = _git(run.project, options, private, 'ls-tree', '-rz', index.keep_oid, '--', *paths) if paths else None
    c.require(tree is None or tree.returncode == 0, 'closed-index-keep-divergent')
    values = {}
    for entry in tree.stdout.split(b'\0') if tree else ():
        if not entry:
            continue
        metadata, raw_path = entry.split(b'\t', 1)
        mode, kind, oid = metadata.decode('ascii').split()
        if raw_path.decode() in staged:
            c.require(kind == 'blob' and mode in ('100644','100755'), 'closed-index-paths-divergent')
            values[raw_path.decode()] = (mode, oid)
    entries = index_entries(_git, run.project, options, private, staged)
    c.require(entries == values, 'closed-index-keep-divergent')
    root = Path(run.project.root)
    destination = {mapped_path(run, root, path) for path in pending}
    c.require(not GitFileReservation.objects.filter(
        project=run.project,path__in=staged | destination,active=True).exists(),
        'closed-index-effects-protected')
    source = source_project(run)
    files = [staged_write(run, source, root, head, path, entries.get(path),
                          options, env, private, tracks_mode) for path in paths]
    files.extend(pending_write(run, root, head, path, observed, options, env, tracks_mode)
                 for path, observed in sorted(pending.items()))
    c.require(_index_digest(Path(index.index_path), run.project.owner_uid) == before
              and _head(run.project, options, env) == (branch, head)
              and tracks_filemode(run.project, options, env) == tracks_mode,
              'closed-index-snapshot-changed')
    return {'index_id': index.pk, 'index_sha256': before, 'keep_oid': index.keep_oid,
            'head': head, 'git_tracks_filemode': tracks_mode, 'files': files,
            'closure_receipt': proof['receipt']['receipt_id'],
            'source_revision': proof['receipt'].get('source_revision')}


def release(run, proof, request_id):
    """L'appelant détient les verrous et a relu l'aperçu complet."""
    index = GitSessionIndex.objects.select_for_update().get(pk=proof['index_id'], initial_run=run)
    c.require(index.state == 'OPEN', 'closed-index-open-required')
    receipt = {'state': 'RELEASED', 'request_id': request_id, 'index_id': index.pk,
               'index_sha256': proof['index_sha256'], 'source_revision': proof['source_revision'],
               'closure_receipt': proof['closure_receipt'], 'index_preserved': True,
               'effects_issued': False}
    index.state = 'RELEASED'
    index.origin = {**index.origin, 'release': receipt}
    index.save(update_fields=['state','origin','updated'])
    c.event(run, 'closed-session-index-released', receipt)
    return receipt
