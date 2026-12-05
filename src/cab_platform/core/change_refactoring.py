"""Reprise d’un seul change OpenSpec, sur mandat et reçu CAB."""

import json
import os
from pathlib import Path
import pwd
import re
import subprocess
import sys

from django.db import transaction
from django.db.models import Q

from cab_platform import statistics_documents as documents
from cab_platform.preexisting_git import git_guard

from . import commands as c, statistics_service as sgs
from .archive_retirement import RUN_TERMINAL, project_guard, read_receipt, write_state
from .models import Event, GitDelivery, GitFileReservation, Lease, Project, ProjectStatistics, Run, StatisticsJob
from .monitor import parse_tasks


EVENT = 'openspec-change-refactoring'
PROMPTS = {'RCF', 'RCFP'}
MANDATES = {'CAB', 'GIT', 'NV', 'TED'}
PLANNING = {'proposal.md', 'design.md', 'tasks.md', '.openspec.yaml'}
EVIDENCE = re.compile(r'^(?:statistiques?\b|statistics\b|preuves?\b|evidence\b|qualification\b|validations?\b|blockers\b|checkpoint\b)', re.I)


def validate_profile(data, prompts, *, stage_protocol):
    expected = 'RCF' if data['mode'] == 'direct' else 'RCFP'
    mandates = set(data.get('mandates') or [])
    policy = data.get('finalization') or {}
    c.require(stage_protocol and prompts & PROMPTS == {expected}
              and prompts <= {expected, 'ACSP'} and 'NV' in mandates and mandates <= MANDATES
              and not data.get('archive_retirements') and not data.get('replaces_run_id')
              and not policy.get('target_version') and not policy.get('post_close_cabu')
              and policy.get('nature', 'development') in ('development', 'delivery'),
              'refactoring-profile-invalid', 400)


def check_admission(project, change, refactoring):
    runs = Run.objects.filter(project=project, change=change).exclude(state__in=RUN_TERMINAL, suspension='')
    c.require(not (runs.exists() if refactoring else runs.filter(configuration__refactoring=True).exists()),
              'refactoring-change-busy')
    c.require(not Event.objects.filter(project=project, kind=EVENT, data__change=change,
                                      data__state__in=('UNKNOWN', 'RESET')).exists(),
              'refactoring-effect-unresolved')


def statistics_run(change):
    return Run.objects.filter(change_record=change,
                              configuration__refactoring_reset__isnull=False).order_by('-pk').first()


def actor_run(actor, data, *, writing):
    run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False)
    authority = run.mandate.get('orchestrator_id') if run.mode == 'piloted' else run.actor_id
    c.require(run.configuration.get('refactoring') and
              (actor.pk == authority or not writing and actor.pk == run.actor_id),
              'refactoring-run-authority-required', 403)
    if writing:
        c.working(run)
        current = run.configuration.get('stage_protocol', {}).get('current', {})
        c.require(run.stage == 1 and current.get('stage') == 1 and not current.get('validated')
                  and c.no_pending(run) and not run.operation_set.exclude(request__kind='native').exists(),
                  'refactoring-initialization-required')
    return run


def worker(project, args):
    try:
        user = pwd.getpwuid(project.owner_uid)
        c.require(user.pw_uid and os.geteuid() in (0, user.pw_uid), 'refactoring-owner-unavailable')
        options = {}
        if os.geteuid() == 0:
            options = {'user': user.pw_uid, 'group': user.pw_gid,
                       'extra_groups': os.getgrouplist(user.pw_name, user.pw_gid)}
        script = Path(__file__).with_name('change_refactoring_io.py')
        result = subprocess.run([sys.executable, '-I', '-B', str(script)], input=json.dumps(args),
                                capture_output=True, text=True, timeout=30, cwd='/',
                                env={'PATH': os.defpath, 'LANG': 'C.UTF-8'}, **options)
        c.require(result.returncode == 0, 'refactoring-source-unavailable')
        return json.loads(result.stdout)
    except (OSError, KeyError, ValueError, subprocess.SubprocessError):
        raise c.Refused('refactoring-source-unavailable') from None


def check_idle(run, source, target):
    project = run.project
    others = Run.objects.filter(project=project, change=run.change).exclude(pk=run.pk)
    c.require(not others.exclude(state__in=RUN_TERMINAL, suspension='').exists()
              and all(c.no_pending(other) for other in others), 'refactoring-change-busy')
    c.require(not GitDelivery.objects.filter(project=project,
                                            state__in=('PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN')).exists()
              and not StatisticsJob.objects.filter(project=project, state__in=('RUNNING', 'UNKNOWN')).exists(),
              'refactoring-effect-unresolved')
    for path in {source, target}:
        parents = [parent.as_posix() for parent in Path(path).parents if parent != Path('.')]
        key = 'file:' + str(Path(project.root) / path)
        keys = ['file:' + str(Path(project.root) / parent) for parent in parents]
        c.require(not GitFileReservation.objects.filter(
            Q(path__in=[path, *parents]) | Q(path__startswith=path+'/'), project=project, active=True,
        ).exists() and not Lease.objects.filter(
            Q(run=run) | Q(run__in=others) | Q(resource__key__in=[key, *keys]) |
            Q(resource__key__startswith=key+'/'), state='HELD',
        ).exists(), 'refactoring-resource-protected')


def preview(run, keep):
    root = Path(run.project.root)
    candidates = documents.catalogue(root, identifier=run.change)
    c.require(len(candidates) == 1, 'refactoring-source-ambiguous')
    source = candidates[0]['path']
    target = 'openspec/changes/' + run.change
    c.require(all(any(path == base or path.startswith(base + '/') for base in run.mandate['paths'])
                  for path in (source, target)), 'refactoring-outside-framing', 403)
    check_idle(run, source, target)
    c.require(not os.path.lexists(root / source / 'historique/sgs.json'),
              'refactoring-hosted-statistics-protected')
    raw, _ = documents.read_source(root, root / source / 'tasks.md', 1024 * 1024)
    tasks = parse_tasks(raw)
    task_lines = [task['line'] for task in tasks if task['completed']]
    c.require(bool(tasks), 'refactoring-tasks-missing')
    inspection = worker(run.project, [str(root), source, target, task_lines])
    c.require(inspection['tasks_before'] == documents.sha(raw), 'refactoring-preview-stale')
    files = set(inspection['files'])
    c.require('proposal.md' in files, 'refactoring-proposal-missing')
    protected = {name for name in files if name in PLANNING or name.startswith('specs/')}
    c.require(isinstance(keep, list) and all(isinstance(name, str) for name in keep)
              and set(keep) <= files - protected and
              not any(EVIDENCE.match(Path(name).name) or EVIDENCE.match(Path(name).parts[0]) for name in keep),
              'refactoring-preservation-invalid', 400)
    remove = sorted(files - protected - set(keep))
    for name in remove:
        c.safe_path(root, f'{source}/{name}')
    c.require(candidates[0]['archived'] or task_lines or remove and remove != ['STATISTICS.md'],
              'refactoring-change-not-partial')
    facts = {'change': run.change, 'source': source, 'target': target, 'planned_tasks': len(tasks),
             'checked_tasks': len(task_lines), 'task_lines': task_lines, 'tree': inspection,
             'remove': remove, 'keep': sorted(set(keep)), 'framing': run.mandate['framing_digest']}
    return {**facts, 'preview_digest': c.digest(facts)}


def reconcile(event, run):
    root = Path(run.project.root)
    facts = event.data
    report = root / facts['target'] / 'STATISTICS.md'
    c.require(not os.path.lexists(report), 'refactoring-report-returned')
    attempt = facts.get('statistics_attempt', 0) + 1
    write_state(event, 'RESET', statistics_attempt=attempt)
    try:
        result = sgs.sync(run.project, f'RCF-SGS-{event.pk}-{attempt}', full=True)
        status = ProjectStatistics.objects.get(project=run.project)
        c.require(result['state'] == 'COMPLETED'
                  and status.sha256 == result['result']['global_sha256']
                  and status.sha256 == sgs.file_hash(run.project, root / 'STATISTICS.md')
                  and not os.path.lexists(report)
                  and not any(row['path'] == facts['source']+'/STATISTICS.md' and row['status'] == 'ready'
                              for row in status.manifest), 'refactoring-statistics-unverified')
    except (c.Refused, OSError, ValueError, ProjectStatistics.DoesNotExist) as error:
        write_state(event, 'RESET', statistics_error=getattr(error, 'code', type(error).__name__))
        return
    write_state(event, 'COMPLETED', statistics_error=None, global_sha256=status.sha256)


def command(actor, action, data):
    fields = {'preview': {'keep'}, 'apply': {'keep', 'request_id', 'preview_digest', 'confirmation'},
              'status': {'request_id'}, 'resume': {'request_id'}}
    c.require(action in fields and set(data) <= (fields[action] | {'project_id','run_id'}),
              'refactoring-fields-invalid', 400)
    run = actor_run(actor, data, writing=action != 'status')
    keep = data.get('keep', [])
    if action == 'preview':
        return preview(run, keep)
    key = c.identifier(data.get('request_id'))
    events = Event.objects.filter(run=run, kind=EVENT)
    if action == 'status':
        event = events.filter(data__request_id=key).first()
        c.require(event is not None, 'refactoring-receipt-not-found', 404)
        return {name: value for name, value in event.data.items() if name != 'actor'}
    with project_guard(run.project):
        event = events.filter(data__request_id=key).first()
        if action == 'resume':
            saved = read_receipt(event, actor, run)
            c.require(saved['state'] in ('RESET', 'COMPLETED'), 'refactoring-effect-unresolved')
            if saved['state'] == 'RESET':
                reconcile(event, run)
            return read_receipt(event, actor, run)
        if event:
            saved = read_receipt(event, actor, run)
            c.require(saved['preview_digest'] == data.get('preview_digest'), 'refactoring-request-conflict')
            return saved
        confirmation = data.get('confirmation')
        c.require(isinstance(confirmation, str) and 20 <= len(confirmation.strip()) <= 1000,
                  'refactoring-confirmation-required', 400)
        with git_guard():
            with transaction.atomic():
                Project.objects.select_for_update().get(pk=run.project_id)
                run = actor_run(actor, data, writing=True)
                c.require(not events.exists(), 'refactoring-already-requested')
                facts = preview(run, keep)
                c.require(data.get('preview_digest') == facts['preview_digest'], 'refactoring-preview-stale')
                from cab_platform.logging import redact
                event = Event.objects.create(project=run.project, run=run, kind=EVENT, data={
                    **facts, 'request_id': key, 'actor': actor.pk,
                    'confirmation': redact(confirmation), 'state': 'UNKNOWN',
                })
            args = [run.project.root, facts['source'], facts['target'], facts['task_lines'],
                    facts['tree'], facts['remove']]
            try:
                c.require(worker(run.project, args).get('reset') is True, 'refactoring-effect-unresolved')
                root = Path(run.project.root)
                target = root / facts['target']
                raw, _ = documents.read_source(root, target / 'tasks.md', 1024 * 1024)
                c.require(documents.sha(raw) == facts['tree']['tasks_after']
                          and not any(os.path.lexists(target / path) for path in facts['remove'])
                          and (facts['source'] == facts['target'] or not os.path.lexists(root / facts['source'])),
                          'refactoring-effect-unresolved')
            except (c.Refused, OSError, ValueError) as error:
                write_state(event, 'UNKNOWN', error=getattr(error, 'code', type(error).__name__))
                return read_receipt(event, actor, run)
            with transaction.atomic():
                run.refresh_from_db()
                run.configuration = {**run.configuration, 'refactoring_reset': event.pk}
                run.save(update_fields=['configuration'])
                write_state(event, 'RESET')
        reconcile(event, run)
        return read_receipt(event, actor, run)
