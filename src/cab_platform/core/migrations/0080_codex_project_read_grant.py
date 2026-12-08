import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0079_project_progression')]
    operations = [
        migrations.CreateModel(
            name='CodexProjectReadGrant',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created', models.DateTimeField(auto_now_add=True)),
                ('account', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='cab_core.actor')),
                ('granted_by', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='+', to='cab_core.actor')),
                ('project', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='codex_read_grants', to='cab_core.project')),
            ],
            options={
                'constraints': [
                    models.UniqueConstraint(fields=('account', 'project'), name='codex_project_read_grant_unique'),
                ],
            },
        ),
    ]
