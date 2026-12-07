from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0078_project_state')]
    operations = [
        migrations.AddField('project', 'docker_publication_count', models.PositiveIntegerField(null=True)),
        migrations.AddField('project', 'package_publication_count', models.PositiveIntegerField(null=True)),
        migrations.AddField('project', 'open_change_count', models.PositiveIntegerField(null=True)),
        migrations.AddField('project', 'archived_change_count', models.PositiveIntegerField(null=True)),
        migrations.AddField('project', 'project_state_facts', models.JSONField(default=dict)),
    ]
