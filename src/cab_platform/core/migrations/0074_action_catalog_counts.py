from django.db import migrations, models


def electric_permissions(statement):
    return f"""
    DO $$ BEGIN
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cab_electric') THEN
            {statement};
        END IF;
    END $$;
    """


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0073_action_lifecycle')]

    operations = [
        migrations.AddField(
            model_name='catalogaction',
            name='word_count',
            field=models.PositiveIntegerField(null=True),
        ),
        migrations.AddField(
            model_name='catalogaction',
            name='token_count',
            field=models.PositiveIntegerField(null=True),
        ),
        migrations.RunSQL(
            electric_permissions('GRANT SELECT (word_count, token_count) ON actions TO cab_electric'),
            electric_permissions('REVOKE SELECT (word_count, token_count) ON actions FROM cab_electric'),
        ),
    ]
