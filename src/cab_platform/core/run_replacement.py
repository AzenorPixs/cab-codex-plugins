"""Annulation traçable d’un cadrage direct resté avant l’exécution."""
from django.db import transaction

from . import commands as c
from .models import (
    Actor, Event, FinalizationPlan, GitDelivery, GitFileReservation, GitSessionIndex, Lease,
    MeasurementAction, MeasurementPeriod, ResourceReservation, Run, SessionArchive,
    TerminalGitCommit, Workshop,
)

CANCELLED = 'CANCELLED_BEFORE_START'
TERMINAL = {'CLOSED', 'CLOSURE_INVALID', 'BLOCKED', CANCELLED}
PREFLIGHT_REPLACEMENT = 'preflight_replacement'


def require_unstarted(run):
    c.require(run.mode == 'direct' and run.stage is None and run.state in ('WORKING','FINALIZATION_PENDING')
              and run.suspension in ('','STOP') and not run.review and not run.mandate.get('native_source')
              and not run.mandate.get('legacy_snapshot_id'), 'run-replacement-already-started', 409)
    used = (run.operation_set.exists() or run.finalization_evidence.exists() or run.git_effects.exists()
            or GitSessionIndex.objects.filter(initial_run=run).exists()
            or GitDelivery.objects.filter(run=run).exists() or Lease.objects.filter(run=run).exists()
            or MeasurementPeriod.objects.filter(run=run).exists() or MeasurementAction.objects.filter(run=run).exists()
            or TerminalGitCommit.objects.filter(run=run).exists() or SessionArchive.objects.filter(run=run).exists()
            or FinalizationPlan.objects.filter(run=run).exclude(receipt={}).exists())
    c.require(not used, 'run-replacement-already-started', 409)


def require_preflight_only(run, *, cancelled=False):
    from .run_lifecycle import guard
    from .session_git_cleanup import preview as private_git_preview
    from cab_platform.stage_reservations import current
    from cab_platform.ted_host import state as ted_state

    passage = current(run)
    states = (CANCELLED,) if cancelled else ('WORKING', 'FINALIZATION_PENDING')
    c.require(
        run.mode == 'direct' and run.state in states and not run.suspension
        and run.stage == passage.get('stage') == 1 and not passage.get('validated')
        and not passage.get('reservations', {}).get('write_paths')
        and ted_state(run).get('state') in (None, 'REFUSED')
        and not run.review and not run.mandate.get('native_frozen_at')
        and not run.mandate.get('legacy_snapshot_id'),
        'run-replacement-preflight-protected',
    )
    guard(run, allow_measurement=not cancelled)
    c.require(
        not run.operation_set.exists() and not run.finalization_evidence.exists()
        and not run.git_effects.exists() and not GitSessionIndex.objects.filter(initial_run=run).exists()
        and not GitDelivery.objects.filter(run=run).exists() and not Lease.objects.filter(run=run).exists()
        and not ResourceReservation.objects.filter(run=run).exists()
        and not GitFileReservation.objects.filter(stage_run=run).exists()
        and not TerminalGitCommit.objects.filter(run=run).exists()
        and not Workshop.objects.filter(run=run).exists()
        and not FinalizationPlan.objects.filter(run=run).exclude(receipt={}).exists()
        and (cancelled or not SessionArchive.objects.filter(run=run).exists()),
        'run-replacement-preflight-effects-protected',
    )
    private = private_git_preview(run)
    c.require(private['state'] == 'absent' or private['state'] == 'eligible'
              and private['tip'] == run.configuration.get('git_worktree', {}).get('base'),
              'run-replacement-preflight-worktree-protected')
    return private


def cancelled(run, successor, actor, request, *, preflight=False):
    c.require(run.pk != successor.pk and run.project_id == successor.project_id and run.actor_id == successor.actor_id
              and run.session_id == successor.session_id and run.change == successor.change
              and successor.mode == 'direct' and successor.created >= run.created, 'run-replacement-divergent', 409)
    previous = run.configuration.get('replacement')
    if run.state == CANCELLED:
        c.require(previous and previous['run_id'] == successor.run_id and previous['request_id'] == request,
                  'run-replacement-conflict', 409)
        return previous
    if preflight:
        from .measurements import end_if_open

        require_preflight_only(run)
        end_if_open(actor, run)
    else:
        require_unstarted(run)
    proof = {'run_id':successor.run_id,'project_id':successor.project_id,'request_id':request,
             'authority':actor.pk,'state':CANCELLED,'executed':False}
    run.configuration = {**run.configuration,'replacement':proof}
    run.state = CANCELLED
    run.suspension = ''
    run.save(update_fields=['state','suspension','configuration','updated'])
    SessionArchive.objects.create(run=run,actor=actor,request_id=request,evidence={'replacement':proof})
    c.event(run,'run-cancelled-before-start',proof)
    if preflight:
        successor.configuration = {**successor.configuration, PREFLIGHT_REPLACEMENT: {
            'predecessor_pk': run.pk, 'predecessor_id': run.run_id,
            'cancellation': proof, 'state': 'WAITING_DELIVERY',
        }}
        successor.save(update_fields=['configuration'])
    return proof


def preflight_predecessor(successor, pending):
    """Retrouve uniquement le prédécesseur dont l’annulation est attestée."""
    predecessor = Run.objects.select_for_update().filter(
        pk=pending['predecessor_pk'], run_id=pending['predecessor_id'],
        project_id=successor.project_id, actor_id=successor.actor_id,
        session_id=successor.session_id, coding_session_id=successor.coding_session_id,
        change=successor.change, mode='direct',
    ).first()
    c.require(predecessor is not None, 'run-replacement-predecessor-missing')
    proof = pending['cancellation']
    c.require(proof.get('run_id') == successor.run_id
              and proof.get('project_id') == successor.project_id
              and proof.get('state') == CANCELLED and proof.get('executed') is False
              and predecessor.configuration.get('replacement') == proof
              and Event.objects.filter(run=predecessor, kind='run-cancelled-before-start', data=proof).exists()
              and SessionArchive.objects.filter(run=predecessor, request_id=proof['request_id'],
                                                evidence={'replacement': proof}).exists(),
              'run-replacement-proof-divergent')
    return predecessor


def retire_replaced_preflight(successor):
    from cab_platform.preexisting_git import git_guard
    from cab_platform.resource_reservations import resource_guard
    from .run_lifecycle import require_closed_change, terminal_proof
    from .session_cleanup import delete, deletion_preview

    pending = successor.configuration.get(PREFLIGHT_REPLACEMENT, {})
    if pending.get('state') != 'WAITING_DELIVERY':
        return pending.get('receipt')
    with git_guard(), transaction.atomic():
        resource_guard()
        successor = Run.objects.select_for_update().get(pk=successor.pk)
        pending = successor.configuration.get(PREFLIGHT_REPLACEMENT, {})
        if pending.get('state') != 'WAITING_DELIVERY':
            return pending.get('receipt')
        c.require(successor.state == 'CLOSED' and not successor.suspension,
                  'run-replacement-not-delivered')
        closure = terminal_proof(successor)['receipt']
        c.require(closure.get('branch') == 'TERMINÉ' and closure.get('delivered') is True
                  and GitDelivery.objects.filter(run=successor, state='COMPLETED',
                      plan__source_revision=closure.get('source_revision')).exists(),
                  'run-replacement-not-delivered')
        require_closed_change(successor)
        predecessor = preflight_predecessor(successor, pending)
        key = f'AUTO-RETIRE-PREFLIGHT-{successor.pk}'
        scope = {'run_id': predecessor.run_id, 'project_id': successor.project_id}
        require_preflight_only(predecessor, cancelled=True)
        preview = deletion_preview(successor.actor, scope)
        c.require(preview['allowed_without_closure']
                  and preview.get('private_git', {}).get('state') in ('absent', 'eligible'),
                  'run-replacement-retirement-protected')
        receipt = delete(successor.actor, {**scope, 'request_id': key,
            'expected_deletion_digest': preview['deletion_digest'],
            'confirm_irreversible': True, 'confirm_without_closure': True, 'confirm_shared': True,
        })
        result = {**pending, 'state': 'REMOVED', 'receipt': receipt,
                  'successor_closure': closure['receipt_id']}
        successor.configuration = {**successor.configuration, PREFLIGHT_REPLACEMENT: result}
        successor.save(update_fields=['configuration'])
        c.event(successor, 'run-replaced-preflight-removed', result)
        return receipt


@transaction.atomic
def reconcile(actor, data):
    c.require(set(data)=={'project_id','run_id','replacement_run_id','request_id'},
              'run-replacement-fields-invalid',400)
    Actor.objects.select_for_update().get(pk=actor.pk)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.require(actor.role=='admin' or actor.pk==run.actor_id,'run-replacement-authority-required',403)
    successor=c.run_scope(actor,data['replacement_run_id'],data['project_id'],lock=True,owner=False)
    from .run_lifecycle import require_closed_change
    c.require(successor.state=='CLOSED' and not successor.suspension
              and GitDelivery.objects.filter(run=successor,state='COMPLETED').exists(),
              'run-replacement-not-delivered',409)
    require_closed_change(successor)
    return cancelled(run,successor,actor,c.identifier(data['request_id']))


def local_replacement_proof(run, successor):
    from .run_lifecycle import active_change, archive_state, guard, terminal_proof

    c.require(run.pk != successor.pk and run.mode == successor.mode == 'direct'
              and run.actor_id == successor.actor_id and run.project_id == successor.project_id
              and run.coding_session_id is not None and run.coding_session_id == successor.coding_session_id
              and run.session_id == successor.session_id and run.created < successor.created
              and run.mandate.get('native_source')
              and run.mandate.get('native_source') == successor.mandate.get('native_source'),
              'run-local-replacement-identity-divergent')
    native = run.mandate['native_source']
    c.require(isinstance(native, dict) and isinstance(native.get('source_file'), str)
              and bool(native['source_file'])
              and c.resolve_native(run.actor, run.project, run.session_id,
                               {'source_file': native['source_file']}, run=run) == native,
              'run-local-replacement-identity-divergent')
    protocol = run.configuration.get('stage_protocol', {})
    passage = protocol.get('current') or {}
    c.require(run.state == 'WORKING' and run.suspension == 'PAUSE'
              and run.cycle_steps == 12 and run.stage == passage.get('stage')
              and run.stage in (2, 3, 4, 5) and not run.review
              and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),
              'run-local-replacement-phase-protected')
    guard(run)
    c.require(not active_change(run).exists()
              and not any(step.get('reservations', {}).get('write_paths')
                          for step in protocol.get('active', {}).values())
              and not Event.objects.filter(run=run, kind='git-writes-finished').exists()
              and not run.operation_set.exists() and not run.git_effects.exists()
              and not run.finalization_evidence.exists()
              and not GitSessionIndex.objects.filter(initial_run=run).exists()
              and not GitFileReservation.objects.filter(stage_run=run, active=True).exists()
              and not ResourceReservation.objects.filter(run=run).exists()
              and not GitDelivery.objects.filter(run=run).exists()
              and not TerminalGitCommit.objects.filter(run=run).exists()
              and not Workshop.objects.filter(run=run).exists()
              and not SessionArchive.objects.filter(run=run).exists(),
              'run-local-replacement-effects-protected')
    criteria = run.mandate.get('criteria', [])
    paths = run.mandate.get('paths', [])
    successor_paths = successor.mandate.get('paths', [])
    c.require(criteria and set(criteria) <= set(successor.mandate.get('criteria', []))
              and paths and all(any(path == base or path.startswith(base + '/') for base in successor_paths)
                                for path in paths), 'run-local-replacement-scope-uncovered')
    c.require(successor.state == 'CLOSED', 'run-local-replacement-successor-not-closed')
    closure = terminal_proof(successor)['receipt']
    archive, _ = archive_state(successor)
    plan = FinalizationPlan.objects.filter(run=successor, phase='CLOSED').first()
    c.require(closure.get('kind') == 'policy' and closure.get('branch') == 'TERMINÉ'
              and closure.get('delivered') is False and plan is not None and plan.receipt == closure
              and plan.policy.get('nature') == 'development'
              and not any(rule['kind'] == 'publication' for rule in plan.policy.get('requirements', ()))
              and not GitDelivery.objects.filter(run=successor).exists(),
              'run-local-replacement-successor-unverified')
    checks = plan.policy.get('checks', [])
    covered = {criterion for check in checks for criterion in check['criteria']}
    qualified = {proof.get('rule_id') for proof in closure.get('proofs', [])}
    c.require(checks and set(criteria) <= covered
              and {check['id'] for check in checks} <= qualified,
              'run-local-replacement-successor-unverified')
    return {
        'run_id': successor.run_id, 'previous_run_id': run.run_id, 'project_id': run.project_id,
        'generation': run.generation, 'successor_generation': successor.generation,
        'state': CANCELLED, 'disposition': 'superseded-before-implementation',
        'stage': run.stage, 'closure_receipt': closure['receipt_id'], 'archive_path': archive,
        'framing_digest': run.mandate.get('framing_digest'),
        'successor_framing_digest': successor.mandate.get('framing_digest'),
        'stage_snapshot': c.digest(protocol), 'executed': False,
    }


@transaction.atomic
def reconcile_local(actor, data, *, apply=False):
    """Prendre acte d’un remplacement avant travaux, sans retirer le RUN ni son journal."""
    fields = {'project_id', 'run_id', 'replacement_run_id'}
    if apply:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(set(data) == fields, 'run-local-replacement-fields-invalid', 400)
    Actor.objects.select_for_update().get(pk=actor.pk)
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    c.require(actor.pk == run.actor_id or actor.role == 'admin', 'run-replacement-authority-required', 403)
    if apply:
        key = c.identifier(data['request_id'])
        authorization = data['authorization']
        c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
                  'run-local-replacement-authorization-required', 400)
        previous = Event.objects.filter(run=run, kind='run-superseded-before-implementation',
                                        data__request_id=key).first()
        if previous:
            c.require(previous.data['input_digest'] == c.digest(data), 'run-replacement-conflict', 409)
            return previous.data['receipt']
    successor = c.run_scope(actor, data['replacement_run_id'], data['project_id'], lock=True, owner=False)
    proof = local_replacement_proof(run, successor)
    digest = c.digest(proof)
    if not apply:
        return {'proof': proof, 'digest': digest, 'effects_issued': False}
    c.require(data['expected_digest'] == digest, 'run-local-replacement-preview-stale', 409)
    from cab_platform.logging import redact
    receipt = {**proof, 'request_id': key, 'authority': actor.pk, 'history_preserved': True}
    run.configuration = {**run.configuration, 'replacement': receipt}
    run.state = CANCELLED
    run.suspension = ''
    run.save(update_fields=['state', 'suspension', 'configuration', 'updated'])
    SessionArchive.objects.create(run=run, actor=actor, request_id=key, evidence={'replacement': receipt})
    c.event(run, 'run-superseded-before-implementation', {
        'request_id': key, 'input_digest': c.digest(data), 'authorization': redact(authorization.strip()),
        'receipt': receipt,
    })
    return receipt


@transaction.atomic
def link_recovery(actor, data):
    """Relie un blocage conservé à une reprise achevée sur preuves."""
    c.require(set(data) == {'project_id', 'run_id', 'recovery_run_id', 'request_id'},
              'run-recovery-fields-invalid', 400)
    request_id = c.identifier(data['request_id'])
    successor = c.run_scope(actor, data['recovery_run_id'], data['project_id'], lock=True, owner=False)
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    c.require(actor.role == 'admin' or run.actor_id == actor.pk, 'run-recovery-authority-required', 403)
    return _link_closed_recovery(run, successor, actor.pk, request_id)


def _link_closed_recovery(run, successor, authority, request_id, *, automatic=False):
    blocked = run.review.get('closure', {})
    c.require(run.state == 'BLOCKED' and blocked.get('branch') == 'BLOQUÉ',
              'run-recovery-not-blocked')
    c.require(not run.suspension and c.no_pending(run)
              and not Lease.objects.filter(run=run, state='HELD').exists(),
              'closure-effects-protected')
    c.require(run.pk != successor.pk and run.mode == successor.mode == 'direct'
              and run.actor_id == successor.actor_id and run.session_id == successor.session_id
              and run.change_record_id is not None and run.change_record_id == successor.change_record_id
              and successor.created > run.created, 'run-recovery-divergent')
    from .run_lifecycle import archive_state, terminal_proof
    c.require(successor.state == 'CLOSED', 'run-recovery-not-closed')
    closure = terminal_proof(successor)['receipt']
    c.require(closure.get('branch') == 'TERMINÉ' and closure.get('delivered') is True
              and GitDelivery.objects.filter(run=successor, state='COMPLETED',
                   plan__source_revision=closure.get('source_revision')).exists(),
              'run-recovery-not-delivered')
    archive, _ = archive_state(successor)
    link = {'run_id': successor.run_id, 'request_id': request_id,
            'closure_receipt': closure['receipt_id'], 'archive_path': archive,
            'blocked_receipt': blocked['receipt_id']}
    previous = run.configuration.get('closed_recovery')
    if previous:
        c.require(previous == link, 'run-recovery-link-conflict')
        return previous
    run.configuration = {**run.configuration, 'closed_recovery': link}
    run.save(update_fields=['configuration'])
    audit = {**link, 'authority': authority}
    if automatic:
        audit['origin'] = 'cab-closure'
    c.event(run, 'run-recovery-linked', audit)
    return link


@transaction.atomic
def link_recovery_on_close(successor: Run) -> dict | None:
    """Associe une reprise directe livrée à son seul blocage compatible."""
    if successor.mode != 'direct' or successor.state != 'CLOSED' or not successor.change_record_id:
        return None
    if successor.review.get('closure', {}).get('delivered') is not True:
        return None
    successor = Run.objects.select_for_update().get(pk=successor.pk)
    candidates = Run.objects.filter(
        project_id=successor.project_id, change_record_id=successor.change_record_id,
        session_id=successor.session_id, actor_id=successor.actor_id,
        mode='direct', state='BLOCKED', created__lt=successor.created,
        review__closure__branch='BLOQUÉ',
    )
    if candidates.filter(configuration__closed_recovery__run_id=successor.run_id).exists():
        return None
    unlinked = list(candidates.filter(configuration__closed_recovery__isnull=True)
                    .select_for_update().order_by('pk')[:2])
    if len(unlinked) != 1:
        return None
    from .models import Event
    blocked = unlinked[0]
    if not Event.objects.filter(run=blocked, kind='run-closed',
                                data=blocked.review['closure'], created__lte=successor.created).exists():
        return None
    return _link_closed_recovery(blocked, successor, successor.actor_id,
                                 'AUTO-RUN-RECOVERY-'+str(successor.pk), automatic=True)


def closed_recovery(run):
    link = run.configuration.get('closed_recovery')
    if link and Run.objects.filter(project_id=run.project_id, run_id=link['run_id'],
                                  state='CLOSED', review__closure__receipt_id=link['closure_receipt']).exists():
        return {'run_id': link['run_id'], 'closure_receipt': link['closure_receipt']}
    return None


def expired_write_recovery_plan(run):
    """Inspecte un ancien blocage avant une reprise administrative sur preuves."""
    from pathlib import Path
    from cab_platform.stage_reservations import current, enabled, expired_writes, expiry_only, write_snapshot
    from cab_platform.statistics_documents import read_source, sha
    from .models import Event, GitFileReservation
    from .run_lifecycle import active_change

    entry = current(run)
    review = run.review
    closure = review.get('closure', {})
    c.require(run.mode == 'direct' and run.state == 'BLOCKED' and not run.suspension
              and enabled(run) and entry.get('stage') == run.stage and set(review) == {'closure'}
              and closure.get('branch') == 'BLOQUÉ' and not run.configuration.get('closed_recovery')
              and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),
              'stage-write-recovery-run-protected')
    c.require(c.no_pending(run) and not Lease.objects.filter(run=run, state='HELD').exists()
              and not SessionArchive.objects.filter(run=run).exists()
              and not GitDelivery.objects.filter(run=run).exists()
              and not TerminalGitCommit.objects.filter(run=run).exists()
              and not MeasurementPeriod.objects.filter(run=run, ended__isnull=True).exists(),
              'stage-write-recovery-effects-protected')
    c.require(run.change_record_id and run.coding_session_id, 'stage-write-recovery-source-divergent')
    other = Run.objects.filter(change_record_id=run.change_record_id).exclude(pk=run.pk)
    c.require(not other.exclude(state__in=TERMINAL).exists()
              and not GitDelivery.objects.filter(run__in=other, state='COMPLETED', run__created__gte=run.created).exists(),
              'stage-write-recovery-successor-protected')
    audit = Event.objects.filter(run=run, kind='run-closed', data=closure).first()
    c.require(audit is not None, 'stage-write-recovery-receipt-missing')
    active = active_change(run)
    blocker = closure.get('blockers', {})
    from cab_platform.git_workspaces import source_root, view as worktree_view
    root = source_root(run)
    if closure.get('source'):
        workspace = worktree_view(run)
        c.require(closure['source'] == {'root': str(root), 'identity': workspace.get('identity')},
                  'stage-write-recovery-source-divergent')
    path = active/'BLOCKERS.md'
    c.require(active.is_dir() and blocker.get('path') == str(path.relative_to(root)),
              'stage-write-recovery-source-divergent')
    try:
        raw, _ = read_source(root, path, 1024*1024)
        dependencies = [line[2:] for line in raw.decode('utf-8').splitlines() if line.startswith('- ')]
    except (OSError, UnicodeError, ValueError) as error:
        raise c.Refused('stage-write-recovery-receipt-missing') from error
    c.require(sha(raw) == blocker.get('sha256') and expiry_only(dependencies),
              'stage-write-recovery-receipt-divergent')
    index = GitSessionIndex.objects.select_for_update().filter(
        change_id=run.change_record_id, session_id=run.coding_session_id,
    ).first()
    c.require(index is not None and index.state in ('PENDING','OPEN'),
              'stage-write-recovery-index-protected')
    paths = sorted(entry.get('reservations', {}).get('initial', {}))
    reservations = GitFileReservation.objects.filter(git_index=index, stage_run=run,
                                                      stage_attempt=entry['attempt'])
    c.require(paths and set(paths) <= set(reservations.filter(active=False).values_list('path', flat=True))
              and not GitFileReservation.objects.filter(project=run.project, path__in=paths, active=True).exists(),
              'stage-write-recovery-reservation-protected')
    proofs = {path: write_snapshot(run, index, path) for path in paths}
    previous = expired_writes(run, entry)
    c.require(all(proofs.get(path) == proof for path, proof in previous.items()),
              'stage-write-retry-divergent')
    result = {'project_id':run.project_id, 'run_id':run.run_id, 'session_id':run.session_id,
              'generation':run.generation, 'stage':entry['stage'], 'attempt':entry['attempt'],
              'closure_receipt':closure['receipt_id'], 'closure_event':audit.pk,
              'framing_digest':run.mandate['framing_digest'], 'proofs':proofs}
    return {**result, 'evidence_digest':c.digest(result)}


@transaction.atomic
def recover_expired_write(actor, data, *, resume=False):
    from cab_platform.resource_reservations import git_guard, resource_guard
    from cab_platform.stage_reservations import EXPIRED_WRITE, current, expired_writes
    from .models import Event

    c.require(actor.active and actor.role == 'admin' and actor.uid == 0,
              'stage-write-recovery-admin-required', 403)
    fields = {'project_id','run_id'}
    if resume:
        fields |= {'request_id','evidence_digest','authorization'}
    c.require(set(data) == fields, 'stage-write-recovery-fields-invalid', 400)
    git_guard()
    resource_guard()
    run = c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    if not resume:
        return expired_write_recovery_plan(run)
    request = c.identifier(data['request_id'])
    request_digest = c.digest(data)
    prior = Event.objects.filter(run=run, kind='stage-write-blockage-resumed', data__request_id=request).first()
    if prior:
        c.require(prior.data['request_digest'] == request_digest, 'stage-write-recovery-request-conflict')
        return prior.data['receipt']
    c.require(isinstance(data['authorization'], str) and 20 <= len(data['authorization'].strip()) <= 2000,
              'stage-write-recovery-authorization-required', 400)
    proof = expired_write_recovery_plan(run)
    c.require(proof['evidence_digest'] == data['evidence_digest'], 'stage-write-recovery-evidence-stale')
    previous = expired_writes(run, current(run))
    for path, snapshot in proof['proofs'].items():
        if path not in previous:
            c.event(run, EXPIRED_WRITE, {'attempt':proof['attempt'], 'origin':'legacy-admin-review', 'proof':snapshot})
    original = run.review['closure']
    run.configuration = {**run.configuration,'recovered_blocked_receipt':original['receipt_id']}
    run.configuration.pop('blocked_closure', None)
    run.review = {}
    run.state = 'WORKING'
    run.save(update_fields=['state','review','configuration','updated'])
    receipt = {'state':run.state,'run_id':run.run_id,'stage':run.stage,'attempt':proof['attempt'],
               'restart':True,'paths':sorted(proof['proofs']),'original_closure':original['receipt_id']}
    c.event(run,'stage-write-blockage-resumed',{'request_id':request,'request_digest':request_digest,
        'authority':actor.pk,'authorization':data['authorization'],'evidence':proof,
        'original_closure':original,'receipt':receipt})
    return receipt


RESTORED_TED = 'resume-restored-ted-run'
RESTORED_TED_RESUMED = 'restored-ted-run-resumed'


def restored_ted_run_plan(run):
    from cab_platform import ted_host
    from cab_platform.git_workspaces import view
    from cab_platform.publication_boundary import frozen
    from cab_platform.stage_reservations import current
    from .run_lifecycle import blocked_archive_proof, guard

    entry = current(run)
    c.require(run.mode == 'direct' and run.state == 'BLOCKED' and not run.suspension
              and run.stage in (6, 7, 8) and entry.get('stage') == run.stage
              and set(run.review) == {'closure'} and not run.configuration.get('closed_recovery')
              and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id')
              and not frozen(run), 'restored-ted-run-protected')
    guard(run)
    c.require(run.change_record_id and run.coding_session_id
              and not GitDelivery.objects.filter(run=run).exists()
              and not TerminalGitCommit.objects.filter(run=run).exists()
              and not SessionArchive.objects.filter(run=run).exists()
              and not run.git_effects.exists()
              and not GitFileReservation.objects.filter(git_index__change=run.change_record, active=True).exists(),
              'restored-ted-run-effects-protected')
    c.require(not Run.objects.filter(change_record_id=run.change_record_id).exclude(pk=run.pk)
              .exclude(state__in=TERMINAL).exists(), 'restored-ted-run-concurrent')
    workspace = view(run)
    c.require(workspace['state'] == 'PREPARED', 'restored-ted-run-worktree-unavailable')
    index = GitSessionIndex.objects.filter(change_id=run.change_record_id,
                                           session_id=run.coding_session_id).first()
    c.require(index is not None and index.state == 'PENDING' and index.base_head == workspace['base'],
              'restored-ted-run-index-protected')
    closure = blocked_archive_proof(run)['receipt']
    record = ted_host.state(run)
    c.require(ted_host.live_contract(run) and ted_host.selected(run)
              and record.get('profile') == ted_host.ted_web.PROFILE
              and record.get('state') == 'RESTORED', 'restored-ted-run-restoration-required')
    ted_host.restored_web_preflight(run, record)
    restored = Event.objects.filter(run=run, kind='ted-confirm_live_restore',
                                    data__digest=c.digest(record)).order_by('-pk').first()
    closed = Event.objects.filter(run=run, kind='run-closed', data=closure).first()
    c.require(restored is not None and closed is not None and restored.pk < closed.pk,
              'restored-ted-run-closure-divergent')
    failures = {}
    for operation in run.operation_set.filter(state='COMPLETED', created__lt=restored.created,
                                             request__phase='verification', request__kind='local',
                                             request__generation=run.generation,
                                             receipt__execution_environment='ted-host'):
        receipt = operation.receipt
        if (type(receipt.get('exit_code')) is int and receipt['exit_code'] != 0
                and receipt.get('dispatched') is True
                and operation.request.get('ted_environment')
                and operation.request['ted_environment'] == receipt.get('ted_environment')
                and operation.receipt_digest == c.digest(receipt)):
            failures[operation.request_id] = operation.receipt_digest
    c.require(bool(failures), 'restored-ted-run-failed-check-required')
    return {'run_id': run.run_id, 'session_id': run.session_id, 'generation': run.generation,
            'stage': run.stage, 'attempt': entry['attempt'], 'framing_digest': run.mandate['framing_digest'],
            'worktree': workspace['identity'], 'base': workspace['base'], 'index': index.pk,
            'source_revision': c.revision(run), 'restoration_event': restored.pk,
            'restoration_digest': c.digest(record), 'failed_checks': failures, 'closure': closure}


@transaction.atomic
def recover_restored_ted_run(actor, data, *, resume=False):
    from cab_platform.resource_reservations import git_guard, resource_guard

    c.require(actor.active and actor.role == 'admin' and actor.uid == 0,
              'restored-ted-run-admin-required', 403)
    fields = {'project_id', 'run_id'}
    if resume:
        fields |= {'request_id', 'evidence_digest', 'authorization'}
    c.require(set(data) == fields, 'restored-ted-run-fields-invalid', 400)
    git_guard()
    resource_guard()
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    if not resume:
        proof = restored_ted_run_plan(run)
        return {**proof, 'evidence_digest': c.digest(proof), 'effects_issued': False}

    key = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    prior = Event.objects.filter(run=run, kind=RESTORED_TED_RESUMED, data__request_id=key).first()
    if prior:
        c.require(prior.data['fingerprint'] == fingerprint, 'restored-ted-run-request-conflict')
        return prior.data['receipt']
    authorization = data['authorization']
    c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
              'restored-ted-run-authorization-required', 400)
    proof = restored_ted_run_plan(run)
    c.require(c.digest(proof) == data['evidence_digest'], 'restored-ted-run-preview-stale')
    closure = proof['closure']
    run.configuration = {**run.configuration, 'recovered_blocked_receipt': closure['receipt_id']}
    run.configuration.pop('blocked_closure', None)
    run.review = {}
    run.state = 'WORKING'
    run.save(update_fields=['state', 'review', 'configuration', 'updated'])
    result = {'state': run.state, 'run_id': run.run_id, 'session_id': run.session_id,
              'stage': 6, 'restart': run.stage == 6, 'original_closure': closure['receipt_id']}
    c.event(run, RESTORED_TED_RESUMED, {'request_id': key, 'fingerprint': fingerprint,
                                       'authority': actor.pk, 'authorization': authorization,
                                       'proof': proof, 'receipt': result})
    return result


WORKTREE_ACCESS = 'resume-worktree-verification-access'


def denied_worktree_paths(operations, source, paths):
    """Match failures only to known paths rematerialized by the worktree advance."""
    denied = set()
    for operation in operations:
        output = operation.receipt.get('output', '')
        if not operation.receipt.get('exit_code'):
            continue
        reported = {
            path for path in paths if any(
                any(boundary in line for boundary in (
                    f"'{source / path}'", f'"{source / path}"', f' {source / path} to check ',
                ))
                for line in output.splitlines() if 'EACCES' in line
            )
        }
        c.require(reported, 'worktree-verification-access-receipt-unrelated')
        denied.update(reported)
    c.require(denied, 'worktree-verification-access-failure-missing')
    return sorted(denied)


def verification_access_plan(run):
    from pathlib import Path
    from cab_platform.git_commit_remove import context
    from cab_platform.git_workspaces import view, source_project
    from cab_platform.publication_boundary import frozen
    from cab_platform.session_delivery import _git, _head
    from cab_platform.stage_protocol import keys_for
    from cab_platform.stage_reservations import current
    from cab_platform.statistics_documents import read_source, sha
    from .models import Operation

    entry = current(run)
    c.require(run.mode == 'direct' and run.state in ('WORKING', 'BLOCKED') and not run.suspension
              and run.stage and run.stage == entry.get('stage') and keys_for(run)[run.stage - 1] == 'verification'
              and not entry.get('validated') and entry.get('cab', {}).get('state') == 'ADMITTED'
              and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id')
              and not frozen(run) and not run.configuration.get('closed_recovery'),
              'worktree-verification-access-stage-protected')
    c.require(c.no_pending(run) and not Lease.objects.filter(run=run, state='HELD').exists()
              and not GitDelivery.objects.filter(run=run).exists()
              and not GitFileReservation.objects.filter(git_index__change=run.change_record, active=True).exists()
              and not TerminalGitCommit.objects.filter(run=run).exists()
              and not SessionArchive.objects.filter(run=run).exists(),
              'worktree-verification-access-effects-protected')
    c.require(not Run.objects.filter(change_record_id=run.change_record_id).exclude(pk=run.pk)
              .exclude(state__in=TERMINAL).exists(), 'worktree-verification-access-concurrent-run')
    workspace = view(run)
    c.require(workspace['state'] == 'PREPARED', 'worktree-verification-access-identity-required')
    source = source_project(run)
    root = Path(source.root)
    options, env = context(run.project)
    c.require(_head(source, options, env) == ('refs/heads/' + workspace['branch'], workspace['base']),
              'worktree-verification-access-head-divergent')
    advance = Event.objects.filter(run=run, kind='git-worktree-baseline-refreshed',
                                   data__target=workspace['base']).last()
    c.require(advance is not None, 'worktree-verification-access-advance-required')
    delta = _git(source, options, env, 'diff', '--name-only', '--diff-filter=AM', '-z',
                 advance.data['previous'], workspace['base'], '--')
    c.require(delta.returncode == 0, 'worktree-verification-access-tree-unavailable')
    changed = [path for path in delta.stdout.decode('utf-8', 'strict').split('\0') if path]
    source_revision = c.revision(run)
    requested = entry['cab'].get('operations', [])
    operations = list(Operation.objects.filter(run=run, pk__in=requested).order_by('pk'))
    failed = []
    c.require(operations and len(operations) == len(requested), 'worktree-verification-access-operation-missing')
    for operation in operations:
        receipt = operation.receipt or {}
        c.require(operation.state == 'COMPLETED' and operation.receipt_digest == c.digest(receipt)
                  and type(receipt.get('exit_code')) is int
                  and operation.request.get('kind') == 'local' and operation.request.get('phase') == 'verification'
                  and not operation.request.get('write_paths'), 'worktree-verification-access-operation-protected')
        if receipt['exit_code']:
            c.require(operation.source_revision == source_revision and operation.created >= advance.created
                      and receipt.get('execution_environment') == 'sandbox' and receipt.get('dispatched') is True,
                      'worktree-verification-access-proof-stale')
            failed.append(operation)
    workshop = Path('/tmp/cab') / run.project_id / '.cab-tests' / run.change / run.run_id
    paths = denied_worktree_paths(failed, workshop / 'sources', changed)
    files = {path: verification_access_file(run, root, path) for path in paths}
    closure = run.review.get('closure')
    if run.state == 'BLOCKED':
        c.require(set(run.review) == {'closure'} and closure.get('branch') == 'BLOQUÉ'
                  and closure.get('source') == {'root': str(root), 'identity': workspace['identity']}
                  and Event.objects.filter(run=run, kind='run-closed', data=closure).exists(),
                  'worktree-verification-access-closure-divergent')
        blocker = closure['blockers']
        report = c.safe_path(root, blocker['path'])
        raw, _ = read_source(root, report)
        c.require(sha(raw) == blocker['sha256']
                  and any(op.request_id.encode() in raw for op in failed),
                  'worktree-verification-access-blocker-divergent')
    else:
        c.require(not run.review, 'worktree-verification-access-review-protected')
    return {'attempt': entry['attempt'], 'stage': run.stage, 'source_revision': source_revision,
            'worktree': workspace['identity'], 'base': workspace['base'], 'advance_event': advance.pk,
            'files': files, 'failures': {op.request_id: op.receipt_digest for op in failed},
            'closure': closure}


def verification_access_file(run, root, relative, *, restore=False):
    from hashlib import file_digest
    import os
    from pathlib import Path
    import stat
    from cab_platform.git_workspaces import materialization_options
    from cab_platform.os_access import accessible

    path = c.safe_path(root, relative)
    reference = c.safe_path(Path(run.project.root), relative)
    reference_info = reference.lstat()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        info = os.fstat(stream.fileno())
        c.require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                  and (info.st_uid, info.st_gid) == (reference_info.st_uid, reference_info.st_gid)
                  and info.st_uid == run.project.owner_uid and stat.S_ISREG(reference_info.st_mode),
                  'worktree-verification-access-file-divergent')
        digest = file_digest(stream, 'sha256').hexdigest()
        if not accessible(path, run.actor.uid, os.R_OK):
            c.require(materialization_options(run.project, root, {})['umask'] == 0o007
                      and info.st_gid == root.parent.stat().st_gid
                      and reference_info.st_mode & stat.S_IRGRP and not info.st_mode & stat.S_IRGRP
                      and accessible(path.parent, run.actor.uid, os.X_OK)
                      and accessible(reference, run.actor.uid, os.R_OK),
                      'worktree-verification-access-permission-protected')
            with os.fdopen(os.open(reference, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as previous:
                c.require(file_digest(previous, 'sha256').hexdigest() == digest,
                          'worktree-verification-access-preimage-divergent')
            if restore:
                os.fchmod(stream.fileno(), stat.S_IMODE(info.st_mode) | stat.S_IRGRP)
        if restore:
            c.require(accessible(path, run.actor.uid, os.R_OK),
                      'worktree-verification-access-still-denied')
    return {'device': info.st_dev, 'inode': info.st_ino, 'uid': info.st_uid,
            'gid': info.st_gid, 'mode': stat.S_IMODE(info.st_mode) & ~stat.S_IRGRP, 'sha256': digest}


def resume_verification_access(run, proof, key):
    from cab_platform.git_workspaces import source_root
    from cab_platform.stage_protocol import _begin

    current_proof = verification_access_plan(run)
    c.require(all(proof[field] == value for field, value in current_proof.items()),
              'worktree-verification-access-proof-stale')
    root = source_root(run)
    for path, fingerprint in proof['files'].items():
        c.require(verification_access_file(run, root, path, restore=True) == fingerprint,
                  'worktree-verification-access-file-divergent')
    c.require(c.revision(run) == proof['source_revision'], 'worktree-verification-access-proof-stale')
    if run.state == 'BLOCKED':
        run.configuration = {**run.configuration, 'recovered_blocked_receipt': proof['closure']['receipt_id']}
        run.configuration.pop('blocked_closure', None)
        run.review = {}
        run.state = 'WORKING'
        run.save(update_fields=['state', 'review', 'configuration', 'updated'])
    result = _begin(run.actor, {
        'project_id': run.project_id, 'run_id': run.run_id, 'stage': proof['stage'], 'restart': True,
        'request_id': 'WORKTREE-ACCESS-' + c.digest(key),
        'text': 'Reprise de la qualification après vérification de l’accès au worktree.',
        'reservations': {'write_paths': [], 'resources': []},
    })
    return {'stage': proof['stage'], 'attempt': result['attempt'], 'previous_attempt': proof['attempt'],
            'state': 'WORKING', 'recovered_paths': sorted(proof['files']), 'cab': result['cab']}
