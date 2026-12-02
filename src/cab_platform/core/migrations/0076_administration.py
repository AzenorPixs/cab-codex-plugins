from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0075_action_artifact')]

    operations = [
        migrations.CreateModel(
            name='Administration',
            fields=[
                ('key', models.CharField(max_length=64, primary_key=True, serialize=False)),
                ('settings', models.JSONField()),
                ('revision', models.CharField(max_length=64)),
            ],
            options={'db_table': 'administration'},
        ),
    ]
