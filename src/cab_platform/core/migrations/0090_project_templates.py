from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0089_session_lot_codes')]
    operations = [
        migrations.CreateModel(
            name='ProjectTemplate',
            fields=[
                ('name', models.TextField(primary_key=True, serialize=False)),
                ('content', models.TextField()),
                ('publication_variables', models.JSONField()),
            ],
            options={'db_table': 'project_templates'},
        ),
    ]
