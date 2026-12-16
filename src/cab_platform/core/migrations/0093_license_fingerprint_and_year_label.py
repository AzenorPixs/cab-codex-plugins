from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0093_project_default_license')]
    operations = [
        migrations.AddField(
            model_name='license',
            name='content_sha256',
            field=models.CharField(max_length=64, null=True),
        ),
        migrations.AddField(
            model_name='license',
            name='year_label',
            field=models.TextField(null=True),
        ),
    ]
