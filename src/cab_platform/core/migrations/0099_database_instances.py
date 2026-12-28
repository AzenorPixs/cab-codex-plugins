from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0098_apt_packages')]
    operations = [
        migrations.CreateModel(
            name='DatabaseInstance',
            fields=[('name', models.TextField(primary_key=True, serialize=False)), ('data', models.JSONField())],
            options={'db_table': 'devops_database_instances'},
        ),
    ]
