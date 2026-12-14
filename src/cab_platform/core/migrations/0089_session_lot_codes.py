from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0088_change_pins')]
    operations = [
        migrations.AddField('codingsession', 'lot_codes', models.JSONField(null=True)),
        migrations.AddField('sessionprojection', 'lot_code', models.TextField(null=True)),
        migrations.RunSQL(
            'GRANT SELECT (lot_code) ON public.cab_core_sessionprojection TO cab_electric',
            'REVOKE SELECT (lot_code) ON public.cab_core_sessionprojection FROM cab_electric',
        ),
    ]
