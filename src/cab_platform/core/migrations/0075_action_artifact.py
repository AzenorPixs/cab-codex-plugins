from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0074_action_catalog_counts')]

    operations = [
        migrations.CreateModel(
            name='ActionInstallation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('uid', models.PositiveBigIntegerField()),
                ('username', models.CharField(max_length=128)),
                ('home', models.CharField(max_length=1500)),
                ('target', models.CharField(blank=True, default='', max_length=64)),
                ('observed', models.JSONField(default=dict)),
                ('state', models.CharField(default='PENDING', max_length=16)),
                ('error', models.CharField(blank=True, default='', max_length=100)),
                ('updated', models.DateTimeField(auto_now=True)),
                ('action', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,
                                             related_name='installations', to='cab_core.catalogaction')),
            ],
            options={
                'db_table': 'action_installations',
                'constraints': [models.UniqueConstraint(fields=('action', 'uid'), name='action_installation_uid_unique')],
            },
        ),
    ]
