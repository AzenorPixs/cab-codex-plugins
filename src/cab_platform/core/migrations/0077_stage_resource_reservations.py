from django.db import migrations, models
from django.db.models import deletion


NOTICE_FUNCTION = """
CREATE OR REPLACE FUNCTION cab_reservation_released(owner bigint, origin text, origin_id bigint,
    label text) RETURNS void LANGUAGE sql AS $$
    INSERT INTO cab_core_event (project_id, run_id, kind, data, created)
    SELECT project_id, id, 'reservation-released',
           jsonb_build_object('source', origin, 'source_id', origin_id,
                              'description', label, 'delivery', 'PENDING'),
           clock_timestamp()
    FROM runs WHERE id = owner
    {filter};
$$;
"""


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0076_administration')]

    operations = [
        migrations.AddField(
            model_name='gitfilereservation', name='stage_run',
            field=models.ForeignKey(null=True, on_delete=deletion.SET_NULL, related_name='+', to='cab_core.run'),
        ),
        migrations.AddField(
            model_name='gitfilereservation', name='stage_attempt',
            field=models.PositiveIntegerField(null=True),
        ),
        migrations.AddField(
            model_name='lease', name='stage_attempt',
            field=models.PositiveIntegerField(null=True),
        ),
        migrations.RunSQL(
            NOTICE_FUNCTION.format(filter="AND current_setting('cab.stage_release', true) IS DISTINCT FROM 'on'"),
            NOTICE_FUNCTION.format(filter=''),
        ),
    ]
