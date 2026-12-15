from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0090_project_templates')]
    operations = [
        migrations.AddField(
            model_name='projecttemplate', name='catalogue', field=models.JSONField(null=True),
        ),
        migrations.CreateModel(
            name='ProjectTemplateCatalog',
            fields=[
                ('name', models.TextField(primary_key=True, serialize=False)),
                ('data', models.JSONField(null=True)),
            ],
            options={'db_table': 'project_template_catalog'},
        ),
    ]
