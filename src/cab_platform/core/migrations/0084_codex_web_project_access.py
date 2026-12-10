from django.db import migrations, models
import django.db.models.deletion as deletion


def actor_reference(*, null=False, on_delete=deletion.PROTECT, related_name='+'):
    return models.ForeignKey(to='cab_core.actor', null=null, on_delete=on_delete, related_name=related_name)


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0083_session_stage_progress')]

    operations = [
        migrations.AddField('project', 'web_creator', actor_reference(null=True)),
        migrations.AddField('project', 'web_creator_verified_by', actor_reference(null=True)),
        migrations.AddField('project', 'web_creator_verified_at', models.DateTimeField(null=True)),
        migrations.AddField('project', 'web_creator_evidence', models.CharField(blank=True, default='', max_length=1000)),
        migrations.CreateModel(
            name='CodexWebAssociation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('web_account', actor_reference()),
                ('profile', actor_reference()),
                ('changed_by', actor_reference()),
                ('changed_at', models.DateTimeField(auto_now_add=True)),
                ('state', models.CharField(default='PENDING', max_length=12)),
                ('confirmation_digest', models.CharField(max_length=64, null=True, unique=True)),
                ('history', models.JSONField(default=list)),
                ('expires_at', models.DateTimeField(null=True)),
                ('confirmed_at', models.DateTimeField(null=True)),
            ],
            options={'constraints': [
                models.UniqueConstraint(fields=('web_account', 'profile'), name='codex_web_association_unique'),
            ]},
        ),
        migrations.CreateModel(
            name='CodexProjectReadRevocation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('account', models.ForeignKey(on_delete=deletion.CASCADE, to='cab_core.actor')),
                ('project', models.ForeignKey(on_delete=deletion.CASCADE, to='cab_core.project')),
                ('revoked_by', actor_reference()),
                ('revoked_at', models.DateTimeField(auto_now=True)),
            ],
            options={'constraints': [
                models.UniqueConstraint(fields=('account', 'project'), name='codex_project_read_revocation_unique'),
            ]},
        ),
        migrations.AddField(
            'codexprojectreadgrant', 'web_association',
            models.ForeignKey(null=True, on_delete=deletion.PROTECT, related_name='+', to='cab_core.codexwebassociation'),
        ),
    ]
