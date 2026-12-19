from django.db import migrations, models
import django.db.models.deletion


def enable_projection(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("ALTER TABLE project_template_projection REPLICA IDENTITY FULL")
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='cab_electric'")
        if cursor.fetchone():
            cursor.execute("GRANT SELECT (project_id, data) ON project_template_projection TO cab_electric")
        cursor.execute("SELECT 1 FROM pg_publication WHERE pubname='electric_publication_default' AND NOT puballtables")
        if cursor.fetchone():
            cursor.execute("ALTER PUBLICATION electric_publication_default ADD TABLE project_template_projection")


class Migration(migrations.Migration):
    dependencies = [
        ('cab_core', '0093_license_fingerprint_and_year_label'),
        ('cab_core', '0093_project_default_license'),
    ]
    operations = [
        migrations.AddField('project', 'template_hashes', models.JSONField(default=dict)),
        migrations.CreateModel(
            name='ProjectTemplateProjection',
            fields=[
                ('project', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,
                                                primary_key=True, serialize=False, to='cab_core.project')),
                ('data', models.JSONField(default=dict)),
            ],
            options={'db_table': 'project_template_projection'},
        ),
        migrations.RunPython(enable_projection, migrations.RunPython.noop),
    ]
