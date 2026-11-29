from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0067_cycle_live_costs')]

    operations = [
        migrations.AddField(
            model_name='codingsession', name='cycle_totals',
            field=models.JSONField(default=dict, db_default={}),
        ),
        migrations.AddField(
            model_name='sessionprojection', name='cycle_totals',
            field=models.JSONField(default=dict, db_default={}),
        ),
    ]
