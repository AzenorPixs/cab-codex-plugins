from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0077_stage_resource_reservations')]
    operations = [
        migrations.AddField(
            model_name='project',
            name='project_state',
            field=models.CharField(max_length=32, blank=True, null=True),
        ),
    ]
