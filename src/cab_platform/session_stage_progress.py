"""Progression des étapes attestées, par RUN de codage."""

from django.db import transaction

from .change_stage_metrics import _restore_stage_passages, keys_for, labels_for
from .core.models import ChangeStageIteration, Event
from .core.run_closure import TED_PROBE_COMPLETED

BOUNDARY_EVENTS = ('review-requested', 'review-decided', 'closure-started',
                   'finalization-started', 'run-closed', TED_PROBE_COMPLETED)
STARTED = 'stage-agent-started'
VALIDATED = 'stage-agent-validated'
UNFINISHED_REASONS = frozenset({
    'BLOCKED', 'BLOCKING', 'CANCELLED_BEFORE_START', 'CLOSURE_INVALID',
    'PAUSE', 'STOP', 'agent-return', 'stage-returned',
})


def _validated_without_action(skipped, events, active):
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
    without_action = set()
    for number, (attempt, state) in starts.items():
        if (number, attempt) not in validations:
            continue
        final = active.get(str(number))
        if final is not None:
            if final.get('attempt') != attempt or final.get('validated') is not True:
                continue
            state = final['cab']['state']
        if state == 'NOT_REQUIRED':
            without_action.add(number)
    return without_action


def _ted_probe_progress(run, events, keys, labels):
    if run.state != 'CLOSED':
        return None
    receipt = next((event['data'] for event in events if event['kind'] == TED_PROBE_COMPLETED), None)
    if receipt is None:
        return None
    dispositions = receipt['proof']['dispositions']
    if tuple(item['key'] for item in dispositions) != keys:
        return None
    return {
        'total': len(keys),
        'completed': len(keys),
        'last_stage': labels['closure'],
        'validated_without_action': [item['stage'] for item in dispositions if item['status'] == 'WAIVED'],
        'ted_probe_cycle': {'receipt_id': receipt['receipt_id'], 'dispositions': dispositions},
    }


def build_progress(run, passages, events, *, reconcile_dispensations=True):
    keys = keys_for(run)
    labels = labels_for(run)
    events = tuple(events)
    if probe_progress := _ted_probe_progress(run, events, keys, labels):
        return probe_progress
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

    skipped_numbers = {number for number, key in enumerate(keys, 1) if key in skipped}
    protocol = run.configuration.get('stage_protocol', {})
    active = protocol.get('active', {}) if reconcile_dispensations else {}
    without_action = _validated_without_action(skipped_numbers, events, active)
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

    current = protocol.get('current', {})
    if run.stage and current.get('stage') == run.stage and run.state not in ('CLOSED', 'CLOSURE_INVALID'):
        # Le début agent précède parfois le passage asynchrone de Publication.
        last_stage = keys[run.stage - 1]
        observed_start = True

    completed.update(keys[number - 1] for number in without_action)

    return {
        **({'validated_without_action': sorted(without_action)} if without_action else {}),
        'completed': len(completed) if observed_start else None,
        'total': len(keys),
        'last_stage': labels.get(last_stage, last_stage),
    }


def read_progress(run, Passage, Event, *, include_no_action=True, reconcile_dispensations=True):
    passages = Passage.objects.filter(
        run_id=run.pk, parent__isnull=True, stage__key__in=keys_for(run),
    ).order_by('started_at', 'pk').values_list(
        'stage__key', 'started_at', 'ended_at', 'state', 'end_reason',
    )
    kinds = (*BOUNDARY_EVENTS, STARTED, VALIDATED) if include_no_action else BOUNDARY_EVENTS
    events = Event.objects.filter(run_id=run.pk, kind__in=kinds).order_by(
        'created', 'pk',
    ).values('id', 'kind', 'created', 'data')
    return build_progress(run, passages, events,
                          reconcile_dispensations=include_no_action and reconcile_dispensations)


def save_progress(run, progress, CodingSession):
    if run.coding_session_id is None:
        return
    with transaction.atomic():
        session = CodingSession.objects.select_for_update().only('stage_progress').get(pk=run.coding_session_id)
        if session.stage_progress.get(run.run_id) != progress:
            session.stage_progress = {**session.stage_progress, run.run_id: progress}
            session.save(update_fields=['stage_progress'])


def refresh_progress(run):
    # La progression est projetée par RUN. Écrire aussi sur la session native
    # inverserait l’ordre des verrous utilisé par la collecte statistique.
    return read_progress(run, ChangeStageIteration, Event)


def incomplete(progress):
    return progress.get('completed') is not None and progress['completed'] < progress['total']


def unvalidated_stages(active, events, total):
    """Les deux reçus doivent désigner la tentative encore retenue."""
    starts, validations = set(), set()
    for event in events:
        result = event['data'].get('result', {})
        step = (result.get('stage'), result.get('attempt'))
        if event['kind'] == STARTED:
            starts.add(step)
        elif event['kind'] == VALIDATED and result.get('validated') is True:
            validations.add(step)
    missing = []
    for number in range(1, total + 1):
        stage = active.get(str(number), {})
        version = (number, stage.get('attempt'))
        if stage.get('validated') is not True or version not in starts or version not in validations:
            missing.append(number)
    return missing


def require_complete_archive(run):
    from .core import commands as c
    from .stage_protocol import enabled

    if run.mode == 'service' or run.cycle_steps != 12 or not enabled(run):
        return
    missing = outstanding_validations(run)
    c.require(not missing, 'session-archive-stage-validation-incomplete', details={'stages': missing})


def outstanding_validations(run):
    events = Event.objects.filter(run=run, kind__in=(STARTED, VALIDATED)).values('kind', 'data')
    return unvalidated_stages(run.configuration['stage_protocol']['active'], events, run.cycle_steps)
