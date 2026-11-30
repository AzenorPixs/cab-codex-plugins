from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0070_stage_iteration_total_cost')]

    operations = [
        migrations.CreateModel(
            name='ActionMarkdown',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('type', models.CharField(max_length=8)),
                ('path', models.CharField(max_length=1500)),
                ('content', models.TextField()),
                ('sha256', models.CharField(max_length=64)),
                ('updated', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'action_markdown', 'constraints': [
                models.UniqueConstraint(fields=('type', 'path'), name='action_markdown_path_unique'),
            ]},
        ),
        migrations.CreateModel(
            name='CatalogAction',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('type', models.CharField(choices=[('prompt', 'Prompt'), ('mandat', 'Mandat')], max_length=8)),
                ('code', models.CharField(max_length=80)),
                ('label', models.CharField(max_length=300)),
                ('scope', models.CharField(blank=True, max_length=300)),
                ('mode', models.CharField(blank=True, max_length=20)),
                ('markdown', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='cab_core.actionmarkdown')),
            ],
            options={'db_table': 'actions', 'constraints': [
                models.UniqueConstraint(fields=('type', 'code'), name='action_catalog_code_unique'),
            ]},
        ),
    ]
