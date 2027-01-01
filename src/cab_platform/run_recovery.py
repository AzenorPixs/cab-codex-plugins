"""Reprises d'un RUN liées à un aperçu, sans nouvelle autorité implicite."""
from django.db import transaction

from .core import commands as c
from .core.models import Event, Operation
from .core.run_closure import (
    TED_PROBE_CLOSURE, TED_PROBE_COMPLETION, close_ted_probe, complete_ted_probe_cycle,
    ted_probe_closure_preview, ted_probe_completion_preview,
)
from .core.run_replacement import WORKTREE_ACCESS, resume_verification_access, verification_access_plan
from .postcommit_delivery_recovery import FINAL_RETIREMENT
from .git_workspaces import SOURCE_PROJECTION
from . import local_browser_recovery, probe_task_archive


CONFIRM_JOURNAL = 'confirm-published-journal'
REFUSE_QUEUED = 'record-undispatched-refusal'
CONTINUE_FORGES = 'continue-unissued-forges'
RECONCILE_EXPIRED_WRITE = 'reconcile-expired-write'
REFRESH_SHARED_DELIVERY = 'refresh-shared-delivery'
RELEASE_CLOSED_INDEX = 'release-closed-session-index'
APPLIED = 'run-recovery-applied'
PREVIEW_CICDF = 'reconcile-cicdf-candidate'
CANDIDATE_REFUSALS = {
    'session-delivery-full-index-conflict', 'session-delivery-full-effect-protected',
    'session-delivery-head-changed', 'session-delivery-index-changed',
    'session-delivery-full-source-changed',
}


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
        offered = []
        try:
            offered.append(ted_probe_completion_preview(run))
        except c.Refused:
            pass
        try:
            offered.append(probe_task_archive.task_preview(run))
        except c.Refused:
            pass
        try:
            offered.append({'action': RELEASE_CLOSED_INDEX, **checked_snapshot(run)})
        except c.Refused:
            pass
        return offered
    offered = []
    if operation is None:
        try:
            proof = verification_access_plan(run)
        except (c.Refused, OSError, ValueError):
            pass
        else:
            offered.append({'action': WORKTREE_ACCESS, **proof})
    if run.state not in ('WORKING', 'FINALIZATION_PENDING') or run.suspension:
        return offered
    if operation is None:
        try:
            proof = ted_probe_closure_preview(run)
        except c.Refused:
            pass
        else:
            offered.append(proof)
        try:
            proof = expired_advance_proof(run, current)
        except c.Refused:
            pass
        else:
            offered.append({'action': RECONCILE_EXPIRED_WRITE, **proof})
        browser_proof = local_browser_recovery.preview(run, current)
        if browser_proof is not None:
            offered.append(browser_proof)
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
        if publication_refusal(current):
            offered.append({'action': PREVIEW_CICDF, 'attempt': current['attempt'],
                            'reference': current['cab']['reference']})
        from .postcommit_delivery_recovery import final_retirement_proof

        try:
            retirement = final_retirement_proof(run)
        except c.Refused:
            pass
        else:
            offered.append(retirement)
        publication = forge_proof(run)
        if publication:
            offered.append({'action': CONTINUE_FORGES, 'attempt': current['attempt'], **publication})
    if operation is None and current.get('stage') in (11, 12):
        from .git_workspaces import published_projection_proof
        try:
            projection = published_projection_proof(run)
        except c.Refused:
            pass
        else:
            offered.append(projection)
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


def publication_refusal(step):
    cab = step.get('cab', {})
    return (step.get('stage') == 11 and not step.get('validated')
            and cab.get('scope') == 'project' and cab.get('state') == 'FAILED'
            and cab.get('execution_finished') and cab.get('error') in CANDIDATE_REFUSALS)


def reconciliation_next_action(conflicts, reason=None):
    if reason == 'session-delivery-full-effect-protected':
        return 'wait-project-effects'
    if reason and reason != 'session-delivery-full-index-conflict':
        return 'inspect-candidate-readiness'
    if not conflicts:
        return 'reopen-cleanup' if reason is None else 'inspect-candidate-readiness'
    if all(item['reason'] == 'qualified-base-changed' for item in conflicts):
        return 'preview-worktree-reconciliation'
    if all(item['reason'] == 'requalify' for item in conflicts):
        return 'requalify-candidate'
    if all(item['reason'] == 'projection-required' for item in conflicts):
        return 'review-shared-projection'
    return 'review-candidate-conflicts'


def candidate_conflict_proof(run):
    from .core.models import GitDelivery, GitSessionIndex
    from .delivery_scope import capture_full
    from .git_commit_remove import context
    from .session_delivery import _git, _gitdir, _head, _index_digest
    from .stage_reservations import current

    step = current(run)
    c.require(publication_refusal(step) and c.no_pending(run),
              'run-recovery-candidate-protected')
    cab = step['cab']
    c.require(not GitDelivery.objects.filter(run=run, version=cab['version']).exists(),
              'run-recovery-candidate-delivery-exists')
    index = GitSessionIndex.objects.filter(
        change_id=run.change_record_id, session_id=run.coding_session_id, state='OPEN',
    ).first()
    c.require(index is not None, 'session-delivery-index-invalid')
    project = run.project
    options, env = context(project)
    branch, head = _head(project, options, env)
    index_digest = _index_digest(index.index_path, project.owner_uid)
    revision = c.revision(run)
    reason, conflicts, tree = None, [], None
    try:
        candidate = capture_full(project, index, options, env, head, _gitdir(project, options, env))
    except c.Refused as error:
        c.require(error.code in CANDIDATE_REFUSALS, error.code, error.status, details=error.details)
        reason = error.code
        conflicts = (error.details or {}).get('conflicts', [])
    else:
        tree = candidate['tree']
    c.require(_head(project, options, env) == (branch, head)
              and _index_digest(index.index_path, project.owner_uid) == index_digest
              and c.revision(run) == revision, 'run-recovery-preview-stale')
    return {'action': PREVIEW_CICDF, 'attempt': step['attempt'], 'reference': cab['reference'],
            'version': cab['version'], 'branch': branch, 'head': head,
            'index_sha256': index_digest, 'source_revision': revision, 'candidate_tree': tree,
            'reason': reason, 'conflicts': conflicts,
            'next_action': reconciliation_next_action(conflicts, reason)}


def candidate_diffs(run, conflicts):
    from pathlib import Path
    from .delivery_scope import MERGE_LIMIT
    from .git_commit_remove import context
    from .logging import redact
    from .session_delivery import _git

    result = []
    options, env = context(run.project)
    for conflict in conflicts[:12]:
        path = conflict.get('path')
        if not path or not any(path == base or path.startswith(base + '/') for base in run.mandate['paths']):
            continue
        try:
            c.safe_path(Path(run.project.root), path, exists=False)
        except c.Refused:
            continue
        if conflict['reason'] == 'requalify':
            pairs = [('proposed', conflict.get('qualified'), conflict.get('proposed'))]
        elif conflict['reason'] == 'projection-required':
            pairs = [('proposed', conflict.get('shared'), conflict.get('proposed'))]
        else:
            pairs = [(side, conflict.get('base'), conflict.get(side)) for side in ('qualified', 'shared')]
        for side, before, after in pairs:
            if not before or not after:
                continue
            sizes = [_git(run.project, options, env, 'cat-file', '-s', entry[1])
                     for entry in (before, after)]
            if any(size.returncode or not size.stdout.strip().isdigit()
                   or int(size.stdout) > MERGE_LIMIT for size in sizes):
                continue
            diff = _git(run.project, options, env, 'diff', '--no-ext-diff', '--no-textconv',
                        '--no-color', before[1], after[1])
            if not diff.returncode:
                result.append({'path': path, 'side': side, 'truncated': len(diff.stdout) > 6000,
                               'diff': redact(diff.stdout[:6000].decode('utf-8', 'replace'))})
    return result


def candidate_continuation(run, proof):
    action = proof['next_action']
    if action == 'reopen-cleanup':
        return {'state': 'RETRY_ALLOWED', 'stage': 10, 'restart': False}
    if action == 'preview-worktree-reconciliation':
        return {'state': 'RECONCILIATION_REQUIRED', 'stage': 6, 'command': 'run.worktree.reconcile_preview'}
    if action == 'requalify-candidate':
        paths = sorted(item['path'] for item in proof['conflicts'])
        writable = all(any(path == base or path.startswith(base + '/') for base in run.mandate['paths'])
                       for path in paths)
        if writable and 'CHANGELOG.md' not in paths:
            return {'state': 'REQUALIFICATION_REQUIRED', 'stage': 6, 'write_paths': paths,
                    'resume_stage': 11}
    review = {'review-candidate-conflicts', 'review-shared-projection', 'requalify-candidate'}
    return {'state': 'REVIEW_REQUIRED' if action in review else 'WAITING', 'next_action': action}


def preview(run, data, operation=None):
    if data['recovery'] == TED_PROBE_CLOSURE:
        offered = [ted_probe_closure_preview(run)]
    elif data['recovery'] == TED_PROBE_COMPLETION:
        offered = [ted_probe_completion_preview(run)]
    elif data['recovery'] == probe_task_archive.ACTION:
        offered = [probe_task_archive.task_preview(run)]
    elif data['recovery'] == WORKTREE_ACCESS:
        offered = [{'action': WORKTREE_ACCESS, **verification_access_plan(run)}]
    elif data['recovery'] == SOURCE_PROJECTION:
        from .git_workspaces import published_projection_proof
        offered = [published_projection_proof(run)]
    elif data['recovery'] == PREVIEW_CICDF:
        offered = [candidate_conflict_proof(run)]
    elif data['recovery'] == RECONCILE_EXPIRED_WRITE:
        from .stage_reservations import current, expired_advance_proof

        offered = [{'action': RECONCILE_EXPIRED_WRITE,
                    **expired_advance_proof(run, current(run), resolutions=data.get('resolutions'))}]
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
    from .undispatched_delivery_recovery import missing_preparation_failure

    item = GitDelivery.objects.filter(run=run, version=cab.get('version'), state__in=('UNKNOWN', 'FAILED')).first()
    if (item is not None and item.state == 'FAILED'
            and (item.plan.get('before_effect_reconciliation') or not missing_preparation_failure(item))):
        item = None
    if item is None:
        if publication_refusal(step):
            diagnostic = cab.get('candidate_refusal', {})
            return [{'action': PREVIEW_CICDF, 'stage': 11, 'attempt': step['attempt'],
                     'reference': cab['reference'], 'reason': cab['error'], **diagnostic}]
        if cab.get('state') in ('QUEUED', 'DISPATCHING', 'UNKNOWN'):
            return [{'action': 'inspect-publication-admission' if cab.get('state') == 'UNKNOWN' else 'wait-publication',
                     'stage': 11, 'reference': cab.get('reference'), 'state': cab['state']}]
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
    if data.get('recovery') == RECONCILE_EXPIRED_WRITE and 'resolutions' in data:
        offered.add('resolutions')
    allowed = {'inspect': fields, 'preview': offered, 'status': fields | {'request_id'},
               'apply': offered | {'request_id', 'digest'}}
    c.require(action in allowed and set(data) == allowed[action], 'run-recovery-fields-invalid', 400)
    run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False)
    c.require(actor.pk == run.actor_id or authority(actor, run), 'run-recovery-authority-required', 403)
    if action == 'inspect':
        actions = choices(run)
        retirement = [{key: item[key] for key in ('action', 'attempt', 'delivery_id', 'operation')}
                      for item in actions if item['action'] == FINAL_RETIREMENT]
        projection = [{'action': item['action'], 'delivery_id': item['delivery_id'],
                       'projection': item['projection']} for item in actions if item['action'] == SOURCE_PROJECTION]
        restored = []
        if run.state == 'BLOCKED':
            from .core.run_replacement import RESTORED_TED, restored_ted_run_plan
            try:
                restored_ted_run_plan(run)
            except (c.Refused, OSError, ValueError):
                pass
            else:
                restored = [{'action': RESTORED_TED, 'stage': 6, 'authority': 'local-administrator',
                             'command': 'run.inspect_restored_ted_recovery'}]
        return {'actions': actions, 'next_actions': projection or retirement or restored or publication_next_actions(run),
                'effects_issued': False}
    if action == 'preview':
        if data['recovery'] == PREVIEW_CICDF:
            from .preexisting_git import git_guard
            with git_guard():
                result = preview(run, data)
                return {**result, 'diffs': candidate_diffs(run, result['proof']['conflicts'])}
        return preview(run, data)
    if action == 'status':
        receipt = Event.objects.filter(run=run, kind=APPLIED,
                                       data__request_id=c.identifier(data['request_id'])).first()
        c.require(receipt is not None, 'run-recovery-receipt-not-found', 404)
        return receipt.data['receipt']
    if data['recovery'] in (CONFIRM_JOURNAL, CONTINUE_FORGES, RECONCILE_EXPIRED_WRITE, REFRESH_SHARED_DELIVERY, RELEASE_CLOSED_INDEX, PREVIEW_CICDF, FINAL_RETIREMENT, SOURCE_PROJECTION, WORKTREE_ACCESS, probe_task_archive.ACTION):
        from .preexisting_git import git_guard
        with git_guard():
            return apply(actor, data)
    return apply(actor, data)


@transaction.atomic
def apply(actor, data):
    from .stage_protocol import _validate, authority

    key = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    if data['recovery'] in (WORKTREE_ACCESS, TED_PROBE_CLOSURE, TED_PROBE_COMPLETION, probe_task_archive.ACTION):
        from .resource_reservations import resource_guard
        resource_guard()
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
    elif data['recovery'] == WORKTREE_ACCESS:
        outcome = resume_verification_access(run, plan['proof'], key)
    elif data['recovery'] == TED_PROBE_CLOSURE:
        c.require(actor.pk == run.actor_id, 'run-recovery-authority-required', 403)
        outcome = close_ted_probe(run, plan['proof'], key)
    elif data['recovery'] == TED_PROBE_COMPLETION:
        c.require(actor.pk == run.actor_id, 'run-recovery-authority-required', 403)
        outcome = complete_ted_probe_cycle(run, plan['proof'], key)
    elif data['recovery'] == probe_task_archive.ACTION:
        c.require(actor.pk == run.actor_id, 'run-recovery-authority-required', 403)
        outcome = probe_task_archive.execute(run, plan['proof'], key)
    elif data['recovery'] == local_browser_recovery.ACTION:
        outcome = local_browser_recovery.apply(run, plan['proof'], key)
    elif data['recovery'] == SOURCE_PROJECTION:
        from .git_workspaces import resume_published_projection
        outcome = resume_published_projection(run, plan['proof'], key)
    elif data['recovery'] == PREVIEW_CICDF:
        outcome = candidate_continuation(run, plan['proof'])
    elif data['recovery'] == FINAL_RETIREMENT:
        from .postcommit_delivery_recovery import resume_final_retirement

        outcome = resume_final_retirement(run, plan['proof'], key)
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
