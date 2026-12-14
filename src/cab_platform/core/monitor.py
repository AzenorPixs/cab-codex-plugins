"""Lectures du cycle et des tâches ; aucun compteur ne vaut validation du RUN."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from datetime import date
from django.utils import timezone
from django.db import transaction
from .models import CodingSession,Change,ChangeTask,Run,SessionProjection,Event,Operation,Lease,Metric
from cab_platform.logging import redact

STAGES=['Initialisation','Prévol','Analyse','Cadrage','Spécification','Implémentation','Vérifications','Revue','Archivage','Statistiques','Clôture']

def identity(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def ensure_records(run):
    updates={}
    if not run.change_record_id and run.change:
        change,_=Change.objects.get_or_create(pk=identity([run.project_id,run.change]),defaults={'project_id':run.project_id,'identifier':run.change})
        updates['change_record_id']=change.pk;run.change_record_id=change.pk
    if not run.coding_session_id and run.session_id:
        session,_=CodingSession.objects.get_or_create(pk=identity([run.project_id,run.actor.agent,run.actor.uid,run.session_id]),defaults={'project_id':run.project_id,'native_id':run.session_id,'agent':run.actor.agent,'uid':run.actor.uid})
        updates['coding_session_id']=session.pk;run.coding_session_id=session.pk
    if updates:Run.objects.filter(pk=run.pk).update(**updates)


def task_source(change, *, root=None):
    shared = root is None
    root = Path(change.project.root) if shared else root
    slug=change.identifier
    if root.resolve()!=root or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}',slug):raise ValueError('change-path-invalid')
    parent=root/'openspec/changes';candidates=[]
    if shared and change.source_path:
        preferred=root/change.source_path
        if preferred.name=='tasks.md' and preferred.is_relative_to(parent) and preferred.exists() and preferred.resolve()==preferred:
            return preferred,'archived' if '/archive/' in str(preferred) else 'open'
    active=parent/slug
    if active.exists():candidates.append((active,'open'))
    for path in (parent/'archive').glob('????-??-??-'+slug):
        try:date.fromisoformat(path.name[:10])
        except ValueError:continue
        candidates.append((path,'archived'))
    if len(candidates)!=1:return None,'ambiguous' if candidates else 'missing'
    path,state=candidates[0];path=path/'tasks.md'
    if path.resolve()!=path:raise ValueError('change-path-unsafe')
    return path,state


def parse_tasks(raw):
    tasks=[];fence=None
    for number,line in enumerate(raw.decode('utf-8').splitlines(),1):
        marker=re.match(r'^\s*(```+|~~~+)',line)
        if marker:
            token=marker.group(1)[0];fence=None if fence==token else token if fence is None else fence
            continue
        if fence:continue
        match=re.match(r'^\s*[-*+]\s+\[([ xX])\]\s+(.+)$',line)
        if match:tasks.append({'label':redact(match.group(2),limit=2000),'completed':match.group(1).lower()=='x','line':number})
    return tasks


def observe_tasks(change, *, root=None):
    from cab_platform.session_lot_codes import proposal_lot

    lot = {}
    try:
        path,state=task_source(change, root=root)
        if path is None:
            if root is None and state == 'missing':
                from cab_platform.change_catalogue import published_archives
                archive = published_archives(change.project, identifier=change.identifier).get(change.identifier)
                if archive is not None:
                    return published_task_observation(*archive, project=change.project)
            return {'source_state': state}
        lot = proposal_lot(path.with_name('proposal.md'))
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        with os.fdopen(fd,'rb') as stream:
            before=os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or before.st_size>1024*1024:raise ValueError('change-tasks-unsafe')
            raw=stream.read(1024*1024+1);after=os.fstat(stream.fileno())
            if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise ValueError('change-tasks-changed')
        tasks=parse_tasks(raw)
        return {**lot,'source_path':str(path.relative_to(root or change.project.root)),'source_state':state,'tasks':tasks,'tasks_done':sum(task['completed'] for task in tasks),'tasks_total':len(tasks),'tasks_sha256':hashlib.sha256(raw).hexdigest()}
    except (OSError,ValueError,UnicodeError):return {**lot,'source_state':'unavailable'}


def refresh_changes(project_ids=None):
    runs=Run.objects.filter(change_record__isnull=True).select_related('actor','project')
    changes=Change.objects.select_related('project')
    if project_ids is not None:
        runs=runs.filter(project_id__in=project_ids)
        changes=changes.filter(project_id__in=project_ids)
    for run in runs.iterator():
        ensure_records(run)
    for change in changes.iterator():
        store_task_observation(change, observe_tasks(change))
    refresh_worktree_tasks(project_ids)


def published_task_observation(item, tasks, *, project=None):
    from cab_platform.session_lot_codes import published_lot

    return {
        **(published_lot(project, item) if project is not None else {}),
        'source_path': item['path'] + '/tasks.md', 'source_state': 'archived', 'tasks': tasks,
        'tasks_done': item['metadata']['tasks_done'], 'tasks_total': item['metadata']['tasks_total'],
        'tasks_sha256': item['manifest']['tasks.md']['sha256'],
    }


def store_task_observation(change, values):
    values = dict(values)
    tasks = values.pop('tasks', None)
    if 'lot_code' in values:
        from cab_platform.session_lot_codes import store_shared_lot

        store_shared_lot(change, values.pop('lot_code'))
    changed=any(getattr(change,key)!=value for key,value in values.items())
    if tasks is not None and ChangeTask.objects.filter(change=change,active=True).count()!=len(tasks):changed=True
    if not changed:return
    with transaction.atomic():
        Change.objects.select_for_update().get(pk=change.pk)
        now=timezone.now()
        if tasks is not None:
            ChangeTask.objects.filter(change=change,active=True).update(active=False,updated=now)
            occurrences={}
            for position,task in enumerate(tasks,1):
                match=re.match(r'^(\d+(?:\.\d+)*)(?:[.)]\s+|\s+)',task['label'])
                token='number:'+match.group(1) if match else 'text:'+identity(task['label'])
                occurrences[token]=occurrences.get(token,0)+1;source_id=token+':'+str(occurrences[token])
                ChangeTask.objects.update_or_create(change=change,source_id=source_id,defaults={'label':task['label'],'completed':task['completed'],'position':position,'source_line':task['line'],'active':True,'source_sha256':values['tasks_sha256'],'observed_at':now})
            values['observed_at']=now
        Change.objects.filter(pk=change.pk).update(**values)
        from cab_platform.git_workspaces import KEY
        shared = SessionProjection.objects.filter(binding__change_record=change).exclude(
            binding__configuration__has_key=KEY)
        counts = {} if tasks is None else {'tasks_done': values['tasks_done'], 'tasks_total': values['tasks_total']}
        shared.update(updated=now, **counts)


def worktree_runs(project_ids=None):
    from cab_platform.git_workspaces import KEY

    runs = Run.objects.filter(configuration__has_key=KEY, change_record__isnull=False,
                              project__creation_state='READY').exclude(state='CANCELLED_BEFORE_START')
    if project_ids is not None:
        runs = runs.filter(project_id__in=project_ids)
    return runs.select_related('project', 'actor', 'change_record')


def worktree_task_directories(project_ids):
    from cab_platform.git_workspaces import view
    from .commands import Refused

    for run in worktree_runs(project_ids).exclude(state__in=('CLOSED', 'BLOCKED')).iterator():
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}', run.change):
            continue
        try:
            workspace = view(run)
            if workspace['state'] != 'PREPARED':
                continue
            root = Path(workspace['root'])
            changes = root / 'openspec' / 'changes'
            archive = changes / 'archive'
            candidates = [root, root / 'openspec', changes, changes / run.change, archive]
            if archive.is_dir() and archive.resolve() == archive:
                candidates.extend(archive.glob('????-??-??-' + run.change))
            for path in candidates:
                if path.is_dir() and path.resolve() == path:
                    yield run.project_id, path
        except (Refused, OSError, ValueError):
            continue


def observe_worktree_tasks(run):
    from cab_platform.change_catalogue import published_archives
    from cab_platform.git_workspaces import view
    from .commands import Refused

    try:
        if (run.stage is not None and run.stage >= 11) or run.state == 'CLOSED':
            archives = published_archives(
                run.project, identifier=run.change, run=run, related=run.state == 'CLOSED',
            )
            archive = archives.get(run.change)
            if archive is not None:
                item, tasks = archive
                return {**published_task_observation(item, tasks, project=run.project),
                        'source_kind': 'published', 'source_commit': item['commit'],
                        'source_delivery_id': item['delivery_id'], 'source_run_id': item['source_run_id']}
        workspace = view(run)
        if workspace['state'] == 'PREPARED' and run.state != 'CLOSED':
            return {**observe_tasks(run.change_record, root=Path(workspace['root'])),
                    'source_kind': 'worktree'}
    except (Refused, OSError, ValueError, UnicodeError):
        pass
    return {'source_state': 'unavailable'}


def merge_worktree_observation(previous, observed, generation):
    """Conserve les tâches connues lorsqu’une lecture échoue."""
    data = ({key: value for key, value in previous.items() if key != 'observed_at'}
            if previous.get('generation') == generation else {})
    return {**data, **observed, 'generation': generation}


def refresh_worktree_task(run, *, force=False):
    projected = getattr(run, 'sessionprojection', None)
    if projected is None:
        return {'source_state': 'unavailable'}
    previous = projected.worktree_tasks
    if (not force and previous.get('generation') == run.generation
            and previous.get('source_kind') == 'published' and 'lot_code' in previous):
        return previous
    observed = observe_worktree_tasks(run)
    with transaction.atomic():
        row = SessionProjection.objects.select_for_update().filter(binding_id=run.pk).first()
        if row is None or row.generation != run.generation:
            return {'source_state': 'changed'}
        published = (row.worktree_tasks.get('generation') == run.generation
                     and row.worktree_tasks.get('source_kind') == 'published')
        if published and ('lot_code' in row.worktree_tasks and not force
                          or observed.get('source_kind') != 'published'):
            return observed
        snapshot = merge_worktree_observation(row.worktree_tasks, observed, run.generation)
        if snapshot != {key: value for key, value in row.worktree_tasks.items() if key != 'observed_at'}:
            now = timezone.now()
            if 'tasks' in observed:
                snapshot['observed_at'] = now.isoformat()
            elif row.worktree_tasks.get('generation') == run.generation:
                snapshot['observed_at'] = row.worktree_tasks.get('observed_at')
            SessionProjection.objects.filter(pk=row.pk).update(
                worktree_tasks=snapshot, tasks_done=snapshot.get('tasks_done'),
                tasks_total=snapshot.get('tasks_total'), updated=now)
    if 'lot_code' in observed:
        from cab_platform.session_lot_codes import store_projection_lot

        store_projection_lot(projected, observed['lot_code'])
    return observed


def refresh_worktree_tasks(project_ids, *, active_only=False):
    runs = worktree_runs(project_ids).select_related('sessionprojection')
    if active_only:
        runs = runs.exclude(state__in=('CLOSED', 'BLOCKED'))
    for run in runs.iterator():
        refresh_worktree_task(run)


def run_task_snapshot(run):
    from cab_platform.git_workspaces import KEY

    if KEY not in run.configuration:
        return None
    snapshot = SessionProjection.objects.filter(binding_id=run.pk).values_list('worktree_tasks', flat=True).first() or {}
    return snapshot if snapshot.get('generation') == run.generation else {}


def worktree_task_record(change, snapshot):
    data = {'id': change.pk, 'identifier': change.identifier, 'source_path': '', 'source_state': 'missing',
            'tasks': [], 'tasks_done': None, 'tasks_total': None, 'tasks_sha256': '', 'observed_at': None,
            'source_kind': 'worktree'}
    data.update(snapshot)
    data.pop('generation', None)
    data['tasks'] = [{**task, 'id': task['line']} for task in data['tasks']]
    return data


def run_change_record(run):
    change = run.change_record
    if change is None:
        return None
    snapshot = run_task_snapshot(run)
    if snapshot is not None:
        return worktree_task_record(change, snapshot)
    return {'id':change.pk,'identifier':change.identifier,'source_path':change.source_path,
            'source_state':change.source_state,'source_kind':'project',
            'tasks':[{'id':task.pk,'label':task.label,'completed':task.completed,'line':task.source_line}
                     for task in change.task_records.filter(active=True)],
            'tasks_done':change.tasks_done,'tasks_total':change.tasks_total,
            'tasks_sha256':change.tasks_sha256,'observed_at':change.observed_at}


def details(run):
    from cab_platform.stage_protocol import view as stage_protocol_view
    requested={row.data['id'] for row in Event.objects.filter(run=run,kind='exception-requested') if row.data.get('id')}
    decided={row.data['id'] for row in Event.objects.filter(run=run,kind='exception-decided') if row.data.get('id')}
    latest=Metric.objects.filter(run=run,source__in=['codex-native','opencode-native']).order_by('-updated').first()
    milestone=None
    labels={'run-created':'Cadrage enregistré','mandate-archive-reconciled':'Archive raccordée','review-decided':'Décision de revue enregistrée','run-closed':'Clôture enregistrée'}
    for item in Event.objects.filter(run=run).order_by('-pk')[:100]:
        if item.kind in labels or item.kind=='operation-terminal' and item.data.get('state')=='COMPLETED' and item.data.get('exit_code')==0:
            milestone={'label':labels.get(item.kind,'Exécution terminée sans erreur'),'at':item.created};break
    blockers=set()
    for operation in Operation.objects.filter(run=run,state='WAITING'):
        keys=[key for key in (operation.request.get('resources') or []) if isinstance(key,str)]+['file:'+run.project.root+'/'+path for path in (run.mandate.get('paths') or []) if isinstance(path,str)]
        for lease in Lease.objects.filter(state='HELD').exclude(run=run).select_related('run'):
            if any(key==lease.resource_id or key.startswith('file:') and lease.resource_id.startswith('file:') and (key.startswith(lease.resource_id+'/') or lease.resource_id.startswith(key+'/')) for key in keys):blockers.add(lease.run.run_id)
    reminder = Event.objects.filter(run=run,kind='stage-reminder').order_by('-pk').first()
    last_reminder = ({'message':reminder.data.get('message'),'state':reminder.data.get('state'),'at':reminder.created}
                     if reminder else None)
    return {'stage_protocol':stage_protocol_view(run),'last_reminder':last_reminder,'stage':run.stage,'phase':run.phase or None,'cycle_steps':run.cycle_steps,'stages':__import__('cab_platform.change_stage_metrics',fromlist=['stage_names']).stage_names(run),'pending_requests':len(requested-decided) if run.mandate.get('paths') else None,'native_activity':{'source':latest.source,'observed_at':latest.updated} if latest else None,'current_mandate':{'id':run.mandate.get('mandate_id',run.run_id),'paths':run.mandate['paths'],'criteria':run.mandate.get('criteria',[])} if run.mandate.get('paths') else None,'terminal_gate':run.review.get('closure') or run.review.get('decision'),'last_proven_milestone':milestone,'waiting_cause':run.suspension or ('Ressource occupée' if blockers else None),'blocking_runs':sorted(blockers),'change_record':run_change_record(run)}
