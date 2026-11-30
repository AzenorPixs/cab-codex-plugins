from django.db import migrations, models


def backfill_versions(apps, schema_editor):
    from cab_platform.action_version import markdown_version

    actions = apps.get_model('cab_core', 'CatalogAction').objects.using(schema_editor.connection.alias)
    rows = list(actions.select_related('markdown'))
    for row in rows:
        row.version = markdown_version(row.markdown.content)
    actions.bulk_update(rows, ['version'])


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0071_action_catalog')]

    operations = [
        migrations.AddField(
            model_name='catalogaction',
            name='version',
            field=models.CharField(blank=True, default='', max_length=80),
        ),
        migrations.RunPython(backfill_versions, migrations.RunPython.noop),
    ]
