from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0095_devops')]
    operations = [
        migrations.CreateModel(
            name='GithubPackage',
            fields=[
                ('repository', models.TextField(primary_key=True, serialize=False)),
                ('data', models.JSONField(null=True)),
            ],
            options={'db_table': 'devops_github_packages'},
        ),
    ]
