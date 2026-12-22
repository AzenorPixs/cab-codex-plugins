from django.db import migrations, models


def seed_catalog(apps, schema_editor):
    package = apps.get_model('cab_core', 'FlatpakPackage')
    for application, name in (
        ('com.github.dail8859.NotepadNext', 'NotepadNext'),
        ('com.getpostman.Postman', 'Postman'),
    ):
        package.objects.using(schema_editor.connection.alias).get_or_create(
            application=application, defaults={'data': {'name': name}},
        )


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0096_github_packages')]
    operations = [
        migrations.CreateModel(
            name='FlatpakPackage',
            fields=[
                ('application', models.TextField(primary_key=True, serialize=False)),
                ('data', models.JSONField()),
            ],
            options={'db_table': 'devops_flatpak_packages'},
        ),
        migrations.RunPython(seed_catalog, migrations.RunPython.noop),
    ]
