"""Reprendre un commit dont le dispatch n’a produit aucun effet."""
import os
from pathlib import Path
import re
import threading

from django.db import close_old_connections, transaction
from django.db.models import Q

from . import session_delivery as delivery
from .connector_process import alive, identity
from .core import commands as c
from .core.models import Event, GitDelivery, GitDeliveryStep, GitSessionEffect, Lease, Maintenance, Operation, TerminalGitCommit
from .core.models import ProjectArtifactBuild, ProjectForgeArtifactPublication
from .preexisting_git import git_guard


BEFORE_EFFECT_ACTIONS = ('inspect_unstarted_delivery', 'reconcile_unstarted_delivery')
BEFORE_EFFECT_RECONCILED = 'unstarted-delivery-reconciled'
WORKER_INTERRUPTED = 'delivery-worker-interrupted'


def unstarted_steps(steps):
    return bool(steps) and all(step['state'] == 'PENDING' and not step['receipt'] for step in steps)


def missing_preparation_failure(current, steps=None):
    if (current.state != 'FAILED' or not current.plan.get('cicdf_prepared_version')
            or current.plan.get('scope') != 'project' or current.commit_oid or current.tag_oid):
        return False
    if steps is None:
        steps = list(current.steps.values('key', 'state', 'receipt'))
    by_key = {step['key']: step for step in steps}
    if set(by_key) != set(delivery._delivery_keys(current.plan)):
        return False
    version = by_key.get('version')
    return (version is not None and version['state'] == 'FAILED'
            and version['receipt'] == {'error': 'session-delivery-worktree-version-unprepared'}
            and unstarted_steps([step for step in steps if step['key'] != 'version']))


def resume_stage(admitted, observed, inventory_unchanged):
    if admitted != observed:
        return 7
    return 11 if inventory_unchanged else 10


def cleanup_inventory_unchanged(run, cleanup, observed, entry):
    from .publication_changelog import PATH, validate_index

    if not cleanup or not cleanup.get('available') or not observed.get('available'):
        return False
    if observed['digest'] == cleanup['digest']:
        return True
    journal = entry.get('changelog', {})
    if journal.get('state') != 'COMPLETED':
        return False
    before, after = cleanup.get('entries'), observed.get('entries')
    if not isinstance(before, list) or not isinstance(after, list):
        return False
    if ([row for row in before if row['path'] != PATH]
            != [row for row in after if row['path'] != PATH]):
        return False
    try:
        return bool(journal.get('sha256')) and validate_index(run, journal) == journal['sha256']
    except (c.Refused, OSError, ValueError):
        return False


def publication_interruption_receipt(current, reference):
    from .core.models import ChangeStageIteration

    # L’observation d’un PID disparu marque la livraison UNKNOWN sans émettre
    # ce reçu de passage. Le reçu historique vient du chemin terminal du worker.
    phase_ref = c.digest([current.run_id, 'phase', reference])
    row = ChangeStageIteration.objects.filter(
        run_id=current.run_id, reference=phase_ref, stage__key='publication',
        asynchronous=True, state='UNKNOWN', started_at__lte=current.created,
        ended_at__isnull=True,
    ).values('id', 'receipt').first()
    if row is None:
        return None
    receipt = {key:value for key,value in row['receipt'].items() if key != 'token_tracking'}
    return row['id'] if receipt == {'delivery_id':current.pk, 'state':'UNKNOWN'} else None


def private_index_evidence(project, index, options, env, observed, stored, admitted, *, allow_cache):
    historical = admitted.get('index_sha256') if admitted else observed
    c.require(observed == stored, 'unstarted-delivery-index-divergent')
    if observed == historical:
        return None
    c.require(allow_cache and isinstance(historical, str)
              and re.fullmatch(r'[0-9a-f]{64}', historical) is not None,
              'unstarted-delivery-index-divergent')
    c.require(index.keep_ref == 'refs/cab/session-index/' + Path(index.index_path).stem,
              'unstarted-delivery-index-divergent')
    kept = delivery._git(project, options, env, 'rev-parse', '--verify', index.keep_ref)
    c.require(kept.returncode == 0 and kept.stdout.decode('ascii').strip() == index.keep_oid,
              'unstarted-delivery-index-divergent')
    private = {**env, 'GIT_INDEX_FILE': index.index_path, 'GIT_OPTIONAL_LOCKS': '0'}
    equivalent = delivery._git(project, options, private, 'diff', '--cached', '--quiet',
                               '--no-ext-diff', '--ignore-submodules=none', index.keep_oid, '--')
    c.require(equivalent.returncode == 0, 'unstarted-delivery-index-divergent')
    return {'admission_sha256': historical, 'receipt_sha256': stored, 'keep_oid': index.keep_oid}


def verify_late_admission(run, cab, stored_git, admitted, candidate, *, requalify, private_cache=None):
    from .stage_protocol import _publication_snapshot

    stored_digest = c.digest(stored_git)
    same_admission = not admitted or admitted.get('git_sha256') == stored_digest
    if requalify:
        c.require(same_admission, 'unstarted-delivery-admission-divergent')
        return False

    c.require(candidate is not None and candidate['git_sha256'] == stored_digest,
              'unstarted-delivery-admission-divergent')
    if same_admission and private_cache is None:
        return False

    # L’ancien calcul est admis uniquement si l’instantané entier est reproductible.
    snapshot_options = {}
    if private_cache is not None:
        snapshot_options['historical_index_digest'] = private_cache['admission_sha256']
        if _publication_snapshot(run, cab, **snapshot_options) == admitted:
            return False
    legacy = _publication_snapshot(run, cab, legacy_reports=True, **snapshot_options)
    c.require(legacy == admitted, 'unstarted-delivery-admission-divergent')
    return True


def before_effect_snapshot(current, *, original_state=None):
    """Inspecter une livraison durable avant son premier effet, sans modifier son reçu."""
    from .git_commit_remove import context
    from .requested_effects import pending
    from .run_cleanup import inventory
    from .stage_protocol import KEY, _publication_snapshot

    run = current.run
    c.working(run)
    c.require(not run.review and not run.mandate.get('native_frozen_at'),
              'unstarted-delivery-run-protected')
    steps = list(current.steps.order_by('pk').values('key', 'state', 'receipt'))
    late = missing_preparation_failure(current, steps)
    state = current.state if original_state is None else original_state
    c.require((state == 'UNKNOWN' or late) and not current.commit_oid and not current.tag_oid
              and current.git_index.state == 'OPEN', 'unstarted-delivery-state-protected')
    step = run.configuration.get(KEY, {}).get('current', {})
    cab = step.get('cab', {})
    admitted = cab.get('admission_snapshot', {})
    plan = current.plan
    entry_state = 'ADMITTED'
    if original_state is not None:
        plan = {key: value for key, value in plan.items() if key != 'before_effect_reconciliation'}
        entry_state = 'FAILED'
    c.require(step.get('stage') == 11 and not step.get('validated')
              and cab.get('state') == entry_state and cab.get('execution_finished') is True
              and cab.get('reference') and cab['reference'] == plan.get('publication_ref')
              and cab.get('version') == current.version and cab.get('scope') == plan.get('scope')
              and all(bool(cab.get(key)) == bool(plan.get(key)) for key in ('git_only', 'preserve_version'))
              and ((late and not admitted) or (
                  admitted.get('index') == current.git_index_id
                  and admitted.get('revision') == plan.get('source_revision')
                  and (late or admitted.get('git_sha256') == c.digest(plan.get('git'))))),
              'unstarted-delivery-admission-divergent')
    c.require((late or unstarted_steps(steps)) and any(item['key'] == 'commit' for item in steps),
              'unstarted-delivery-step-dispatched')
    project = current.project
    reservations = Lease.objects.filter(run__project=project, state='HELD')
    if late or current.concurrent and plan.get('project_version_after_commit') is True:
        from .stage_reservations import project_version_resource

        reservations = reservations.exclude(run=run, stage_attempt=step['attempt'],
                                            resource_id=project_version_resource(run), operation__isnull=True)
    preparation = None
    if late:
        failed = current.steps.get(key='version', state='FAILED')
        prepared = delivery.prepared_version_event(run, current.version)
        receipt = prepared.data['receipt']
        paths = receipt.get('updated_paths')
        c.require(prepared.created >= failed.updated and isinstance(paths, list),
                  'unstarted-delivery-preparation-divergent')
        delivery.worktree_version_receipt(run, plan, current.version)
        preparation = {'event': prepared.pk, 'request_id': prepared.data['request_id'], 'receipt': receipt}
    c.require(not pending(run)
              and not Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists()
              and not GitDelivery.objects.filter(project=project, state__in=(
                  'PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN')).exclude(pk=current.pk).exists()
              and not GitSessionEffect.objects.filter(run__project=project).filter(
                  Q(run=run, request_id__startswith=f'delivery-{current.pk}-')
                  | Q(state__in=('INTENT', 'RUNNING', 'UNKNOWN'))
                  | Q(created__gte=current.created)).exists()
              and not Operation.objects.filter(run__project=project).exclude(state__in=c.TERMINAL).exists()
              and not reservations.exists()
              and not TerminalGitCommit.objects.filter(run=run).exists()
              and not ProjectArtifactBuild.objects.filter(project=project, created__gte=current.created).exists()
              and not ProjectForgeArtifactPublication.objects.filter(project=project, created__gte=current.created).exists(),
              'unstarted-delivery-effects-protected')

    options, env = context(project)
    branch, head = delivery._head(project, options, env)
    c.require(head == plan['git']['head'] and (not admitted or head == admitted.get('head'))
              and branch == plan['git']['branch'],
              'unstarted-delivery-local-references-divergent')
    if not plan.get('preserve_version'):
        tag = delivery._git(project, options, env, 'show-ref', '--verify', '--quiet', 'refs/tags/' + current.version)
        c.require(tag.returncode == 1, 'unstarted-delivery-local-references-divergent')
    observed = delivery.delivery_preflight(project, current.version,
        defer_releases=plan.get('defer_releases', False), git_only=plan.get('git_only', False),
        preserve_version=plan.get('preserve_version', False),
        allow_current_version=plan.get('project_version_after_commit', False),
        **({'concurrent':current.concurrent} if late else {}))
    same_delivery = (all(plan.get(key) == value for key, value in observed.items()) if late
                     else c.digest(observed) == admitted.get('delivery_sha256'))
    c.require(same_delivery and observed['env_sha256'] == plan['env_sha256'],
              'unstarted-delivery-forges-or-configuration-divergent')

    revision = c.revision(run)
    requalify = late and (revision != plan['source_revision'] or bool(preparation['receipt']['updated_paths']))
    index_digest = delivery._index_digest(current.git_index.index_path, project.owner_uid)
    private_cache = private_index_evidence(project, current.git_index, options, env, index_digest,
                                           plan['git']['index_digest'], admitted,
                                           allow_cache=late and not requalify)
    if late:
        from .session_git import shared_scope_digest

        adoption = plan['git']['full']['adoption']
        c.require(shared_scope_digest(project, options, env, adoption['paths']) == adoption['shared_digest'],
                  'unstarted-delivery-index-divergent')
    candidate = _publication_snapshot(run, cab) if not requalify and revision == plan['source_revision'] else None
    if private_cache is not None:
        c.require(candidate is not None and candidate['index_sha256'] == index_digest,
                  'unstarted-delivery-index-divergent')
    legacy_admission = late and verify_late_admission(
        run, cab, plan['git'], admitted, candidate, requalify=requalify, private_cache=private_cache,
    )
    if private_cache is not None:
        c.require(delivery._index_digest(current.git_index.index_path, project.owner_uid) == index_digest,
                  'unstarted-delivery-index-divergent')
    cleanup = run.configuration[KEY].get('active', {}).get('10', {}).get('cab', {}).get('inventory')
    inventory_unchanged = cleanup_inventory_unchanged(run, cleanup, inventory(run), step)
    worker = Event.objects.filter(run=run, kind=WORKER_INTERRUPTED, data__delivery_id=current.pk,
                                  data__executor=current.executor, data__plan_digest=c.digest(plan),
                                  created__gte=current.created).last()
    legacy_receipt = publication_interruption_receipt(current, cab['reference']) if worker is None else None
    stopped = late or bool(current.executor) and (
        worker is not None or legacy_receipt is not None or not alive(current.executor)
    )
    next_stage = (7 if requalify else 11) if late else resume_stage(admitted, candidate, inventory_unchanged)
    remote_heads = {forge['name']: forge['remote'] for forge in observed['forges']}
    return {'delivery_id':current.pk, 'run_id':run.run_id, 'session_id':run.session_id,
            'generation':run.generation, 'framing_digest':run.mandate.get('framing_digest'),
            'policy_digest':run.finalization_plan.digest, 'version':current.version,
            'scope':plan['scope'], 'git_only':plan.get('git_only', False),
            'preserve_version':plan.get('preserve_version', False),
            'attempt':step['attempt'], 'publication_ref':cab['reference'],
            'plan_digest':c.digest(plan), 'state':state, 'steps':steps,
            'executor':current.executor, 'worker_event_id':worker.pk if worker else None,
            'worker_publication_receipt_id':legacy_receipt,
            'worker_stopped':stopped, 'ready':stopped,
            'blockers':[] if stopped else ['unstarted-delivery-worker-still-observed'],
            'head':head, 'remote_heads':remote_heads, 'index_sha256':index_digest,
            'source_revision':revision, 'candidate':candidate, 'admission':admitted,
            'resume_stage':next_stage,
            **({'legacy_admission_verified': True} if legacy_admission else {}),
            **({'private_index_cache': private_cache} if private_cache is not None else {}),
            **({'reason':'missing-version-preparation', 'preparation':preparation} if late else {})}


def dispatch_before_effect(actor, data):
    from .stage_protocol import KEY, _save

    inspect = data['action'] == BEFORE_EFFECT_ACTIONS[0]
    fields = {'action', 'project_id', 'run_id', 'delivery_id'}
    if not inspect:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(actor.active and actor.pk == 'system-admin' and actor.uid == 0
              and actor.role == 'admin' and type(data.get('delivery_id')) is int
              and set(data) == fields, 'unstarted-delivery-authority-required', 403)
    with git_guard(), transaction.atomic():
        run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False, lock=True)
        row = GitDelivery.objects.select_for_update().filter(pk=data['delivery_id'], run=run).first()
        c.require(row is not None, 'unstarted-delivery-receipt-not-found', 404)
        if not inspect:
            key = c.identifier(data['request_id'])
            authorization = data['authorization']
            c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
                      'unstarted-delivery-authorization-required', 400)
            prior = Event.objects.filter(run=run, kind=BEFORE_EFFECT_RECONCILED,
                                         data__request_id=key).first()
            if prior:
                c.require(prior.data['request_digest'] == c.digest(data),
                          'unstarted-delivery-request-conflict')
                return prior.data['receipt']
        proof = before_effect_snapshot(row)
        digest = c.digest(proof)
        if inspect:
            return {**proof, 'expected_digest':digest, 'effects_issued':False}
        c.require(proof['ready'], 'unstarted-delivery-worker-still-observed')
        c.require(data['expected_digest'] == digest, 'unstarted-delivery-preview-stale')
        receipt = {'delivery_id':row.pk, 'run_id':run.run_id, 'request_id':key,
                   'state':'FAILED_NO_EFFECTS', 'original_state':proof['state'],
                   'proof_digest':digest, 'resume_stage':proof['resume_stage'],
                   'effects_issued':False,
                   **({'reason':proof['reason'], 'preparation_event':proof['preparation']['event']}
                      if 'reason' in proof else {})}
        c.event(run, BEFORE_EFFECT_RECONCILED, {'request_id':key, 'request_digest':c.digest(data),
            'authority':actor.pk, 'authorization':authorization, 'proof':proof, 'receipt':receipt})
        row.state = 'FAILED'
        row.plan = {**row.plan, 'before_effect_reconciliation':receipt}
        row.save(update_fields=['state','plan','updated'])
        protocol = run.configuration[KEY]
        entry = protocol['current']
        updated = {**entry, 'cab':{**entry['cab'], 'state':'FAILED',
                                   'error':'publication-reconciled-no-effects',
                                   'resume_stage':receipt['resume_stage'],
                                   'before_effect_reconciliation':receipt}}
        _save(run, {**protocol, 'current':updated, 'active':{**protocol['active'], '11':updated}})
        return receipt


def reconciled_delivery_proof(run, previous):
    receipt = previous['cab']['before_effect_reconciliation']
    row = GitDelivery.objects.select_for_update().filter(pk=receipt.get('delivery_id'), run=run).first()
    c.require(row is not None and row.state == 'FAILED'
              and row.plan.get('before_effect_reconciliation') == receipt
              and receipt.get('state') == 'FAILED_NO_EFFECTS' and receipt.get('effects_issued') is False,
              'unstarted-delivery-retry-divergent')
    event = Event.objects.filter(run=run, kind=BEFORE_EFFECT_RECONCILED,
                                 data__request_id=receipt['request_id']).first()
    proof = event.data.get('proof', {}) if event and event.data.get('receipt') == receipt else {}
    c.require(proof.get('attempt') == previous.get('attempt') and proof.get('ready') is True
              and c.digest(proof) == receipt.get('proof_digest'),
              'unstarted-delivery-retry-divergent')
    return row, proof


def verify_expired_changelog_return(run, previous, stage, expired):
    from .publication_changelog import PATH, validate_index
    from .stage_reservations import held_resources, write_snapshot
    from .core.models import GitFileReservation

    receipt = previous.get('cab', {}).get('before_effect_reconciliation', {})
    journal = previous.get('changelog', {})
    if (previous['stage'] != 11 or stage not in (7, 10) or stage != receipt.get('resume_stage')
            or set(expired) != {PATH} or journal.get('state') != 'COMPLETED'):
        return False
    row, proof = reconciled_delivery_proof(run, previous)
    steps = list(row.steps.order_by('pk').values('key', 'state', 'receipt'))
    c.require((unstarted_steps(steps) or missing_preparation_failure(row, steps))
              and not row.commit_oid and not row.tag_oid and row.git_index.state == 'OPEN'
              and c.no_pending(run) and not held_resources(run, previous['attempt']).exists()
              and not GitFileReservation.objects.filter(project=run.project, path=PATH, active=True).exists(),
              'unstarted-delivery-effects-protected')
    observed = write_snapshot(run, row.git_index, PATH)
    c.require(observed == expired[PATH] and observed['head'] == proof.get('head')
              and observed['index_sha256'] == proof.get('index_sha256')
              and c.revision(run) == proof.get('source_revision')
              and validate_index(run, journal) == journal.get('sha256'),
              'unstarted-delivery-changelog-divergent')
    return True


def reuse_reconciled_changelog(run, previous, plan):
    from .publication_changelog import validate_index

    receipt = previous.get('cab', {}).get('before_effect_reconciliation')
    old = previous.get('changelog', {})
    if not receipt or receipt.get('resume_stage') != 11 or old.get('state') != 'COMPLETED':
        return plan

    c.require(old.get('basis') == plan.get('basis')
              and old.get('history_commit') == plan.get('history_commit'),
              'unstarted-delivery-changelog-divergent')
    row, _ = reconciled_delivery_proof(run, previous)
    c.require(validate_index(run, old) == old.get('sha256'), 'unstarted-delivery-changelog-divergent')
    observed = before_effect_snapshot(row, original_state=receipt['original_state'])
    c.require(c.digest(observed) == receipt['proof_digest'], 'unstarted-delivery-retry-divergent')
    return old


def stopped_before_commit(current, executor, commit):
    """Accepte la fin du worker même si le daemon CAB reste vivant."""
    c.require(bool(executor), 'undispatched-commit-executor-protected')
    active_steps = ['commit'] if commit['state'] == 'RUNNING' else []
    interruption = Event.objects.filter(
        run_id=current.run_id, kind=WORKER_INTERRUPTED, data__delivery_id=current.pk,
        data__executor=executor, data__plan_digest=c.digest(current.plan),
        data__active_steps=active_steps, created__gte=current.created,
    ).last()
    c.require(interruption is not None or not alive(executor),
              'undispatched-commit-executor-protected')
    return interruption.pk if interruption is not None else None


def refresh_project_version_lease(current, request_id):
    """Réacquiert uniquement le bail prévu par la tentative de publication."""
    from . import stage_reservations

    run = current.run
    if not current.plan.get('project_version_after_commit') or not stage_reservations.enabled(run):
        return
    resource = stage_reservations.project_version_resource(run)
    try:
        stage_reservations.require_uses(run, resources=[resource])
    except c.Refused as error:
        if error.code != 'reservation-expired':
            raise
        attempt = stage_reservations.current(run)['attempt']
        stage_reservations.acquire(run, attempt, {'write_paths': [], 'resources': [resource]},
                                   request_id)
        stage_reservations.require_uses(run, resources=[resource])


def snapshot(current, admission=None):
    """Constat CAS avant le seul effet de commit, sous le verrou Git CAB."""
    from .stage_protocol import KEY, _publication_snapshot
    from .stage_reservations import project_version_resource
    from .requested_effects import pending

    run = current.run
    c.working(run)
    c.require(not run.review and not run.mandate.get('native_frozen_at'),
              'undispatched-commit-run-protected')
    c.require(current.plan.get('scope') == 'project' and current.plan.get('cicdf_prepared_version')
              and not current.plan.get('git_only') and not current.plan.get('preserve_version'),
              'undispatched-commit-scope-invalid')
    c.require(current.state == ('RUNNING' if admission else 'UNKNOWN')
              and not current.commit_oid and not current.tag_oid and current.git_index.state == 'OPEN',
              'undispatched-commit-state-protected')
    cab = run.configuration.get(KEY, {}).get('current', {})
    publication = cab.get('cab', {})
    c.require(cab.get('stage') == 11 and publication.get('state') == 'ADMITTED'
              and publication.get('reference') == current.plan.get('publication_ref')
              and not cab.get('validated'), 'undispatched-commit-stage-required')
    steps = {step.key: {'state': step.state, 'receipt': step.receipt}
             for step in current.steps.all()}
    version = steps['version']
    projection = steps['version-projection']
    c.require(version['state'] == projection['state'] == 'COMPLETED'
              and version['receipt'] == delivery.worktree_version_receipt(run, current.plan, current.version)
              and projection['receipt'].get('verified') is True, 'undispatched-commit-version-protected')
    original = admission.data['proof']['steps']['commit'] if admission else steps.get('commit')
    expected = {'state': 'RUNNING', 'receipt': {'recovery_event': admission.pk}} if admission else original
    c.require(original in ({'state': 'PENDING', 'receipt': {}}, {'state': 'RUNNING', 'receipt': {}})
              and steps.get('commit') == expected
              and all(value == {'state': 'PENDING', 'receipt': {}} for key, value in steps.items()
                      if key not in ('version', 'version-projection', 'commit')),
              'undispatched-commit-steps-protected')
    executor = admission.data['original_executor'] if admission else current.executor
    interruption_id = stopped_before_commit(current, executor, original)
    project_id = current.project_id
    leases = Lease.objects.filter(run__project_id=project_id, state='HELD')
    if current.plan.get('project_version_after_commit'):
        leases = leases.exclude(run=run, resource_id=project_version_resource(run),
                                stage_attempt=cab['attempt'], operation__isnull=True)
    c.require(not pending(run) and not TerminalGitCommit.objects.filter(run=run).exists()
              and not Maintenance.objects.filter(state__in=('PREPARED','INSTALLING')).exists()
              and not GitDelivery.objects.filter(project_id=project_id, state__in=('PENDING','RUNNING','PARTIAL','UNKNOWN')).exclude(pk=current.pk).exists()
              and not GitSessionEffect.objects.filter(run__project_id=project_id).filter(
                  Q(created__gte=current.created) | Q(state__in=('INTENT','RUNNING','UNKNOWN'))).exists()
              and not Operation.objects.filter(run__project_id=project_id).exclude(state__in=c.TERMINAL).exists()
              and not leases.exists()
              and not ProjectArtifactBuild.objects.filter(project_id=project_id,created__gte=current.created).exists()
              and not ProjectForgeArtifactPublication.objects.filter(project_id=project_id,created__gte=current.created).exists(),
              'undispatched-commit-concurrent-effects')
    observed = _publication_snapshot(run, publication)
    admitted = publication.get('admission_snapshot')
    c.require(observed == admitted and c.digest(current.plan['git']) == observed['git_sha256']
              and current.plan['source_revision'] == observed['revision'],
              'undispatched-commit-snapshot-divergent')
    steps['commit'] = original
    return {'delivery_id':current.pk,'run_id':run.run_id,'version':current.version,
            'plan_digest':c.digest(current.plan),'steps':steps,'snapshot':observed,
            'worker_interruption_id':interruption_id}


def worker(delivery_id, event_id, request_id):
    from .stage_reservations import project_version_resource, require_uses
    from .stage_substeps import phase

    close_old_connections()
    try:
        with git_guard():
            row=GitDelivery.objects.select_related('run__actor','run__project','project','git_index').get(pk=delivery_id)
            event=Event.objects.get(pk=event_id,run=row.run,kind='undispatched-commit-recovery-admitted')
            c.require(c.digest(snapshot(row,event)) == event.data['proof_digest'],
                      'undispatched-commit-snapshot-divergent')
            if row.plan.get('project_version_after_commit'):
                require_uses(row.run, resources=[project_version_resource(row.run)])
            git=row.plan['git']
            receipt=delivery.commit_session(row.run.actor,{'project_id':row.project_id,
                'run_id':row.run.run_id,'request_id':request_id,'version':row.version,
                'expected_index_digest':git['index_digest']},full=git['full'],
                separate_reports=row.plan.get('separate_reports',False),
                publication_reports=git.get('publication_reports'))
        with transaction.atomic():
            row=GitDelivery.objects.select_for_update().get(pk=delivery_id)
            reference=f'undispatched-commit-recovery-{event_id}'
            phase(row.run,'publication',reference,'RUNNING',{'delivery_id':row.pk,'recovery_event':event_id})
            row.commit_oid=receipt['commit'];row.tag_oid=receipt['tag_oid'] or ''
            row.plan={**row.plan,'publication_ref':reference,'recovery_intent':event_id}
            row.save(update_fields=['commit_oid','tag_oid','plan','updated'])
        delivery._set_step(delivery_id,'commit','COMPLETED',receipt)
        delivery._continue_after_commit(delivery_id,receipt)
    except Exception as error:
        row=GitDelivery.objects.select_related('run').get(pk=delivery_id)
        c.event(row.run,'undispatched-commit-recovery-interrupted',{
            'admission_event':event_id,'error':getattr(error,'code',type(error).__name__)})
        delivery._set_delivery_state(delivery_id,'UNKNOWN')
    finally:
        close_old_connections()


def dispatch(actor, data):
    inspect=data['action']=='inspect_undispatched_commit'
    keys={'action','project_id','run_id','delivery_id'}
    if not inspect:
        keys.update(('request_id','expected_digest','authorization'))
    c.require(set(data)==keys and actor.active and actor.role=='admin' and actor.uid==0
              and type(data['delivery_id']) is int,'undispatched-commit-authority-required',403)
    with git_guard(), transaction.atomic():
        row=GitDelivery.objects.select_for_update(of=('self',)).select_related(
            'run__actor','run__project','project','git_index').get(pk=data['delivery_id'])
        c.require(row.project_id==data['project_id'] and row.run.run_id==data['run_id'],
                  'undispatched-commit-identity-divergent')
        if not inspect:
            key=c.identifier(data['request_id'])
            authorization=data['authorization']
            c.require(isinstance(authorization,str) and 20<=len(authorization)<=4000,
                      'undispatched-commit-authorization-required',400)
            prior=Event.objects.filter(run=row.run,kind='undispatched-commit-recovery-admitted',data__request_id=key).first()
            if prior:
                c.require(prior.data['request_digest']==c.digest(data),'undispatched-commit-request-conflict')
                return prior.data['receipt']
        proof=snapshot(row)
        proof_digest=c.digest(proof)
        if inspect:
            return {**proof,'expected_digest':proof_digest,'effects_issued':False}
        c.require(data['expected_digest']==proof_digest,'undispatched-commit-snapshot-divergent')
        receipt={'delivery_id':row.pk,'version':row.version,'request_id':key,
                 'original_state':'UNKNOWN','state':'ADMITTED','version_replayed':False}
        old_executor=row.executor
        executor=identity(os.getpid())
        c.require(executor is not None, 'undispatched-commit-executor-unavailable')
        refresh_project_version_lease(row, key)
        c.event(row.run,'undispatched-commit-recovery-admitted',{
            'request_id':key,'request_digest':c.digest(data),'authority':actor.pk,
            'authorization':authorization,'proof':proof,'proof_digest':proof_digest,
            'original_executor':old_executor,'receipt':receipt})
        event=Event.objects.get(run=row.run,kind='undispatched-commit-recovery-admitted',data__request_id=key)
        step=GitDeliveryStep.objects.select_for_update().get(delivery=row,key='commit')
        step.state='RUNNING'
        step.receipt={'recovery_event':event.pk}
        step.save(update_fields=['state','receipt','updated'])
        row.state='RUNNING';row.executor=executor
        row.save(update_fields=['state','executor','updated'])
        operation='RECOVER-'+c.digest([row.pk,key,proof_digest])[:64]
        def launch():
            try:
                threading.Thread(target=worker,args=(row.pk,event.pk,operation),daemon=True).start()
            except RuntimeError:
                delivery._set_delivery_state(row.pk,'UNKNOWN')
        transaction.on_commit(launch)
        return receipt
