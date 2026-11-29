from decimal import Decimal, localcontext
from itertools import groupby

from django.db import migrations, models
from django.db.models import Count


def backfill_total_cost(apps, schema_editor):
    alias = schema_editor.connection.alias
    sessions = apps.get_model('cab_core', 'CodingSession').objects.using(alias)
    usage = apps.get_model('cab_core', 'CycleTokenUsage').objects.using(alias)
    passages = apps.get_model('cab_core', 'ChangeStageIteration').objects.using(alias)
    fields = ('input_tokens', 'output_tokens', 'cache_read_tokens', 'cache_write_tokens')
    counts = {field: Count(field) for field in fields}
    for session in sessions.exclude(token_costs={}).only('token_costs').iterator():
        rows = usage.filter(session_id=session.pk, stage_passage__parent__isnull=True)
        rows = rows.exclude(stage_passage__state__in=('SKIPPED', 'NOT_REQUESTED'))
        rows = rows.exclude(stage_passage__stage__key='vacant').values('stage_passage_id', 'run_id', 'role')
        rows = rows.annotate(**counts).order_by('stage_passage_id').iterator()
        pending = []
        for passage_id, roles in groupby(rows, key=lambda row: row['stage_passage_id']):
            amounts = []
            for row in roles:
                costs = session.token_costs.get(str(row['run_id']), {}).get(str(passage_id), {}).get(row['role'], {})
                amounts.extend(costs.get(field) for field in fields if row[field] or field in costs)
            if amounts and None not in amounts:
                with localcontext() as context:
                    context.prec = 80
                    amount = str(sum(map(Decimal, amounts)))
                pending.append(passages.model(pk=passage_id, total_cost=amount))
                if len(pending) == 500:
                    passages.bulk_update(pending, ['total_cost'])
                    pending.clear()
        if pending:
            passages.bulk_update(pending, ['total_cost'])


class Migration(migrations.Migration):
    dependencies = [('cab_core', '0069_cycle_iteration_total_cost')]

    operations = [
        migrations.AddField(
            model_name='changestageiteration',
            name='total_cost',
            field=models.TextField(null=True),
        ),
        migrations.RunPython(backfill_total_cost, migrations.RunPython.noop),
    ]
