"""Reprises d'un RUN liées à un aperçu, sans nouvelle autorité implicite."""
from django.db import transaction

from .core import commands as c
from .core.models import Event, Operation


CONFIRM_JOURNAL = 'confirm-published-journal'
REFUSE_QUEUED = 'record-undispatched-refusal'
CONTINUE_FORGES = 'continue-unissued-forges'
RECONCILE_EXPIRED_WRITE = 'reconcile-expired-write'
REFRESH_SHARED_DELIVERY = 'refresh-shared-delivery'
RELEASE_CLOSED_INDEX = 'release-closed-session-index'
APPLIED = 'run-recovery-applied'


def undispatched_refusal(run, operation):
    if operation.state != 'WAITING' or operation.dispatched or operation.receipt:
        return None
    try:
        c.operation_reservations(run, operation.request)
    except c.Refused as error:
        if error.code in {'stage-reservation-required', 'reservation-expired'}:
            return error
    return None


def choices(run, operation=None):
    from .stage_protocol import KEY
    from .stage_reservations import expired_advance_proof, published_journal_proof

    current = run.configuration.get(KEY, {}).get('current') or {}
    if run.state == 'CLOSED' and operation is None:
        from .closed_index_recovery import checked_snapshot
        try:
            proof = checked_snapshot(run)
        except c.Refused:
            return []
        return [{'action': RELEASE_CLOSED_INDEX, **proof}]
    if run.state not in ('WORKING', 'FINALIZATION_PENDING') or run.suspension:
        return []
    offered = []
    if operation is None:
        try:
            proof = expired_advance_proof(run, current)
        except c.Refused:
            pass
        else:
            offered.append({'action': RECONCILE_EXPIRED_WRITE, **proof})
        from .shared_delivery_recovery import KEY, refresh
        if run.configuration.get(KEY):
            try:
                proof = refresh(run, current)
            except c.Refused:
                pass
            else:
                offered.append({'action': REFRESH_SHARED_DELIVERY, **proof})
    if (current.get('stage') == 11 and not current.get('validated')
            and published_journal_proof(run, current)):
        offered.append({'action': CONFIRM_JOURNAL, 'attempt': current['attempt'],
                        'changelog_sha256': current['changelog']['sha256'],
                        'publication': current['cab'].get('reference')})
    if current.get('stage') == 11 and not current.get('validated'):
        publication = forge_proof(run)
        if publication:
            offered.append({'action': CONTINUE_FORGES, 'attempt': current['attempt'], **publication})
    operations = [operation] if operation is not None else run.operation_set.filter(state='WAITING').order_by('pk')[:64]
    for row in operations:
        refusal = undispatched_refusal(run, row)
        if refusal:
            offered.append({'action': REFUSE_QUEUED, 'operation_request_id': row.request_id,
                            'input_digest': row.input_digest, 'source_revision': row.source_revision,
                            'reason': refusal.code})
    return offered


def forge_proof(run):
    from .core.models import GitDelivery, GitSessionEffect, Lease
    from .requested_effects import pending

    if (pending(run) or Lease.objects.filter(run=run, state='HELD', operation__isnull=False).exists()
            or run.operation_set.exclude(state__in=c.TERMINAL).exists()
            or GitSessionEffect.objects.filter(run=run, state__in=('INTENT','RUNNING','UNKNOWN')).exists()):
        return None
    deliveries = list(GitDelivery.objects.filter(run=run, state='PARTIAL').exclude(commit_oid='')[:2])
    if len(deliveries) != 1:
        return None
    delivery = deliveries[0]
    steps = list(delivery.steps.order_by('pk'))
    commit = next((step for step in steps if step.key == 'commit'), None)
    if commit is None or commit.state != 'COMPLETED' or commit.receipt.get('commit') != delivery.commit_oid:
        return None
    failed = []
    for step in steps:
        if step.key in ('version', 'version-projection', 'commit'):
            continue
        if step.key.startswith('forge:'):
            if step.state == 'FAILED' and set(step.receipt) == {'error'}:
                failed.append({'key': step.key, 'receipt': step.receipt})
            elif step.state == 'COMPLETED' and step.receipt.get('verified'):
                continue
            elif step.state == 'PENDING' and not step.receipt:
                continue
            else:
                return None
        elif step.state != 'PENDING' or step.receipt:
            return None
    if not failed or c.revision(run) != delivery.plan.get('source_revision'):
        return None
    return {'delivery_id': delivery.pk, 'commit': delivery.commit_oid, 'tag_oid': delivery.tag_oid,
            'delivery_plan': c.digest(delivery.plan), 'unissued': failed}


def continue_forges(run, proof, key):
    import os
    from .connector_process import identity
    from .core.models import GitDelivery
    from .session_delivery import _continue_after_commit
    from .stage_substeps import phase
    import threading

    delivery = GitDelivery.objects.select_for_update().get(pk=proof['delivery_id'], run=run)
    c.require(forge_proof(run) == {name: proof[name] for name in
              ('delivery_id', 'commit', 'tag_oid', 'delivery_plan', 'unissued')},
              'run-recovery-preview-stale')
    executor = identity(os.getpid())
    c.require(executor is not None, 'session-delivery-worker-unavailable')
    for item in proof['unissued']:
        step = delivery.steps.select_for_update().get(key=item['key'], state='FAILED')
        c.require(step.receipt == item['receipt'], 'run-recovery-preview-stale')
        step.state = 'PENDING'
        step.receipt = {}
        step.save(update_fields=['state','receipt','updated'])
    reference = 'recovery-forges-' + c.digest(key)[:32]
    phase(run, 'publication', reference, 'RUNNING',
          {'delivery_id': delivery.pk, 'prior': delivery.plan.get('publication_ref')})
    delivery.plan = {**delivery.plan, 'publication_ref': reference}
    delivery.executor = executor
    delivery.state = 'RUNNING'
    delivery.save(update_fields=['plan','executor','state','updated'])
    commit_step = delivery.steps.get(key='commit')
    receipt = {**commit_step.receipt, 'commit': delivery.commit_oid, 'tag_oid': delivery.tag_oid or None}
    transaction.on_commit(lambda: threading.Thread(
        target=_continue_after_commit, args=(delivery.pk, receipt), daemon=True,
        name='cab-forge-recovery',
    ).start(), robust=True)
    return {'delivery': delivery.pk, 'state': 'ADMITTED', 'commit': delivery.commit_oid}


def preview(run, data, operation=None):
    if data['recovery'] == RECONCILE_EXPIRED_WRITE:
        from .stage_reservations import current, expired_advance_proof

        offered = [{'action': RECONCILE_EXPIRED_WRITE, **expired_advance_proof(run, current(run))}]
    elif data['recovery'] == REFRESH_SHARED_DELIVERY:
        from .shared_delivery_recovery import refresh
        from .stage_reservations import current

        offered = [{'action': REFRESH_SHARED_DELIVERY, **refresh(run, current(run))}]
    elif data['recovery'] == RELEASE_CLOSED_INDEX:
        from .closed_index_recovery import checked_snapshot

        offered = [{'action': RELEASE_CLOSED_INDEX, **checked_snapshot(run)}]
    else:
        offered = [item for item in choices(run, operation)
                   if item['action'] == data['recovery']
                   and item.get('operation_request_id') == data.get('operation_request_id')]
    c.require(len(offered) == 1, 'run-recovery-not-admissible')
    proof = {**offered[0], 'project_id': run.project_id, 'run_id': run.run_id,
             'generation': run.generation, 'session_id': run.session_id, 'actor': run.actor_id,
             'framing_digest': run.mandate['framing_digest']}
    return {'proof': proof, 'digest': c.digest(proof), 'effects_issued': False}


def publication_next_actions(run):
    from .core.models import GitDelivery
    from .stage_protocol import KEY

    step = run.configuration.get(KEY, {}).get('current', {})
    if step.get('stage') != 11 or step.get('validated'):
        return []
    cab = step.get('cab', {})
    receipt = cab.get('before_effect_reconciliation')
    if receipt and cab.get('state') == 'FAILED':
        return [{'action':'reopen-publication-stage' if receipt['resume_stage'] == 11 else 'return-to-stage',
                 'stage':receipt['resume_stage'], 'restart':receipt['resume_stage'] == 11,
                 'delivery_id':receipt['delivery_id'], 'receipt':receipt['request_id']}]
    item = GitDelivery.objects.filter(run=run, version=cab.get('version'), state='UNKNOWN').first()
    if item is None:
        return []
    if not item.commit_oid and not item.tag_oid:
        return [{'action':'inspect-unstarted-delivery', 'delivery_id':item.pk, 'stage':11,
                 'command':'session.delivery.policy', 'method':'inspect_unstarted_delivery',
                 'authority':'local-administrator'}]
    return [{'action':'inspect-existing-publication-receipts','delivery_id':item.pk,
             'stage':11,'commit':item.commit_oid}]


def command(actor, action, data):
    from .stage_protocol import authority

    fields = {'project_id', 'run_id'}
    offered = fields | {'recovery'}
    if data.get('recovery') == REFUSE_QUEUED:
        offered.add('operation_request_id')
    allowed = {'inspect': fields, 'preview': offered, 'status': fields | {'request_id'},
               'apply': offered | {'request_id', 'digest'}}
    c.require(action in allowed and set(data) == allowed[action], 'run-recovery-fields-invalid', 400)
    run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False)
    c.require(actor.pk == run.actor_id or authority(actor, run), 'run-recovery-authority-required', 403)
    if action == 'inspect':
        return {'actions': choices(run), 'next_actions': publication_next_actions(run),
                'effects_issued': False}
    if action == 'preview':
        return preview(run, data)
    if action == 'status':
        receipt = Event.objects.filter(run=run, kind=APPLIED,
                                       data__request_id=c.identifier(data['request_id'])).first()
        c.require(receipt is not None, 'run-recovery-receipt-not-found', 404)
        return receipt.data['receipt']
    if data['recovery'] in (CONFIRM_JOURNAL, CONTINUE_FORGES, RECONCILE_EXPIRED_WRITE, REFRESH_SHARED_DELIVERY, RELEASE_CLOSED_INDEX):
        from .preexisting_git import git_guard
        with git_guard():
            return apply(actor, data)
    return apply(actor, data)


@transaction.atomic
def apply(actor, data):
    from .stage_protocol import _validate, authority

    key = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    operation = None
    if data['recovery'] == REFUSE_QUEUED:
        operation = Operation.objects.select_for_update().filter(
            run__project_id=data['project_id'], run__run_id=data['run_id'],
            request_id=c.identifier(data['operation_request_id']),
        ).first()
        c.require(operation is not None, 'run-recovery-operation-not-found', 404)
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    c.require(authority(actor, run) if operation is None else actor.pk == run.actor_id,
              'run-recovery-authority-required', 403)
    prior = Event.objects.filter(run=run, kind=APPLIED, data__request_id=key).first()
    if prior:
        c.require(prior.data['fingerprint'] == fingerprint, 'run-recovery-request-conflict')
        return prior.data['receipt']
    plan = preview(run, data, operation)
    c.require(plan['digest'] == data['digest'], 'run-recovery-preview-stale')
    if operation is not None:
        refusal = undispatched_refusal(run, operation)
        c.require(refusal is not None, 'run-recovery-preview-stale')
        c.refuse_before_dispatch(operation, refusal)
        outcome = {'operation_state': operation.state, 'operation_receipt': operation.receipt_digest}
    elif data['recovery'] == CONTINUE_FORGES:
        outcome = continue_forges(run, plan['proof'], key)
    elif data['recovery'] == RELEASE_CLOSED_INDEX:
        from .closed_index_recovery import release
        outcome = release(run, plan['proof'], key)
    elif data['recovery'] in (RECONCILE_EXPIRED_WRITE, REFRESH_SHARED_DELIVERY):
        shared = plan['proof'].get('shared_delivery')
        if shared:
            from .shared_delivery_recovery import KEY
            from .version_skill import preserve, rule

            c.require(rule(run)['mode'] == 'preserve' and preserve(run) == shared['version'],
                      'stage-write-recovery-shared-delivery-unverified')
            run.configuration = {**run.configuration, KEY: shared}
            run.save(update_fields=['configuration', 'updated'])
        if data['recovery'] == REFRESH_SHARED_DELIVERY:
            outcome = {'state': 'RETRY_ALLOWED', 'stage': 10, 'restart': True, 'effects_issued': False}
        else:
            outcome = {'state': 'RETRY_ALLOWED', 'stage': plan['proof']['resume_stage'],
                       'restart': plan['proof']['resume_stage'] == plan['proof']['previous_stage'],
                       'effects_issued': False}
    else:
        outcome = _validate(actor, {
            'project_id': run.project_id, 'run_id': run.run_id,
            'attempt': plan['proof']['attempt'], 'request_id': 'RECOVERY-' + c.digest(key),
            'text': 'Publication confirmée sur le reçu et les empreintes du journal.',
        })
        c.require(outcome['validated'], 'run-recovery-stage-not-validated', details=outcome)
    receipt = {'request_id': key, 'action': data['recovery'], 'proof_digest': plan['digest'],
               'result': outcome, 'replay': False}
    c.event(run, APPLIED, {'request_id': key, 'fingerprint': fingerprint,
                           'proof': plan['proof'], 'receipt': receipt})
    return receipt
