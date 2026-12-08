"""Réconcilier la chronologie de Publication sans modifier les reçus."""
from datetime import datetime

from django.db import transaction

from .change_stage_metrics import finish_iteration, save_cycle_summary, summarize
from .core import commands as c
from .core.models import ChangeStageIteration, Event, GitDelivery
from .core.run_lifecycle import terminal_proof
from .preexisting_git import git_guard


def _snapshot(run):
    c.require(run.state == 'CLOSED', 'publication-history-run-not-closed')
    proof = terminal_proof(run)
    c.require(proof['kind'] == 'normal' and proof['receipt'].get('delivered') is True,
              'publication-history-closure-unproven')
    publication = run.configuration.get('stage_protocol', {}).get('active', {}).get('11', {})
    c.require(publication.get('validated') is True, 'publication-history-validation-unproven')
    attempt = publication['attempt']
    reference = f'publication-stage-{attempt}'
    delivery = GitDelivery.objects.filter(run=run, state='COMPLETED', plan__publication_ref=reference).first()
    c.require(delivery is not None and publication['cab'].get('delivery_id', delivery.pk) == delivery.pk,
              'publication-history-delivery-unproven')
    steps = list(delivery.steps.order_by('pk').values('key', 'state'))
    c.require(steps and all(step['state'] == 'COMPLETED' for step in steps),
              'publication-history-delivery-unproven')
    events = list(Event.objects.filter(run=run, kind='stage-agent-started', data__result__stage=11)
                  .order_by('pk'))
    known = {event.data['result']['attempt']: event for event in events}
    c.require(attempt in known, 'publication-history-attempt-unproven')
    parents = {row.reference: row for row in ChangeStageIteration.objects.select_for_update()
               .filter(run=run, stage__key='publication', parent__isnull=True, asynchronous=True)}
    target = parents.get(c.digest([run.pk, 'phase', reference]))
    c.require(target is not None and target.state == 'COMPLETED' and target.ended_at is not None,
              'publication-history-attempt-unproven')
    children = list(ChangeStageIteration.objects.select_for_update().filter(
        run=run, parent_id__in=[parent.pk for parent in parents.values()]).select_related('stage'))
    operation_refs = {c.digest([run.pk, f"delivery:{delivery.pk}:{step['key']}:{delivery.plan.get('recovery_intent', 'initial')}"])
                      for step in steps}
    moves, cancellations = [], []
    for before, after in zip(events, events[1:]):
        previous = before.data['result']
        old_reference = f"publication-stage-{previous['attempt']}"
        if previous.get('cab', {}).get('state') != 'CHANGELOG_WAITING':
            continue
        old = parents.get(c.digest([run.pk, 'phase', old_reference]))
        if old is None:
            continue
        c.require(not GitDelivery.objects.filter(run=run, plan__publication_ref=old_reference).exists(),
                  'publication-history-attempt-has-delivery')
        for child in children:
            if child.parent_id != old.pk:
                continue
            if child.reference in operation_refs:
                c.require(child.state == 'COMPLETED' and child.ended_at is not None
                          and child.started_at >= target.started_at,
                          'publication-history-step-divergent')
                moves.append({'id': child.pk, 'from': old.pk, 'to': target.pk})
            elif child.ended_at is None:
                changelog = c.digest([run.pk, 'observed-action', f"changelog:{previous['attempt']}"])
                c.require(child.reference == changelog and child.state == 'RUNNING',
                          'publication-history-step-divergent')
                cancellations.append({'id': child.pk, 'successor_event': after.pk, 'at': after.created.isoformat()})
        if old.ended_at is None:
            c.require(old.state == 'RUNNING', 'publication-history-attempt-unproven')
            cancellations.append({'id': old.pk, 'successor_event': after.pk, 'at': after.created.isoformat()})
    facts = {'run_id': run.run_id, 'delivery_id': delivery.pk, 'publication_ref': reference,
             'closure_digest': c.digest(proof['receipt']), 'moves': moves, 'cancellations': cancellations}
    return facts, target


def command(actor, data, *, apply):
    fields = {'project_id', 'run_id'}
    if apply:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(set(data) == fields, 'publication-history-fields-invalid', 400)
    with git_guard(), transaction.atomic():
        run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False, lock=True)
        if apply:
            request = c.identifier(data['request_id'])
            authorization = data['authorization']
            c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
                      'publication-history-authorization-required', 400)
            prior = Event.objects.filter(run=run, kind='publication-history-reconciled', data__request_id=request).first()
            if prior:
                c.require(prior.data['fingerprint'] == c.digest(data), 'publication-history-request-conflict')
                return prior.data['receipt']
        facts, target = _snapshot(run)
        digest = c.digest(facts)
        if not apply:
            return {**facts, 'preview_digest': digest}
        c.require(data['expected_digest'] == digest, 'publication-history-preview-stale')
        for move in facts['moves']:
            ChangeStageIteration.objects.filter(run=run, pk=move['id'], parent_id=move['from']).update(
                parent=target, cycle_id=target.cycle_id)
        for item in facts['cancellations']:
            row = ChangeStageIteration.objects.get(run=run, pk=item['id'])
            finish_iteration(row, datetime.fromisoformat(item['at']), 'agent-return', 'CANCELLED')
        if facts['moves'] or facts['cancellations']:
            projection = {'cycles': {}, 'passes': {}}
            summarize(run.change_record, run, projection=projection, local_only=True)
            for cycle in run.cycle_iterations.filter(pk__in=projection['cycles']):
                cycle.time_projection = projection['cycles'][cycle.pk]
                cycle.save(update_fields=['time_projection'])
            save_cycle_summary(run)
        receipt = {'state': 'COMPLETED', 'request_id': request, 'preview_digest': digest,
                   'delivery_id': facts['delivery_id'], 'moves': len(facts['moves']),
                   'cancellations': len(facts['cancellations'])}
        c.event(run, 'publication-history-reconciled', {'request_id': request, 'fingerprint': c.digest(data),
                'authorization': authorization, 'authority': actor.pk, 'receipt': receipt, 'facts': facts})
        return receipt
