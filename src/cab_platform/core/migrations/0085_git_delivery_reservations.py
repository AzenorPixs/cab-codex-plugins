from django.db import migrations, models
import django.db.models.deletion


def preserve_legacy_deliveries(apps, schema_editor):
    delivery_model = apps.get_model('cab_core', 'GitDelivery')
    reservation_model = apps.get_model('cab_core', 'GitDeliveryReservation')
    database = schema_editor.connection.alias
    active = delivery_model.objects.using(database).filter(state__in=('PENDING', 'RUNNING', 'UNKNOWN', 'PARTIAL'))
    for delivery in active.iterator():
        reservation_model.objects.using(database).create(
            project_id=delivery.project_id,
            delivery_id=delivery.pk,
            step='legacy',
            resource='project',
            intent={'previous_state': delivery.state},
        )


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0084_codex_web_project_access')]

    operations = [
        migrations.CreateModel(
            name='GitDeliveryReservation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('step', models.CharField(max_length=100)),
                ('resource', models.CharField(max_length=255)),
                ('intent', models.JSONField(default=dict)),
                ('created', models.DateTimeField(auto_now_add=True)),
                ('released', models.DateTimeField(null=True)),
                ('delivery', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                               related_name='effect_reservations', to='cab_core.gitdelivery')),
                ('project', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='cab_core.project')),
            ],
            options={
                'db_table': 'git_delivery_reservations',
                'constraints': [
                    models.UniqueConstraint(fields=('project', 'resource'), condition=models.Q(released__isnull=True),
                                            name='git_delivery_resource_held_unique'),
                ],
            },
        ),
        migrations.RunPython(preserve_legacy_deliveries, migrations.RunPython.noop),
        migrations.AddField(
            model_name='gitdelivery', name='concurrent', field=models.BooleanField(db_default=False, default=False),
        ),
        migrations.AddConstraint(
            model_name='gitdelivery',
            constraint=models.UniqueConstraint(fields=('project',), condition=models.Q(
                concurrent=False, state__in=['PENDING', 'RUNNING', 'UNKNOWN', 'PARTIAL']),
                name='git_delivery_legacy_active_unique'),
        ),
        migrations.AddConstraint(
            model_name='gitdelivery',
            constraint=models.UniqueConstraint(fields=('project', 'version'), condition=models.Q(
                concurrent=True, state__in=['PENDING', 'RUNNING', 'UNKNOWN', 'PARTIAL']),
                name='git_delivery_active_candidate_unique'),
        ),
        migrations.RemoveConstraint(model_name='gitdelivery', name='git_delivery_active_project_unique'),
    ]
