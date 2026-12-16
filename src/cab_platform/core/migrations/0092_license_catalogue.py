from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0091_project_template_catalog')]
    operations = [
        migrations.CreateModel(
            name='License',
            fields=[
                ('name', models.TextField(primary_key=True, serialize=False)),
                ('category', models.TextField(null=True)),
                ('version', models.TextField(null=True)),
                ('year', models.IntegerField(null=True)),
                ('word_count', models.IntegerField(null=True)),
                ('token_count', models.IntegerField(null=True)),
                ('site_url', models.TextField(null=True)),
                ('site_kind', models.TextField(null=True)),
                ('source_revision', models.TextField(null=True)),
            ],
            options={'db_table': 'licence'},
        ),
    ]
