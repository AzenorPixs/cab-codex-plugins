"""Réservations exclusives liées à une tentative du cycle de codage."""
import os

from django.db import connection, transaction
from django.db.models import Q
from django.utils import timezone
from .git_workspaces import source_project

from .core import commands as c
from .core.models import Event, GitFileReservation, GitSessionIndex, Lease, Resource, ResourceReservation
from .resource_reservations import overlaps, resource_guard, return_unused_banks


PROFILE = 'stage_reservations'
CONTENTION = {'bank-held', 'session-git-reserved', 'session-git-resource-protected',
              'stage-resource-held', 'stage-ted-activation-queued'}
EXPIRED_WRITE = 'stage-write-lease-expired'


def enabled(run):
    return run.configuration.get(PROFILE) is True


def current(run):
    return run.configuration.get('stage_protocol', {}).get('current') or {}


@transaction.atomic
def amend_browser_resources(actor, data):
    from .core.run_lifecycle import guard
    from .local_browser_recovery import BROWSERS
    from .publication_boundary import frozen
    from .stage_protocol import authority
    from .ted_host import state as ted_state

    required = {'project_id', 'run_id', 'session_id', 'generation', 'request_id',
                'expected_framing_digest', 'resources', 'authorization'}
    c.require(set(data) == required, 'browser-resource-amend-fields-invalid', 400)
    resources = data['resources']
    authorization = data['authorization']
    c.require(isinstance(resources, list) and 1 <= len(resources) <= len(BROWSERS)
              and all(isinstance(key, str) and key in BROWSERS for key in resources)
              and len(set(resources)) == len(resources), 'browser-resource-amend-invalid', 400)
    c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
              'browser-resource-amend-developer-authorization-required', 400)
    request_id = c.identifier(data['request_id'])
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    c.require(authority(actor, run), 'browser-resource-amend-authority-required', 403)
    c.require(data['session_id'] == run.session_id and type(data['generation']) is int
              and data['generation'] == run.generation, 'browser-resource-amend-run-divergent', 409)
    resources = sorted(resources)
    fingerprint = c.digest({**data, 'resources': resources, 'authorization': authorization.strip()})
    prior = Event.objects.filter(run=run, kind='browser-resources-amended',
                                 data__request_id=request_id).first()
    if prior:
        c.require(prior.data['fingerprint'] == fingerprint, 'browser-resource-amend-request-conflict')
        return prior.data['receipt']

    c.working(run)
    c.require(enabled(run) and run.stage in (6, 7) and current(run).get('stage') == run.stage
              and not run.review and not run.mandate.get('native_frozen_at')
              and not run.mandate.get('legacy_snapshot_id') and not frozen(run),
              'browser-resource-amend-protected', 409)
    before = run.mandate.get('framing_digest')
    c.require(isinstance(before, str) and data['expected_framing_digest'] == before,
              'browser-resource-amend-stale', 409)
    resource_guard()
    guard(run, allow_measurement=True)
    c.require(ted_state(run).get('state') in (None, 'REFUSED', 'FALLBACK', 'RESTORED', 'REPORTED'),
              'browser-resource-amend-ted-protected', 409)

    existing = run.mandate.get('resources', [])
    added = [resource for resource in resources if resource not in existing]
    if added:
        run.mandate = {**run.mandate, 'resources': [*existing, *added],
                       'framing_digest': c.digest({'previous': before, 'intent': fingerprint})}
        run.save(update_fields=['mandate', 'updated'])
    receipt = {'state': 'AMENDED' if added else 'UNCHANGED', 'run_id': run.run_id,
               'request_id': request_id, 'resources_added': added, 'previous_framing_digest': before,
               'framing_digest': run.mandate['framing_digest'], 'new_attempt_required': True}
    c.event(run, 'browser-resources-amended', {
        'request_id': request_id, 'fingerprint': fingerprint, 'authority': actor.pk,
        'authorization': authorization.strip(), 'receipt': receipt,
    })
    return receipt


def deployment_key(record):
    return 'deployment:' + record['root']


def deployment_keys(record):
    keys = [deployment_key(record)]
    controller = record.get('web_adapter', {}).get('stateful')
    if controller and ('stateful_baseline' in record or record.get('concurrent_stateful')):
        keys.append('deployment:' + controller['socket'] + '/' + controller['target'])
    return keys


def project_version_resource(run):
    return 'project-version:' + str(run.project_id)


@transaction.atomic
def release_project_version(run):
    entry = current(run)
    c.require(entry.get('stage') == 11, 'project-version-publication-stage-required', 409)
    resource_guard()
    with connection.cursor() as cursor:
        cursor.execute("SELECT set_config('cab.stage_release', 'on', true)")
    Lease.objects.filter(run=run, resource_id=project_version_resource(run),
                         stage_attempt=entry['attempt'], state='HELD',
                         operation__isnull=True).update(state='RELEASED')


def manifest(run, data):
    from .ted_host import OPEN, state

    value = data.get('reservations')
    if not enabled(run):
        c.require(value is None, 'stage-reservations-profile-required', 400)
        return None
    c.require(isinstance(value, dict) and set(value) == {'write_paths', 'resources'},
              'stage-reservations-required', 400)
    for items in value.values():
        c.require(isinstance(items, list) and len(items) <= 128 and
                  all(isinstance(item, str) and 0 < len(item) <= 1500 for item in items)
                  and len(items) == len(set(items)), 'stage-reservations-invalid', 400)
    allowed = set(run.mandate.get('resources', []))
    record = state(run)
    if record.get('state') in OPEN or (record.get('state') == 'RESTORED' and record.get('profile') == 'active-web'
                                     and data['stage'] == 6):
        allowed.update(deployment_keys(record))
    c.require(all(key in allowed and not key.startswith('file:') for key in value['resources']),
              'resource-outside-mandate', 403)
    return {field: sorted(items) for field, items in value.items()}


def deployment_conflict(run, key):
    """Les déploiements historiques continuent de protéger leur périmètre."""
    from .core.models import Run
    from .ted_host import OPEN, TERMINAL_RUNS, state

    legacy = (Run.objects.filter(configuration__ted__state__in=OPEN)
              .exclude(state__in=TERMINAL_RUNS).exclude(pk=run.pk)
              .exclude(configuration__stage_reservations=True))
    if any(overlaps(key, item) for other in legacy for item in deployment_keys(state(other))):
        return True
    from .ted_host import web_slot

    managed = Run.objects.filter(Q(configuration__ted__has_key='stateful_baseline')
                                 | Q(configuration__ted__concurrent=True),
                                 configuration__ted__state__in=OPEN).exclude(pk=run.pk)
    for other in managed:
        record = state(other)
        if not any(overlaps(key, item) for item in deployment_keys(record)):
            continue
        if record.get('concurrent'):
            if os.path.lexists(web_slot(other, record)):
                return True
            continue
        if other.state not in TERMINAL_RUNS:
            return True
        if record['state'] != 'REPORTED' and web_slot(other, record).exists():
            return True
    return False


@transaction.atomic
def acquire(run, attempt, plan, request_id, *, changelog=False, retry_files=None):
    """Le savepoint empêche une acquisition partielle si le lot est contesté."""
    from .session_git import _reserve_files_locked, _written_fingerprint
    from .ted_concurrent import first_in_queue, private
    from .ted_host import state

    resource_guard()
    resource_keys = plan['resources']
    if resource_keys:
        record = state(run)
        if private(record) and any(overlaps(key, target) for key in resource_keys for target in deployment_keys(record)):
            c.require(set(deployment_keys(record)) <= set(resource_keys), 'stage-reservation-required')
            c.require(first_in_queue(run, record), 'stage-ted-activation-queued')
        for key in resource_keys:
            return_unused_banks(timezone.now(), key)
        held = tuple(Lease.objects.filter(state='HELD').values_list('resource_id', flat=True))
        c.require(not any(overlaps(key, other) for key in resource_keys for other in held)
                  and not any(deployment_conflict(run, key) for key in resource_keys
                              if key.startswith('deployment:')), 'stage-resource-held')
    if plan['write_paths']:
        _reserve_files_locked(run.actor, {
            'project_id': run.project_id, 'run_id': run.run_id,
            'request_id': 'stage-files-' + c.digest(request_id),
            'paths': plan['write_paths'],
        }, stage_attempt=attempt, changelog=changelog, retry_files=retry_files)
    for key in resource_keys:
        Resource.objects.get_or_create(pk=key)
        resource = Resource.objects.select_for_update().get(pk=key)
        resource.fencing += 1
        resource.save(update_fields=['fencing'])
        Lease.objects.create(run=run, resource=resource, fencing=resource.fencing, stage_attempt=attempt)
    return {**plan, 'initial': {path: _written_fingerprint(source_project(run), path)
                               for path in plan['write_paths']}}


def require_uses(run, paths=(), resources=(), *, allow_validated=False):
    if not enabled(run):
        return
    c.require(not run.configuration['stage_protocol'].get('waiting_reservations'),
              'stage-reservations-waiting', 409)
    if not (paths or resources):
        return
    entry = current(run)
    attempt = entry.get('attempt')
    plan = entry.get('reservations') or {}
    c.require(attempt and (allow_validated or not entry.get('validated'))
              and set(paths) <= set(plan.get('write_paths', ()))
              and set(resources) <= set(plan.get('resources', ())), 'stage-reservation-required', 409)
    live = ResourceReservation.objects.filter(run=run, expires__gt=timezone.now())
    if paths:
        files = GitFileReservation.objects.filter(stage_run=run, stage_attempt=attempt, active=True,
                                                 pk__in=live.filter(source='git').values('source_id'))
        c.require(set(paths) <= set(files.values_list('path', flat=True)), 'reservation-expired', 409)
    if resources:
        leases = Lease.objects.filter(run=run, stage_attempt=attempt, state='HELD', operation__isnull=True,
                                      pk__in=live.filter(source='lease').values('source_id'))
        c.require(set(resources) <= set(leases.values_list('resource_id', flat=True)), 'reservation-expired', 409)


def write_snapshot(run, index, path, *, observe_file=True):
    """L’empreinte est une observation de la frontière, sans validation du code."""
    from .git_commit_remove import context
    from .session_delivery import _head, _index_digest
    from .session_git import _written_fingerprint, shared_scope_digest

    c.require(index.state in ('PENDING', 'OPEN'), 'stage-write-recovery-index-protected', 409)
    options, env = context(run.project)
    branch, head = _head(run.project, options, env)
    return {'path': path, 'file': _written_fingerprint(source_project(run), path) if observe_file else None,
            'index_id': index.pk,
            'branch': branch, 'head': head, 'base_head': index.base_head,
            'index_sha256': _index_digest(index.index_path, run.project.owner_uid) if index.state == 'OPEN' else None,
            'shared_index_digest': shared_scope_digest(run.project, options, env, [path])}


def observe_expired_write(reservation):
    run = reservation.stage_run
    entry = current(run)
    if not enabled(run) or entry.get('attempt') != reservation.stage_attempt:
        return True
    if run.state in ('BLOCKED', 'CLOSED', 'CLOSURE_INVALID', 'CANCELLED_BEFORE_START'):
        return True
    if not c.no_pending(run):
        return False
    prior = Event.objects.filter(run=run, kind=EXPIRED_WRITE, data__reservation=reservation.pk)
    if prior.exists():
        return True
    try:
        from .publication_changelog import PATH
        from .session_git import _written_fingerprint
        if entry['stage'] == 11 and reservation.path == PATH and _published_changelog_matches(
                run, entry, reservation.git_index, _written_fingerprint(source_project(run), reservation.path)):
            return True
        proof = write_snapshot(run, reservation.git_index, reservation.path)
    except (OSError, c.Refused) as error:
        refusals = Event.objects.filter(run=run, kind='stage-write-expiry-protected',
                                        data__reservation=reservation.pk)
        if not refusals.exists():
            Event.objects.create(project=run.project, run=run, kind='stage-write-expiry-protected',
                data={'attempt': reservation.stage_attempt, 'reservation': reservation.pk,
                      'path': reservation.path, 'reason': getattr(error, 'code', 'file-proof-unavailable')})
        return False
    Event.objects.create(project=run.project, run=run, kind=EXPIRED_WRITE,
        data={'attempt': reservation.stage_attempt, 'reservation': reservation.pk, 'proof': proof,
              'origin': 'expiry-observation'})
    return True


def expired_writes(run, entry):
    if not enabled(run) or not entry:
        return {}
    events = Event.objects.filter(run=run, kind=EXPIRED_WRITE,
                                 data__attempt=entry['attempt']).order_by('pk')
    resolved = set(Event.objects.filter(run=run, kind='publication-expiry-reconciled',
                                         data__attempt=entry['attempt']).values_list('data__expiry_event', flat=True))
    return {event.data['proof']['path']: event.data['proof'] for event in events if event.pk not in resolved}


def expiry_only(dependencies):
    if not isinstance(dependencies, list) or not dependencies:
        return False
    return all(isinstance(item, str) and (
        'stage-file-proof-unavailable' in item or 'reservation-expired' in item
        or ('expir' in item.casefold() and ('réservation' in item.casefold() or 'bail' in item.casefold()))
    ) for item in dependencies)


def recovery_status(run, entry):
    if not enabled(run) or not entry:
        return None
    paths = set(expired_writes(run, entry))
    live = ResourceReservation.objects.filter(run=run,source='git',expires__gt=timezone.now())
    waiting = GitFileReservation.objects.filter(stage_run=run,stage_attempt=entry['attempt'],active=True)
    waiting = set(waiting.exclude(pk__in=live.values('source_id')).values_list('path',flat=True)) - paths
    protected = set(Event.objects.filter(run=run, kind='stage-write-expiry-protected',
                    data__attempt=entry['attempt']).values_list('data__path', flat=True)) - paths
    protected |= waiting
    from .publication_changelog import PATH
    if PATH in paths | protected and published_journal_proof(run, entry):
        paths.discard(PATH)
        protected.discard(PATH)
    if protected:
        return {'state': 'PROTECTED', 'stage': entry['stage'], 'attempt': entry['attempt'],
                'paths': sorted(protected), 'observed_paths': sorted(paths)}
    if paths:
        return {'state': 'RETRY_REQUIRED', 'stage': entry['stage'], 'attempt': entry['attempt'],
                'paths': sorted(paths), 'restart': True}
    return None


def expiry_resume_stage(stage):
    # Le Nettoyage doit être revalidé avant de réserver le journal de Publication.
    return 10 if stage == 11 else stage


def expired_worktree_merge(run, index, source, options, env, branch, head, observed, changed, *, resolutions=None):
    """Prouve la fusion future sans déplacer le worktree ni son index."""
    from .git_workspaces import view
    from .session_delivery import _git, _head
    from .worktree_reconciliation import checkout

    workspace = view(run)
    private, base = _head(source, options, env)
    c.require(workspace.get('state') == 'PREPARED' and workspace['target'] == branch
              and private == 'refs/heads/' + workspace['branch'] and base == workspace['base'] == index.base_head
              and _git(run.project, options, env, 'merge-base', '--is-ancestor', base, head).returncode == 0,
              'stage-write-recovery-worktree-divergent', details={'paths': sorted(changed)})
    resolutions = {} if resolutions is None else resolutions
    c.require(isinstance(resolutions, dict) and set(resolutions) <= set(changed),
              'stage-write-recovery-resolution-outside-framing', 403)
    recorded = {**workspace.get('initial_files', {}), **index.origin.get('finished_writes', {}),
                **{path: observed[path]['file'] for path in changed}}
    with checkout(source, run.project, options, env, branch, base, head, private, recorded,
                  preview=True, resolutions=resolutions) as proof:
        c.require(proof['state'] == 'READY', 'stage-write-recovery-upstream-conflict',
                  details={'paths': sorted(proof.get('conflicts', changed))})
        blobs = {path: proof['entries'][path][1] for path in sorted(resolutions)}
        return {'base': base, 'target': head, 'paths': sorted(changed), 'digest': proof['digest'],
                **({'resolution_blobs': blobs} if blobs else {})}


def read_expired_worktree_resolutions(run, blobs):
    from .git_commit_remove import OID, context
    from .worktree_reconciliation import _blob, _text

    c.require(isinstance(blobs, dict) and len(blobs) <= 128 and all(
        isinstance(oid, str) and OID.fullmatch(oid) for oid in blobs.values()
    ), 'stage-write-recovery-resolution-proof-invalid', 409)
    if not blobs:
        return {}
    options, env = context(run.project)
    try:
        return {path: _text(_blob(run.project, options, env, oid)) for path, oid in blobs.items()}
    except (OSError, ValueError, c.Refused) as error:
        raise c.Refused('stage-write-recovery-resolution-unavailable', 409) from error


def reported_ted_review(run, entry):
    from .ted_host import state, ted_web

    record = state(run)
    return (entry['stage'] == 8 and record.get('state') == 'REPORTED'
            and record.get('profile') == ted_web.PROFILE and bool(record.get('live_proof'))
            and Event.objects.filter(run=run, kind='ted-report',
                                     data__digest=c.digest(record)).exists())


def reconciled_expired_worktree(run, entry, index, source, options, env, branch, head, observed):
    """Lie une avance déjà effectuée aux observations historiques du même passage."""
    from .core.models import GitDelivery
    from .git_workspaces import view
    from .session_delivery import _git, _head

    bases = {snapshot['base_head'] for snapshot in observed.values()}
    if bases == {index.base_head}:
        return None
    workspace = view(run)
    c.require(len(bases) == 1 and index.state == 'PENDING' and entry['stage'] <= 6
              and workspace.get('state') == 'PREPARED' and workspace['target'] == branch
              and workspace['base'] == index.base_head
              and source.root != run.project.root and not GitDelivery.objects.filter(run=run).exists(),
              'stage-write-recovery-source-divergent')
    previous, = bases
    base = index.base_head
    private_branch = 'refs/heads/' + workspace['branch']
    c.require(bool(previous) and _head(source, options, env) == (private_branch, base)
              and _git(run.project, options, env, 'merge-base', '--is-ancestor', previous, base).returncode == 0
              and _git(run.project, options, env, 'merge-base', '--is-ancestor', base, head).returncode == 0,
              'stage-write-recovery-worktree-divergent')
    expiry = Event.objects.filter(run=run, kind=EXPIRED_WRITE,
                                  data__attempt=entry['attempt']).order_by('-pk').first()
    c.require(expiry is not None, 'stage-write-recovery-receipt-missing')
    receipt = {'state': 'RECONCILED', 'previous': previous, 'target': base}
    applied = Event.objects.filter(run=run, kind='git-worktree-reconciliation-applied', pk__gt=expiry.pk,
                                    data__receipt=receipt).order_by('-pk').first()
    c.require(applied is not None, 'stage-write-recovery-receipt-missing')
    for start, end in ((previous, base), (base, head)):
        unchanged = _git(run.project, options, env, 'diff', '--quiet', '--no-ext-diff',
                         start, end, '--', *sorted(observed))
        c.require(unchanged.returncode == 0, 'stage-write-recovery-upstream-conflict')
    return {'event': applied.pk, 'receipt': receipt, 'request_id': applied.data['request_id']}


def expired_advance_proof(run, entry, *, resolutions=None):
    """Observe une avance de branche compatible avec les écritures expirées."""
    from hashlib import sha256
    from .core.models import GitDelivery
    from .git_commit_remove import context
    from .publication_changelog import PATH, git_blob
    from .publication_history import _journal_contains
    from .session_delivery import _git, _head
    from .session_git import shared_entry_matches

    status = recovery_status(run, entry)
    c.require(status and status['state'] == 'RETRY_REQUIRED', 'stage-write-recovery-unavailable')
    c.require(run.state in ('WORKING', 'FINALIZATION_PENDING') and not run.suspension
              and not run.review and c.no_pending(run)
              and not GitDelivery.objects.filter(run=run, state__in=(
                  'PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN')).exists(),
              'stage-write-recovery-effects-protected')
    if entry['stage'] == 11:
        deliveries = GitDelivery.objects.filter(run=run)
        reconciled = entry['cab'].get('before_effect_reconciliation', {})
        c.require(not deliveries.exists() or (
            reconciled.get('state') == 'FAILED_NO_EFFECTS'
            and reconciled.get('effects_issued') is False
            and not deliveries.exclude(pk=reconciled['delivery_id']).exists()
            and deliveries.filter(pk=reconciled['delivery_id'], state='FAILED',
                                  commit_oid='', tag_oid='').exists()),
            'stage-write-recovery-publication-unproven')
    observed = expired_writes(run, entry)
    paths = sorted(observed)
    c.require(not GitFileReservation.objects.filter(project=run.project, path__in=paths, active=True).exists()
              and not held_resources(run, entry['attempt']).exists(), 'stage-write-recovery-reserved')
    index = GitSessionIndex.objects.get(change_id=run.change_record_id, session_id=run.coding_session_id)
    options, env = context(run.project)
    branch, head = _head(run.project, options, env)
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    snapshots = {}
    shared = None
    source = source_project(run)
    reconciled = reconciled_expired_worktree(run, entry, index, source, options, env, branch, head, observed)
    worktree_changes = set()
    for path in paths:
        before = observed[path]
        now = write_snapshot(run, index, path)
        local_journal = path == PATH and entry['stage'] == 11 and source.root == run.project.root
        stable = ('branch', 'index_id', 'index_sha256')
        if reconciled is None:
            stable += ('base_head',)
        if not local_journal:
            stable += ('file',)
        c.require(all(before[key] == now[key] for key in stable),
                  'stage-write-recovery-source-divergent', details={'path': path})
        c.require(now['head'] == head and now['branch'] == branch
                  and (reconciled is not None or before['head'] != head)
                  and _git(run.project, options, env, 'merge-base', '--is-ancestor',
                           before['head'], head).returncode == 0,
                  'stage-write-recovery-head-divergent', details={'path': path})
        changed = _git(run.project, options, env, 'diff', '--quiet', '--no-ext-diff',
                       before['head'], head, '--', path)
        if changed.returncode == 0:
            c.require(before['file'] == now['file'] and before['shared_index_digest'] == now['shared_index_digest'],
                      'stage-write-recovery-shared-index-divergent', details={'path': path})
        elif changed.returncode == 1 and local_journal:
            from .shared_delivery_recovery import prove_local_advance

            shared = prove_local_advance(run, entry, before, now, options, env, head, index)
        elif (changed.returncode == 1 and reconciled is None and path != PATH and source.root != run.project.root
              and index.state == 'PENDING'
              and (entry['stage'] <= 6 or reported_ted_review(run, entry))):
            c.require(shared_entry_matches(run.project, options, env, path, commit=head),
                      'stage-write-recovery-shared-index-divergent', details={'path': path})
            worktree_changes.add(path)
        else:
            c.require(changed.returncode == 1 and path == PATH and entry['stage'] == 11
                      and source_project(run).root != run.project.root and index.state == 'OPEN'
                      and now['file'] is not None
                      and shared_entry_matches(run.project, options, env, path, commit=head),
                      'stage-write-recovery-upstream-conflict', details={'path': path})
            old = git_blob(_git, run.project, options, env, before['head'] + ':' + path, required=True)
            published = git_blob(_git, run.project, options, env, head + ':' + path, required=True)
            draft = git_blob(_git, run.project, options, {**env, 'GIT_INDEX_FILE': index.index_path},
                             ':' + path, required=True)
            c.require(sha256(draft).hexdigest() == now['file']['sha256']
                      and _journal_contains(old, draft) and _journal_contains(old, published),
                      'stage-write-recovery-journal-conflict', details={'path': path})
            object_id = _git(run.project, options, {**env, 'GIT_INDEX_FILE': index.index_path},
                             'rev-parse', '--verify', ':' + path)
            c.require(object_id.returncode == 0, 'stage-write-recovery-journal-conflict')
            now['draft_object'] = object_id.stdout.decode('ascii').strip()
            now['published_journal_sha256'] = sha256(published).hexdigest()
        snapshots[path] = now
    c.require(resolutions is None or isinstance(resolutions, dict) and set(resolutions) <= worktree_changes,
              'stage-write-recovery-resolution-outside-framing', 403)
    merge = (expired_worktree_merge(run, index, source, options, env, branch, head, observed,
                                    worktree_changes, resolutions=resolutions)
             if worktree_changes else None)
    return {'attempt': entry['attempt'], 'previous_stage': entry['stage'],
            'resume_stage': expiry_resume_stage(entry['stage']), 'head': head,
            'observed': observed, 'snapshots': snapshots,
            'draft_change': entry.get('changelog', {}).get('change'),
            'previous_publication': entry['cab'].get('before_effect_reconciliation'),
            **({'shared_delivery': shared} if shared else {}),
            **({'worktree_merge': merge} if merge else {}),
            **({'reconciled_worktree': reconciled} if reconciled else {})}


def approved_expired_advance(run, previous, stage, plan):
    from .run_recovery import APPLIED, RECONCILE_EXPIRED_WRITE

    approval = Event.objects.filter(run=run, kind=APPLIED,
        data__proof__action=RECONCILE_EXPIRED_WRITE, data__proof__attempt=previous['attempt'],
    ).order_by('-pk').first()
    if approval is None:
        return None
    expected = approval.data['proof']
    resolutions = read_expired_worktree_resolutions(run, expected.get('worktree_merge', {}).get('resolution_blobs', {}))
    proof = expired_advance_proof(run, previous, resolutions=resolutions)
    c.require(all(expected.get(key) == value for key, value in proof.items()),
              'stage-write-recovery-preview-stale')
    c.require(stage == proof['resume_stage'], 'stage-write-recovery-resume-stage-required',
              details={'stage': proof['resume_stage']})
    requested = set(plan['write_paths'])
    return {path: {'file': snapshot['file']} if path in requested else None
            for path, snapshot in proof['snapshots'].items()}


def check_retry(run, previous, stage, restart, plan, *, recovered=None):
    if not enabled(run) or not previous:
        return
    from .resource_reservations import return_idle_files

    resource_guard()
    paths = previous.get('reservations', {}).get('write_paths', [])
    if paths:
        return_idle_files(timezone.now(), run.project, paths)
    status = recovery_status(run, previous)
    c.require(not status or status['state'] != 'PROTECTED', 'stage-write-recovery-protected', 409,
              details=status)
    current_proof = {
        path: proof for path, proof in expired_writes(run, previous).items()
        if status and path in status['paths']
    }
    if not current_proof:
        return
    if recovered is not None:
        c.require(restart and stage == previous['stage'] and not plan['write_paths']
                  and set(current_proof) <= set(recovered.get('recovered_paths', {})),
                  'stage-write-retry-required', 409)
        c.require(not GitFileReservation.objects.filter(project=run.project,
                  path__in=current_proof, active=True).exists(), 'stage-write-retry-reserved', 409)
        return list(Event.objects.filter(run=run, kind=EXPIRED_WRITE, data__attempt=previous['attempt'])
                    .order_by('pk').values_list('pk', flat=True))
    approved = approved_expired_advance(run, previous, stage, plan)
    if approved is not None:
        return approved
    from .publication_changelog import PATH
    from .undispatched_delivery_recovery import verify_expired_changelog_return

    if PATH not in plan['write_paths'] and verify_expired_changelog_return(run, previous, stage, current_proof):
        return None
    c.require(restart and stage == previous['stage'], 'stage-write-retry-required', 409,
              details={'paths': sorted(current_proof)})
    c.require(c.no_pending(run), 'stage-reservation-effects-unresolved')
    index = GitSessionIndex.objects.select_for_update().get(change_id=run.change_record_id,
                                                            session_id=run.coding_session_id)
    requested = set(plan['write_paths'])
    retry_files = {}
    for path, expected in sorted(current_proof.items()):
        selected = path in requested
        if selected:
            c.require(not GitFileReservation.objects.filter(project=run.project, path=path, active=True)
                      .exclude(stage_run=run, stage_attempt=previous['attempt']).exists(),
                      'stage-write-retry-reserved', 409, details={'path': path})
        snapshot = write_snapshot(run, index, path, observe_file=selected)
        observed = snapshot.pop('file')
        c.require(snapshot == {key: value for key, value in expected.items() if key != 'file'},
                  'stage-write-retry-divergent', 409, details={'path': path, 'reason': 'git-boundary'})
        retry_files[path] = {'file': observed} if selected else None
    return retry_files


def held_resources(run, attempt):
    return Lease.objects.filter(run=run, stage_attempt=attempt, state='HELD',
                                operation__isnull=True).order_by('pk')


def resource_proof(lease):
    from .run_cleanup import bank_proof

    proof = bank_proof(lease) if lease.resource_id.startswith(('docker:', 'lxc:', 'browser:')) else None
    c.require(proof != () and not lease.evidence.get('uncertain'), 'stage-resource-cleanup-unproven')
    return proof


def check_resource_release(run, attempt):
    for lease in held_resources(run, attempt):
        resource_proof(lease)


def published_journal_proof(run, entry):
    from .core.models import GitSessionIndex
    from .publication_changelog import PATH
    from .session_git import _written_fingerprint

    if (entry.get('stage') != 11 or entry.get('changelog', {}).get('state') != 'COMPLETED'
            or not c.no_pending(run)):
        return False
    index = GitSessionIndex.objects.filter(
        change_id=run.change_record_id, session_id=run.coding_session_id, state='RETIRED',
    ).first()
    return index is not None and _published_changelog_matches(
        run, entry, index, _written_fingerprint(source_project(run), PATH)
    )


def _published_changelog_matches(run, entry, index, fingerprint):
    """Reconnaît le journal livré, y compris après une publication qui le préserve."""
    import hashlib

    from .core.models import GitDelivery
    from .git_workspaces import verified_publication_successor
    from .publication_changelog import PATH, enabled as managed_changelog
    from .publication_history import _journal_contains
    from .session_delivery import _git, _head
    from .git_commit_remove import context

    proof = entry.get('changelog', {})
    expected = proof.get('sha256')
    if not (managed_changelog(run) and entry['stage'] == 11
            and index.state == 'RETIRED' and proof.get('state') == 'COMPLETED'
            and expected and fingerprint):
        return False
    cab = entry['cab']
    delivery = GitDelivery.objects.filter(
        run=run, git_index=index, state='COMPLETED', version=cab['version'],
        plan__source_revision=cab['source_revision'], steps__key='retire',
        steps__state='COMPLETED', steps__receipt__verified=True,
    ).exclude(commit_oid='').first()
    if delivery is None:
        return False
    options, env = context(run.project)
    blob = _git(run.project, options, env, 'show', delivery.commit_oid + ':' + PATH)
    if blob.returncode or hashlib.sha256(blob.stdout).hexdigest() != expected:
        return False
    if fingerprint['sha256'] == expected:
        return True

    branch, head = _head(run.project, options, env)
    if verified_publication_successor(delivery, branch, head, options, env) is None:
        return False
    latest = _git(run.project, options, env, 'show', head + ':' + PATH)
    if latest.returncode or hashlib.sha256(latest.stdout).hexdigest() != fingerprint['sha256']:
        return False
    try:
        return _journal_contains(blob.stdout, latest.stdout)
    except (ValueError, UnicodeError):
        return False


def _reconciled_changelog_matches(run, entry, fingerprint):
    """Reconnaît la preuve de réconciliation pour la restitution du passage."""
    from hashlib import sha256
    from .git_commit_remove import context
    from .publication_changelog import PATH
    from .session_delivery import _git, _head

    if entry.get('stage') != 11 or fingerprint is None:
        return False
    options, env = context(run.project)
    _, head = _head(run.project, options, env)
    proof = Event.objects.filter(run=run, kind='publication-expiry-reconciled',
        data__attempt=entry['attempt'], data__receipt__state='RETRY_ALLOWED',
        data__receipt__head=head, data__receipt__changelog_sha256=fingerprint['sha256']).first()
    if proof is None:
        return False
    published = _git(run.project, options, env, 'show', head + ':' + PATH)
    return published.returncode == 0 and sha256(published.stdout).hexdigest() == fingerprint['sha256']


def release(run, entry, *, closing=False, retry_files=None):
    """Fige les preuves puis libère sans créer les avis des triggers historiques."""
    from .core.models import GitSessionIndex
    from .publication_changelog import PATH as changelog_path
    from .session_git import _written_fingerprint, verify_releasable_index

    if not enabled(run) or not entry:
        return
    attempt = entry['attempt']
    if Event.objects.filter(run=run, kind='stage-reservations-released', data__attempt=attempt).exists():
        return
    resource_guard()
    c.require(c.no_pending(run, terminal_git=closing), 'stage-reservation-effects-unresolved')
    held = held_resources(run, attempt).select_for_update()
    for lease in held:
        proof = resource_proof(lease)
        lease.evidence = {**lease.evidence, 'stage_cleanup': proof}
        lease.save(update_fields=['evidence'])
    files = GitFileReservation.objects.filter(stage_run=run, stage_attempt=attempt)
    initial = entry.get('reservations', {}).get('initial', {})
    retry_files = retry_files or {}
    if initial:
        index = GitSessionIndex.objects.select_for_update().get(change_id=run.change_record_id,
                                                                session_id=run.coding_session_id)
        proven = index.origin.get('finished_writes', {})
        staged = set(index.origin.get('staged_sources', []))
        snapshots = {}
        expired = expired_writes(run, entry)
        for path, before in initial.items():
            if path in retry_files:
                continue
            workspace = source_project(run)
            fingerprint = _written_fingerprint(workspace, path)
            if fingerprint == before:
                continue
            if path in staged and path not in proven and index.state == 'OPEN':
                try:
                    verify_releasable_index(workspace, index.index_path, [path])
                except c.Refused as error:
                    if error.code != 'session-git-release-unstaged':
                        raise
                else:
                    continue
            if path == changelog_path and (_published_changelog_matches(run, entry, index, fingerprint)
                                           or _reconciled_changelog_matches(run, entry, fingerprint)):
                continue
            c.require(files.filter(path=path, active=True).exists() or
                      path in proven and proven[path] == fingerprint or
                      path in expired and expired[path]['file'] == fingerprint, 'stage-file-proof-unavailable')
            snapshots[path] = fingerprint
        if snapshots or retry_files.keys() & proven.keys():
            retained = {path: proof for path, proof in proven.items() if path not in retry_files}
            index.origin = {**index.origin, 'finished_writes': {**retained, **snapshots}}
            index.save(update_fields=['origin', 'updated'])
    with connection.cursor() as cursor:
        cursor.execute("SELECT set_config('cab.stage_release', 'on', true)")
    file_count = files.filter(active=True).update(active=False, released=timezone.now())
    lease_count = held.update(state='RELEASED')
    with connection.cursor() as cursor:
        cursor.execute("SELECT set_config('cab.stage_release', 'off', true)")
    c.event(run, 'stage-reservations-released', {
        'stage': entry['stage'], 'attempt': attempt, 'closing': closing,
        'files': file_count, 'resources': lease_count,
    })
