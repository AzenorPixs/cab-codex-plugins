from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0072_catalog_action_version')]

    operations = [
        migrations.AddField(
            model_name='catalogaction',
            name='status',
            field=models.CharField(choices=[('active', 'Actif'), ('inactive', 'Inactif'), ('Delete', 'Supprimé')],
                                   default='active', max_length=8),
        ),
        migrations.AddField(
            model_name='catalogaction',
            name='trash_path',
            field=models.CharField(blank=True, default='', max_length=1500),
        ),
        migrations.AlterField(
            model_name='catalogaction',
            name='markdown',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL,
                                    to='cab_core.actionmarkdown'),
        ),
    ]
