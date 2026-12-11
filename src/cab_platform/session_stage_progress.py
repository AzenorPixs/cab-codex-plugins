"""Progression des étapes attestées, par RUN de codage."""

from django.db import transaction

from .change_stage_metrics import _restore_stage_passages, keys_for, labels_for
from .core.models import ChangeStageIteration, CodingSession, Event

BOUNDARY_EVENTS = ('review-requested', 'review-decided', 'closure-started',
                   'finalization-started', 'run-closed')
STARTED = 'stage-agent-started'
VALIDATED = 'stage-agent-validated'
UNFINISHED_REASONS = frozenset({
    'BLOCKED', 'BLOCKING', 'CANCELLED_BEFORE_START', 'CLOSURE_INVALID',
    'PAUSE', 'STOP', 'agent-return', 'stage-returned',
})


def _validated_without_action(skipped, events):
    starts = {}
    validations = set()
    for event in events:
        kind = event['kind']
        if kind not in (STARTED, VALIDATED):
            continue
        result = event['data']['result']
        number = result['stage']
        if number not in skipped:
            continue
        attempt = result['attempt']
        if kind == STARTED:
            starts[number] = (attempt, result['cab']['state'])
        elif result['validated'] is True:
            validations.add((number, attempt))
    return sorted(
        number for number, (attempt, state) in starts.items()
        if state == 'NOT_REQUIRED' and (number, attempt) in validations
    )


def build_progress(run, passages, events):
    keys = keys_for(run)
    labels = labels_for(run)
    played = []
    skipped = set()
    completed = set()
    present = set()
    observed_start = False
    for key, start, end, state, reason in passages:
        present.add(key)
        if state == 'SKIPPED' and start is not None and end is not None:
            skipped.add(key)
        if (start is not None or key == 'closure' and end is not None) and state != 'SKIPPED':
            played.append((start or end, key))
            observed_start |= start is not None
        if (start is not None and end is not None and state == 'COMPLETED'
                and reason not in UNFINISHED_REASONS and (reason != 'CLOSED' or key == 'closure')):
            completed.add(key)

    events = tuple(events)
    skipped_numbers = {number for number, key in enumerate(keys, 1) if key in skipped}
    without_action = _validated_without_action(skipped_numbers, events)
    completed.update(keys[number - 1] for number in without_action)
    observed_start |= bool(without_action)

    latest, last_stage = max(played, default=(None, ''))
    for key, start, end in _restore_stage_passages(run, events, present):
        if key not in keys:
            continue
        if start is not None:
            observed_start = True
            if end is not None:
                completed.add(key)
        at = (start or end)['created']
        if latest is None or at >= latest:
            latest, last_stage = at, key

    current = run.configuration.get('stage_protocol', {}).get('current', {})
    if run.stage and current.get('stage') == run.stage and run.state not in ('CLOSED', 'CLOSURE_INVALID'):
        # Le début agent précède parfois le passage asynchrone de Publication.
        last_stage = keys[run.stage - 1]
        observed_start = True

    return {
        **({'validated_without_action': without_action} if without_action else {}),
        'completed': len(completed) if observed_start else None,
        'total': len(keys),
        'last_stage': labels.get(last_stage, last_stage),
    }


def read_progress(run, Passage, Event, *, include_no_action=True):
    passages = Passage.objects.filter(
        run_id=run.pk, parent__isnull=True, stage__key__in=keys_for(run),
    ).order_by('started_at', 'pk').values_list(
        'stage__key', 'started_at', 'ended_at', 'state', 'end_reason',
    )
    kinds = (*BOUNDARY_EVENTS, STARTED, VALIDATED) if include_no_action else BOUNDARY_EVENTS
    events = Event.objects.filter(run_id=run.pk, kind__in=kinds).order_by(
        'created', 'pk',
    ).values('id', 'kind', 'created', 'data')
    return build_progress(run, passages, events)


def save_progress(run, progress, CodingSession):
    if run.coding_session_id is None:
        return
    with transaction.atomic():
        session = CodingSession.objects.select_for_update().only('stage_progress').get(pk=run.coding_session_id)
        if session.stage_progress.get(run.run_id) != progress:
            session.stage_progress = {**session.stage_progress, run.run_id: progress}
            session.save(update_fields=['stage_progress'])


def refresh_progress(run):
    progress = read_progress(run, ChangeStageIteration, Event)
    save_progress(run, progress, CodingSession)
    return progress


def incomplete(progress):
    return progress.get('completed') is not None and progress['completed'] < progress['total']
