from django.db import migrations
from django.db.models import Exists, OuterRef


def refresh(apps, *, include_no_action):
    from cab_platform.session_stage_progress import read_progress, save_progress

    Run = apps.get_model('cab_core', 'Run')
    SessionProjection = apps.get_model('cab_core', 'SessionProjection')
    CodingSession = apps.get_model('cab_core', 'CodingSession')
    Passage = apps.get_model('cab_core', 'ChangeStageIteration')
    Event = apps.get_model('cab_core', 'Event')

    runs = Run.objects.filter(Exists(Passage.objects.filter(
        run_id=OuterRef('pk'), parent__isnull=True, state='SKIPPED',
    )))
    if not include_no_action:
        runs = runs.filter(Exists(SessionProjection.objects.filter(
            binding_id=OuterRef('pk'), stage_progress__has_key='validated_without_action',
        )))
    for run in runs.order_by('pk').iterator(chunk_size=200):
        progress = read_progress(run, Passage, Event, include_no_action=include_no_action)
        if include_no_action and not progress.get('validated_without_action'):
            continue
        save_progress(run, progress, CodingSession)
        SessionProjection.objects.filter(binding_id=run.pk).update(stage_progress=progress)


def forward(apps, schema_editor):
    refresh(apps, include_no_action=True)


def reverse(apps, schema_editor):
    refresh(apps, include_no_action=False)


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0085_git_delivery_reservations')]
    operations = [migrations.RunPython(forward, reverse)]
