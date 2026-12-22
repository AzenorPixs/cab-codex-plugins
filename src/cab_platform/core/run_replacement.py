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
        predecessor = Run.objects.select_for_update().filter(
            pk=pending['predecessor_pk'], run_id=pending['predecessor_id'],
            project_id=successor.project_id, actor_id=successor.actor_id,
            session_id=successor.session_id, coding_session_id=successor.coding_session_id,
            change=successor.change, mode='direct',
        ).first()
        key = f'AUTO-RETIRE-PREFLIGHT-{successor.pk}'
        scope = {'run_id': pending['predecessor_id'], 'project_id': successor.project_id}
        c.require(predecessor is not None, 'run-replacement-predecessor-missing')
        proof = pending['cancellation']
        c.require(proof['run_id'] == successor.run_id
                  and predecessor.configuration.get('replacement') == proof
                  and Event.objects.filter(run=predecessor, kind='run-cancelled-before-start', data=proof).exists()
                  and SessionArchive.objects.filter(run=predecessor, request_id=proof['request_id'],
                                                    evidence={'replacement': proof}).exists(),
                  'run-replacement-proof-divergent')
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
