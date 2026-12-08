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



def _journal_contains(previous, current):
    from .publication_changelog import parse

    before, after = parse(previous), parse(current)
    headings = {tuple(heading) for heading, _ in after if heading}
    entries = {(stamp, name, tuple(notes)) for _, changes in after for stamp, name, notes in changes}
    return all((not heading or tuple(heading) in headings)
               and all((stamp, name, tuple(notes)) in entries for stamp, name, notes in changes)
               for heading, changes in before)


def _expired_snapshot(run, version_receipt, action):
    from hashlib import sha256
    from pathlib import Path
    from .core.models import GitFileReservation, GitSessionIndex, Lease
    from .core.run_lifecycle import archive_state
    from .git_commit_remove import context
    from .publication_changelog import PATH
    from .session_delivery import _git, _head
    from .stage_reservations import EXPIRED_WRITE, current

    c.working(run)
    entry = current(run)
    c.require(entry.get('stage') == 11 and not entry.get('validated')
              and entry.get('cab', {}).get('state') in ('CHANGELOG_WAITING', 'FAILED')
              and not run.review and c.no_pending(run)
              and not GitDelivery.objects.filter(run=run).exists()
              and not GitFileReservation.objects.filter(stage_run=run, active=True).exists()
              and not Lease.objects.filter(run=run, state='HELD').exists(),
              'publication-expiry-effects-protected')
    observations = Event.objects.filter(run=run, kind=EXPIRED_WRITE, data__attempt=entry['attempt'])
    c.require(set(observations.values_list('data__proof__path', flat=True)) == {PATH},
              'publication-expiry-proof-required')
    expiry = observations.latest('pk')
    initial = entry['reservations']['initial'].get(PATH)
    written = expiry.data['proof'].get('file')
    c.require(initial and written, 'publication-expiry-proof-required')
    delivery = GitDelivery.objects.filter(pk=version_receipt, project=run.project,
        state='COMPLETED', plan__scope='project', run__state='CLOSED').exclude(commit_oid='').first()
    c.require(delivery and delivery.run_id != run.pk, 'publication-expiry-delivery-unproven')
    closure = terminal_proof(delivery.run)['receipt']
    c.require(closure.get('delivered') is True
              and closure.get('source_revision') == delivery.plan.get('source_revision'),
              'publication-expiry-delivery-unproven')
    options, env = context(run.project)
    _, head = _head(run.project, options, env)
    c.require(_git(run.project, options, env, 'merge-base', '--is-ancestor', delivery.commit_oid,
                   head).returncode == 0, 'publication-expiry-head-divergent')
    root = Path(run.project.root)
    journal = c.safe_path(root, PATH).read_bytes()
    committed = _git(run.project, options, env, 'show', head + ':' + PATH)
    c.require(committed.returncode == 0 and committed.stdout == journal,
              'publication-expiry-changelog-dirty')
    if initial['sha256'] != written['sha256']:
        index = GitSessionIndex.objects.get(change_id=run.change_record_id, session_id=run.coding_session_id)
        c.require(index.state == 'OPEN', 'publication-expiry-index-unproven')
        previous = _git(run.project, options, {**env, 'GIT_INDEX_FILE': index.index_path}, 'show', ':' + PATH)
        c.require(previous.returncode == 0 and sha256(previous.stdout).hexdigest() == written['sha256']
                  and _journal_contains(previous.stdout, journal), 'publication-expiry-changelog-divergent')
    archive = None
    if action == 'stop':
        archive, _ = archive_state(run)
        for marker in ('proposal.md', 'tasks.md'):
            path = archive + '/' + marker
            recorded = _git(run.project, options, env, 'show', delivery.commit_oid + ':' + path)
            c.require(recorded.returncode == 0 and recorded.stdout == c.safe_path(root, path).read_bytes(),
                      'publication-expiry-archive-unproven')
    return {'run_id': run.run_id, 'attempt': entry['attempt'], 'action': action, 'archive': archive,
            'expiry_event': expiry.pk, 'head': head, 'changelog_sha256': sha256(journal).hexdigest(),
            'delivery_id': delivery.pk, 'delivery_run': delivery.run.run_id, 'commit': delivery.commit_oid,
            'closure_receipt': closure['receipt_id']}


def reconcile_expired(actor, data, *, apply):
    fields = {'project_id', 'run_id', 'delivery_id', 'action'}
    if apply:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(set(data) == fields and data['action'] in ('retry', 'stop')
              and type(data['delivery_id']) is int, 'publication-expiry-fields-invalid', 400)
    with git_guard(), transaction.atomic():
        run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False, lock=True)
        if apply:
            request = c.identifier(data['request_id'])
            authorization = data['authorization']
            c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
                      'publication-expiry-authorization-required', 400)
            prior = Event.objects.filter(run=run, kind='publication-expiry-reconciled', data__request_id=request).first()
            if prior:
                c.require(prior.data['fingerprint'] == c.digest(data), 'publication-expiry-request-conflict')
                return prior.data['receipt']
        facts = _expired_snapshot(run, data['delivery_id'], data['action'])
        digest = c.digest(facts)
        if not apply:
            return {**facts, 'preview_digest': digest}
        c.require(data['expected_digest'] == digest, 'publication-expiry-preview-stale')
        receipt = {**facts, 'request_id': request, 'state': 'RETRY_ALLOWED',
                   'preview_digest': digest}
        if data['action'] == 'stop':
            from .core.measurements import end_if_open
            from .stage_substeps import cancel_publication_attempt

            end_if_open(run.actor, run)
            cancel_publication_attempt(run, facts['attempt'])
            receipt.update(state='BLOCKED', branch='BLOQUÉ', stage=11, delivered=False,
                           kind='superseded-publication', receipt_id=request)
            run.state = 'BLOCKED'
            run.review = {**run.review, 'closure': receipt}
            run.save(update_fields=['state', 'review', 'updated'])
            c.event(run, 'run-closed', receipt)
        c.event(run, 'publication-expiry-reconciled', {'request_id': request, 'fingerprint': c.digest(data),
                 'attempt': facts['attempt'], 'expiry_event': facts['expiry_event'],
                 'authorization': authorization, 'authority': actor.pk, 'receipt': receipt})
        return receipt
