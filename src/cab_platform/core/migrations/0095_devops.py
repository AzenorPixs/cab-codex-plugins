from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0094_live_project_templates')]
    operations = [
        migrations.CreateModel(
            name='DevOpsInventory',
            fields=[
                ('category', models.TextField(primary_key=True, serialize=False)),
                ('source', models.TextField(null=True)),
                ('inventory', models.JSONField(null=True)),
                ('collected_at', models.DateTimeField(null=True)),
                ('attempted_at', models.DateTimeField(null=True)),
                ('unavailable', models.BooleanField(null=True)),
            ],
            options={'db_table': 'devops'},
        ),
    ]
