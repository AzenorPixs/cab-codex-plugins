from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0068_session_cycle_totals')]

    operations = [
        migrations.AddField(
            model_name='runcycleiteration', name='total_cost',
            field=models.TextField(null=True),
        ),
    ]
