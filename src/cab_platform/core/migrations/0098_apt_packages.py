import hashlib

from django.db import migrations, models


def seed_apt(apps, schema_editor):
    model = apps.get_model('cab_core', 'AptCatalog')
    repo = hashlib.sha256(b'https://persistent.oaistatic.com/codex-app-prod/linux/deb stable').hexdigest()[:24]
    model.objects.using(schema_editor.connection.alias).get_or_create(
        name='system', defaults={'data': {'packages': {
            'chatgpt': {'name': 'Codex', 'repository': repo, 'links': {}},
        }}},
    )


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0097_flatpak_packages')]
    operations = [
        migrations.CreateModel(
            name='AptCatalog',
            fields=[('name', models.TextField(primary_key=True, serialize=False)), ('data', models.JSONField())],
            options={'db_table': 'devops_apt_catalog'},
        ),
        migrations.RunPython(seed_apt, migrations.RunPython.noop),
    ]
