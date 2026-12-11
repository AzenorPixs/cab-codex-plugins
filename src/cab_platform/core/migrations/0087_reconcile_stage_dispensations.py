from django.db import migrations
from django.db.models import Exists, OuterRef, Q


def refresh(apps, *, reconcile_dispensations):
    from cab_platform.session_stage_progress import read_progress, save_progress

    Run = apps.get_model('cab_core', 'Run')
    SessionProjection = apps.get_model('cab_core', 'SessionProjection')
    CodingSession = apps.get_model('cab_core', 'CodingSession')
    Passage = apps.get_model('cab_core', 'ChangeStageIteration')
    Event = apps.get_model('cab_core', 'Event')

    skipped = Passage.objects.filter(run_id=OuterRef('pk'), parent__isnull=True, state='SKIPPED')
    runs = Run.objects.filter(Q(configuration__archive_revalidation=True) | Q(Exists(skipped)))
    for run in runs.order_by('pk').iterator(chunk_size=200):
        progress = read_progress(run, Passage, Event, reconcile_dispensations=reconcile_dispensations)
        save_progress(run, progress, CodingSession)
        SessionProjection.objects.filter(binding_id=run.pk).exclude(stage_progress=progress).update(
            stage_progress=progress,
        )


def forward(apps, schema_editor):
    refresh(apps, reconcile_dispensations=True)


def reverse(apps, schema_editor):
    refresh(apps, reconcile_dispensations=False)


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0086_credit_no_action_stages')]
    operations = [migrations.RunPython(forward, reverse)]
