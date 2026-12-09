from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0080_codex_project_read_grant')]

    operations = [
        migrations.AddField(
            model_name='sessionprojection',
            name='worktree_tasks',
            field=models.JSONField(default=dict, db_default={}),
        ),
    ]
