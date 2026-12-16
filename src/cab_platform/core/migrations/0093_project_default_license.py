import hashlib

from django.db import migrations


KEY = 'project-default-license'


def initialize_default_license(apps, schema_editor):
    administration = apps.get_model('cab_core', 'Administration')
    administration.objects.using(schema_editor.connection.alias).get_or_create(
        key=KEY,
        defaults={
            'settings': {'license': 'WTFPL'},
            'revision': hashlib.sha256(b'{"license":"WTFPL"}').hexdigest(),
        },
    )


def remove_default_license(apps, schema_editor):
    administration = apps.get_model('cab_core', 'Administration')
    administration.objects.using(schema_editor.connection.alias).filter(key=KEY).delete()


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0092_license_catalogue')]
    operations = [migrations.RunPython(initialize_default_license, remove_default_license)]
