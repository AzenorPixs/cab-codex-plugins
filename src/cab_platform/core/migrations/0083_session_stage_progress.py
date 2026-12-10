from django.db import migrations, models
from django.db.models import Exists, OuterRef


def backfill(apps, schema_editor):
    from cab_platform.session_pins import record_pin
    from cab_platform.session_stage_progress import incomplete, read_progress, save_progress

    Run = apps.get_model('cab_core', 'Run')
    SessionArchive = apps.get_model('cab_core', 'SessionArchive')
    SessionProjection = apps.get_model('cab_core', 'SessionProjection')
    SessionPinProjection = apps.get_model('cab_core', 'SessionPinProjection')
    CodingSession = apps.get_model('cab_core', 'CodingSession')
    Passage = apps.get_model('cab_core', 'ChangeStageIteration')
    Event = apps.get_model('cab_core', 'Event')

    runs = Run.objects.annotate(archived=Exists(SessionArchive.objects.filter(run_id=OuterRef('pk'))))
    for run in runs.order_by('pk').iterator(chunk_size=200):
        progress = read_progress(run, Passage, Event)
        save_progress(run, progress, CodingSession)
        SessionProjection.objects.filter(binding_id=run.pk).update(stage_progress=progress)
        if run.archived and incomplete(progress):
            record_pin(run, run.actor_id, True, projection_model=SessionPinProjection)


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0082_session_pins')]

    operations = [
        migrations.AddField(
            model_name='codingsession', name='stage_progress',
            field=models.JSONField(default=dict, db_default={}),
        ),
        migrations.AddField(
            model_name='sessionprojection', name='stage_progress',
            field=models.JSONField(default=dict, db_default={}),
        ),
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
