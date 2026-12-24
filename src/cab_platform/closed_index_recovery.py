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


def published_write(run, head, name, expected, executable, options, env):
    """Retrouve les octets livrés et refuse une dérive locale non publiée."""
    from .session_delivery import _git

    local, mode = local_file(Path(run.project.root), name)
    head_blob = git_blob(_git, run.project, options, env, head + ':' + name)
    current = None if head_blob is None else fingerprint_bytes(head_blob)
    c.require(local == current, 'closed-index-local-divergence', details={'path': name})
    if local is not None:
        latest = _git(run.project, options, env, 'ls-tree', '-z', head, '--', name)
        expected_mode = b'100755' if mode & 0o111 else b'100644'
        c.require(latest.returncode == 0 and latest.stdout.startswith(expected_mode + b' '),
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
            expected_mode = b'100755' if executable else b'100644'
            if entry.returncode != 0 or not entry.stdout.startswith(expected_mode + b' '):
                continue
        if _git(run.project, options, env, 'merge-base', '--is-ancestor', commit, head).returncode != 0:
            continue
        receipt = terminal_proof(delivery.run)['receipt']
        if (receipt.get('delivered') is True
                and receipt.get('source_revision') == delivery.plan.get('source_revision')):
            return {'disposition': 'published', 'delivery_id': delivery.pk, 'commit': commit,
                    'sha256': expected}
    raise c.Refused('closed-index-write-unproven', details={'path': name})


def pending_write(run, root, head, name, observed, options, env):
    destination = mapped_path(run, root, name) if observed is not None else name
    expected = observed['sha256'] if observed is not None else None
    local, mode = local_file(root, destination)
    if local == expected and (observed is None or observed['mode'] == mode):
        status = {'disposition': 'preserved-local', 'sha256': local}
    else:
        executable = bool(observed and observed['mode'] & 0o111)
        status = published_write(run, head, destination, expected, executable, options, env)
    return {'path': name, 'destination': destination, **status}


def tree_entry(git, project, options, env, commit, name):
    from .git_commit_remove import OID

    result = git(project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                 'ls-tree', '-z', commit, '--', name)
    metadata, separator, path = result.stdout.partition(b'\t')
    parts = metadata.decode('ascii', 'replace').split()
    if (result.returncode or not separator or path != name.encode() + b'\0'
            or len(parts) != 3):
        return None
    mode, kind, oid = parts
    if mode in ('100644', '100755') and kind == 'blob' and OID.fullmatch(oid):
        return mode, oid
    return None


def retimed_journal_entry(indexed, baseline, published, change):
    """Retrouve la seule entrée issue du brouillon, en comparant toutes ses puces."""
    from .publication_changelog import parse
    from .publication_history import _journal_contains

    try:
        draft_history, base_history, published_history = map(parse, (indexed, baseline, published))
        older = [entry for _, entries in base_history for entry in entries if entry[1] == change]
        pending = draft_history[0][1]
        drafted = [entry for entry in pending if entry[1] == change and entry not in older]
        released = [entry for _, entries in published_history for entry in entries
                    if entry[1] == change and entry not in older]
        if len(drafted) != 1 or len(released) != 1:
            return None
        pending.remove(drafted[0])
        if (draft_history == base_history and drafted[0][2] == released[0][2]
                and drafted[0][0] != released[0][0] and _journal_contains(baseline, published)):
            return released[0]
    except (ValueError, UnicodeError):
        return None
    return None


def verified_retimed_journal(run, head, entry, options, env):
    """Lie l’horodatage publié au journal vérifié d’une livraison du même change."""
    from .session_delivery import _git

    deliveries = GitDelivery.objects.filter(
        project=run.project, run__change_record_id=run.change_record_id,
        run__state='CLOSED', state='COMPLETED', plan__scope='change',
    ).exclude(run=run).exclude(commit_oid='').select_related('run').order_by('-pk')[:64]
    for delivery in deliveries:
        publication = delivery.run.configuration.get('stage_protocol', {}).get('active', {}).get('11', {})
        journal = publication.get('changelog', {})
        if not (publication.get('validated') and journal.get('state') == 'COMPLETED'
                and journal.get('change') == entry[:2]
                and publication.get('cab', {}).get('reference') == delivery.plan.get('publication_ref')):
            continue
        if _git(run.project, options, env, 'merge-base', '--is-ancestor',
                delivery.commit_oid, head).returncode != 0:
            continue
        blob = git_blob(_git, run.project, options, env, delivery.commit_oid + ':' + PATH)
        if blob is None or fingerprint_bytes(blob) != journal.get('sha256'):
            continue
        receipt = terminal_proof(delivery.run)['receipt']
        if (receipt.get('delivered') is not True
                or receipt.get('source_revision') != delivery.plan.get('source_revision')):
            continue
        steps = {step.key: step.receipt for step in delivery.steps.filter(state='COMPLETED')}
        forges = delivery.plan.get('forges', ())
        if forges and all(
            (step := steps.get('verify:' + forge['name'], {})).get('verified') is True
            and step.get('commit') == delivery.commit_oid and step.get('branch') == forge['branch']
            and step.get('tag') == (delivery.version if delivery.tag_oid else None)
            for forge in forges
        ):
            return {'delivery_id': delivery.pk, 'head': head, 'commit': delivery.commit_oid,
                    'version': delivery.version, 'closure_receipt': receipt['receipt_id'],
                    'published_stamp': entry[0]}
    raise c.Refused('closed-index-journal-publication-unverified', details={'path': PATH})


def cumulative_publication(run, head, name, indexed, entry, base_head, options, env, local, mode):
    from .core.session_refresh import changelog_matches
    from .delivery_scope import MERGE_LIMIT
    from .publication_history import _journal_contains
    from .session_delivery import _git
    from .shared_delivery_recovery import verified_delivery

    details = {'path': name}
    project = run.project
    c.require(_git(project, options, env, 'merge-base', '--is-ancestor', base_head, head).returncode == 0,
              'closed-index-publication-base-divergent', details=details)
    baseline = tree_entry(_git, project, options, env, base_head, name)
    published = tree_entry(_git, project, options, env, head, name)
    c.require(baseline and published and baseline[0] == entry[0] == published[0],
              'closed-index-publication-mode-divergent', details=details)
    for _, oid in (baseline, entry, published):
        size = _git(project, options, env, 'cat-file', '-s', oid)
        c.require(size.returncode == 0 and size.stdout.strip().isdigit()
                  and int(size.stdout) <= MERGE_LIMIT,
                  'closed-index-publication-blob-unavailable', details=details)
    candidate = git_blob(_git, project, options, env, published[1], required=True)
    c.require(fingerprint_bytes(candidate) == local,
              'closed-index-local-divergence', details=details)
    if name == PATH:
        before = git_blob(_git, project, options, env, baseline[1], required=True)
        if changelog_matches(indexed, candidate, run.change, base=before) and _journal_contains(before, candidate):
            receipt = verified_delivery(run, head)
            method = 'journal-change'
        else:
            retimed = retimed_journal_entry(indexed, before, candidate, run.change)
            c.require(retimed is not None, 'closed-index-journal-divergent', details=details)
            receipt = verified_retimed_journal(run, head, retimed, options, env)
            method = 'journal-retimed'
    else:
        merged = _git(project, options, env, 'merge-file', '-p', '--object-id',
                      entry[1], baseline[1], published[1])
        c.require(merged.returncode == 0 and merged.stdout == candidate,
                  'closed-index-publication-content-divergent', details=details)
        method = 'three-way-merge'
        receipt = verified_delivery(run, head)
    return {**receipt, 'disposition': 'published-preserved', 'method': method,
            'base_commit': base_head, 'base_oid': baseline[1], 'index_oid': entry[1],
            'published_oid': published[1], 'sha256': local, 'local_mode': mode}


def local_journal_action(run, raw):
    from .core.models import Event, FinalizationPlan
    from .publication_changelog import parse

    stage = run.configuration.get('stage_protocol', {}).get('active', {}).get('11', {})
    action = stage.get('changelog', {})
    policy = FinalizationPlan.objects.filter(run=run, phase='CLOSED').first()
    c.require(stage.get('validated') and action.get('state') == 'COMPLETED'
              and action.get('sha256') == fingerprint_bytes(raw)
              and action.get('heading') is None and not action.get('artifact_publication')
              and policy and policy.policy.get('nature') == 'development'
              and not any(item['kind'] == 'publication' for item in policy.policy.get('requirements', ()))
              and not GitDelivery.objects.filter(run=run).exists(), 'closed-index-local-journal-unproven')
    receipt = terminal_proof(run)['receipt']
    c.require(receipt.get('branch') == 'TERMINÉ' and receipt.get('delivered') is False
              and policy.receipt == receipt, 'closed-index-local-journal-unproven')
    evidence = Event.objects.filter(
        run=run, kind='stage-action-declared', data__result__action='changelog',
        data__result__attempt=stage.get('attempt'), data__result__state='COMPLETED',
        data__result__sha256=action['sha256'],
    )
    c.require(evidence.count() == 1, 'closed-index-local-journal-unproven')
    try:
        # The local action prepends one pending entry. Preserve every byte of the remaining journal.
        header, body = raw.split(b'\n\n', 1)
        _, remainder = body.split(b'\n\n', 1)
        previous = header + b'\n\n' + remainder
        history = parse(raw)
        entry = history[0][1].pop(0)
        c.require(entry[:2] == action.get('change') and entry[1] == run.change
                  and history == parse(previous) and c.digest(history) == action.get('history'),
                  'closed-index-local-journal-unproven')
    except (ValueError, IndexError) as error:
        raise c.Refused('closed-index-local-journal-unproven') from error
    return previous, {'run_id': run.run_id, 'receipt_id': receipt['receipt_id'],
                      'action_id': evidence.get().pk, 'sha256': action['sha256']}


def local_journal_extension(run, root, indexed, local):
    from .core.models import Run

    current = read_journal(root)
    c.require(fingerprint_bytes(current) == local, 'closed-index-local-journal-unproven')
    _, original = local_journal_action(run, indexed)
    proofs = []
    for _ in range(MAX_FILES):
        if current == indexed:
            return {'disposition': 'locally-extended', 'sha256': fingerprint_bytes(indexed),
                    'local_sha256': local, 'original_action': original, 'local_actions': list(reversed(proofs))}
        candidates = Run.objects.filter(
            project_id=run.project_id, state='CLOSED',
            configuration__stage_protocol__active__11__changelog__sha256=fingerprint_bytes(current),
        ).exclude(pk=run.pk)
        c.require(candidates.count() == 1, 'closed-index-local-journal-unproven')
        current, proof = local_journal_action(candidates.get(), current)
        c.require(proof['action_id'] > original['action_id']
                  and (not proofs or proof['action_id'] < proofs[-1]['action_id']),
                  'closed-index-local-journal-unproven')
        proofs.append(proof)
    raise c.Refused('closed-index-local-journal-unproven')


def staged_write(run, source, root, head, name, mode_oid, options, env, private, *,
                 filemode=True, base_head=None):
    from .session_delivery import _git

    local, mode = local_file(root, name)
    indexed = git_blob(_git, source, options, private, ':' + name,
                       required=mode_oid is not None) if mode_oid else None
    digest = None if indexed is None else fingerprint_bytes(indexed)
    same_mode = mode_oid is None or (mode is not None and
        (not filemode or mode_oid[0] == ('100755' if mode & 0o111 else '100644')))
    if local == digest and same_mode:
        return {'path': name, 'disposition': 'preserved-local', 'sha256': digest,
                'local_mode': mode}
    from .shared_delivery_recovery import KEY

    if name == PATH and indexed is not None and run.configuration.get(KEY):
        c.require(local is not None and same_mode,
                  'closed-index-journal-divergent', details={'path': name})
        return {'path': name, 'sha256': digest, **journal_proof(run, head, indexed, options, env)}
    try:
        return {'path': name, **published_write(
            run, head, name, digest, bool(mode_oid and mode_oid[0] == '100755'), options, env)}
    except c.Refused:
        if not (indexed is not None and local is not None and same_mode and base_head):
            raise
    try:
        return {'path': name, **cumulative_publication(
            run, head, name, indexed, mode_oid, base_head, options, env, local, mode)}
    except c.Refused as publication_error:
        if name != PATH:
            raise
        try:
            proof = local_journal_extension(run, root, indexed, local)
        except c.Refused:
            raise publication_error from None
        return {'path': name, 'local_mode': mode, **proof}


def git_uses_filemode(git, project, options, env):
    value = git(project, options, env, 'config', '--type=bool', '--get', 'core.filemode')
    setting = value.stdout.strip()
    c.require((value.returncode == 1 and not setting) or
              (value.returncode == 0 and setting in (b'true', b'false')),
              'closed-index-filemode-unavailable')
    return setting != b'false'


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
    filemode = git_uses_filemode(_git, run.project, options, env)
    files = [staged_write(run, source_project(run), root, head, path, entries.get(path),
                          options, env, private, filemode=filemode, base_head=index.base_head) for path in paths]
    files.extend(pending_write(run, root, head, path, observed, options, env)
                 for path, observed in sorted(pending.items()))
    c.require(_index_digest(Path(index.index_path), run.project.owner_uid) == before
              and _head(run.project, options, env) == (branch, head),
              'closed-index-snapshot-changed')
    return {'index_id': index.pk, 'index_sha256': before, 'keep_oid': index.keep_oid,
            'head': head, 'core_filemode': filemode, 'files': files, 'closure_receipt': proof['receipt']['receipt_id'],
            'source_revision': proof['receipt'].get('source_revision')}


def release(run, proof, request_id):
    """L'appelant détient les verrous et a relu l'aperçu complet."""
    index = GitSessionIndex.objects.select_for_update().get(pk=proof['index_id'], initial_run=run)
    c.require(index.state == 'OPEN', 'closed-index-open-required')
    receipt = {'state': 'RELEASED', 'request_id': request_id, 'index_id': index.pk,
               'index_sha256': proof['index_sha256'], 'source_revision': proof['source_revision'],
               'closure_receipt': proof['closure_receipt'], 'index_preserved': True,
               'effects_issued': False}
    journal = next((item for item in proof.get('files', ()) if item['disposition'] == 'locally-extended'), None)
    if journal:
        receipt['local_journal_proof'] = journal
    index.state = 'RELEASED'
    index.origin = {**index.origin, 'release': receipt}
    index.save(update_fields=['state','origin','updated'])
    c.event(run, 'closed-session-index-released', receipt)
    return receipt
