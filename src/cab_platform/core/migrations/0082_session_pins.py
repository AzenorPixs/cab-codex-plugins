from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0081_sessionprojection_worktree_tasks')]

    operations = [
        migrations.AddField(
            model_name='run',
            name='pinned_by',
            field=models.JSONField(default=list, db_default=[]),
        ),
        migrations.CreateModel(
            name='SessionPinProjection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('project_id', models.CharField(max_length=64)),
                ('run_key', models.CharField(max_length=128)),
                ('actor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='cab_core.actor')),
                ('run', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='cab_core.run')),
            ],
            options={
                'db_table': 'session_pin_projection',
                'constraints': [
                    models.UniqueConstraint(fields=('actor', 'run'), name='cab_session_pin_identity'),
                ],
            },
        ),
        migrations.RunSQL(
            'ALTER TABLE session_pin_projection REPLICA IDENTITY FULL',
            'ALTER TABLE session_pin_projection REPLICA IDENTITY DEFAULT',
        ),
    ]
