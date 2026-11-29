"""Recalcul borné des totaux PostgreSQL après évolution des preuves."""

from threading import Lock, Thread
from time import monotonic

from django.db import close_old_connections, transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from .core.models import ChangeStage, ChangeStageIteration, CodingSession, Run, RunCycleIteration, SessionProjection
from .cycle_attribution import PROJECTION_SCHEMA

_guard=Lock()
_next=0.0
_cursor=0


def refresh(run_id):
    from .change_stage_metrics import HOST_UPDATE_ACTIONS, cycle_summary, summarize
    from .cycle_tokens import cycle_cost_summary, overview as token_overview
    from .cycle_tokens import run_totals, store_cycle_costs, store_session_agents, store_usage
    from .stage_telemetry import diagnose

    run=Run.objects.select_related('actor','project','change_record').filter(pk=run_id).first()
    if not run or not run.change_record_id:
        return False
    anchor=run.updated
    batch={'passes':{},'cycles':{}}
    usage=[]
    agents=[]
    overview=summarize(run.change_record,run,projection=batch,usage=usage,agent_observations=agents)
    with transaction.atomic():
        # Les écritures sont sérialisées sans bloquer les insertions qui référencent ces lignes.
        session = CodingSession.objects.select_for_update(no_key=True).get(pk=run.coding_session_id) if run.coding_session_id else None
        current=Run.objects.select_for_update(no_key=True).get(pk=run_id)
        if current.updated!=anchor or current.coding_session_id!=run.coding_session_id:
            return False
        changed=store_usage(run, usage)
        changed=store_session_agents(run,agents) or changed
        changed=diagnose(current,batch['passes'],agents) or changed
        if session:
            changed=store_cycle_costs(run,session) or changed
        summary=cycle_summary(overview['cycles'],tokens=run_totals(run))
        totals={'duration_seconds':summary.get('duration_seconds'),
                'duration_complete':summary.get('duration_complete'), 'total_cost':None} if summary else {}
        passage_costs={}
        if session:
            run.coding_session=session
            passages=list(ChangeStageIteration.objects.filter(
                run=run, stage__change=run.change_record, parent__isnull=True,
            ).exclude(stage__key__in=HOST_UPDATE_ACTIONS).values('id','parent_id','cycle_id'))
            token_overview(run.change_record,run,passages,overview['cycles'],costs_only=True)
            passage_costs={passage['id']:passage['total_cost'] for passage in passages}
            if totals:
                totals['total_cost']=cycle_cost_summary(overview['cycles'])['total_cost']
            key=str(run_id)
            if session.cycle_totals.get(key,{})!=totals:
                session.cycle_totals={**session.cycle_totals,key:totals}
                session.save(update_fields=['cycle_totals','updated'])
        projected=SessionProjection.objects.filter(binding_id=run_id).exclude(cycle_totals=totals)
        changed=bool(projected.update(cycle_totals=totals,updated=timezone.now())) or changed
        cycle_costs={cycle['id']:cycle['total_cost'] for cycle in overview['cycles']}
        for model,key,costs in ((ChangeStageIteration,'passes',passage_costs),
                                (RunCycleIteration,'cycles',cycle_costs)):
            fields=['time_projection','total_cost']
            rows=model.objects.filter(run_id=run_id,pk__in=batch[key]).only(*fields)
            pending=[]
            for row in rows:
                value=batch[key][row.pk]
                cost=costs.get(row.pk)
                cost_changed=row.total_cost!=cost
                if row.time_projection!=value or cost_changed:
                    row.time_projection=value
                    row.total_cost=cost
                    pending.append(row)
            if pending:
                model.objects.bulk_update(pending,fields)
                changed=True
        if changed:
            stamp=timezone.now()
            Run.objects.filter(pk=run_id).update(updated=stamp)
            stages=ChangeStageIteration.objects.filter(run_id=run_id).values('stage_id')
            ChangeStage.objects.filter(pk__in=stages).update(updated_at=stamp)
        if current.cycle_summary!=summary:
            Run.objects.filter(pk=run_id).update(cycle_summary=summary,updated=timezone.now())
            changed=True
        return changed


def sweep():
    global _cursor
    active=list(Run.objects.filter(state__in=('WORKING','FINALIZATION_PENDING','REVIEW_PENDING','ACCEPTED','FINALIZING'))
                .order_by('-updated').values_list('pk',flat=True)[:4])
    outdated=Q(time_projection={}) | (Q(time_projection__basis__schema__isnull=False) & ~Q(time_projection__basis__schema=PROJECTION_SCHEMA))
    newest=list(RunCycleIteration.objects.filter(ended_at__isnull=False).filter(outdated)
                .order_by('-ended_at').values_list('run_id',flat=True)[:4])
    # Le balayage inclut les archives afin de capter un journal natif terminé tard.
    archived=Run.objects.filter(pk__gt=_cursor).filter(
        Exists(ChangeStageIteration.objects.filter(run_id=OuterRef('pk'))))
    scanned=list(archived.order_by('pk').values_list('pk',flat=True)[:3])
    _cursor=scanned[-1] if scanned else 0
    for run_id in dict.fromkeys([*active,*newest,*scanned]):
        try:
            refresh(run_id)
        except Exception as error:
            import logging
            logging.getLogger(__name__).warning('Projection temporelle indisponible',extra={'code':type(error).__name__})


def launch():
    global _next
    if monotonic() < _next or not _guard.acquire(blocking=False):
        return
    _next=monotonic()+4

    def worker():
        try:
            close_old_connections()
            sweep()
        finally:
            close_old_connections()
            _guard.release()

    try:
        Thread(target=worker,name='cab-time-projection',daemon=True).start()
    except RuntimeError:
        _guard.release()
        raise
