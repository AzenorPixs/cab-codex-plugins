"""Retrait OpenSpec autorisé et réconciliation du registre SGS sur reçu."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import pwd
import secrets
import subprocess
import sys

from django.db import DatabaseError, connection, transaction
from django.db.models import Q

from cab_platform import archive_retirement_io as io
from cab_platform.preexisting_git import git_guard

from . import commands as c, statistics_service as sgs
from .models import (
    ChangeSource, Event, GitDelivery, GitFileReservation, Lease, Maintenance,
    Project, ProjectStatistics, Run, StatisticsJob,
)
from .monitor import parse_tasks


EVENT = 'openspec-archive-retirement'
RUN_TERMINAL = ('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START')


def slug(relative):
    try:
        return io.archive_slug(relative)
    except ValueError:
        raise c.Refused('archive-path-invalid', 400) from None


def validate_mandate(project, entries):
    c.require(isinstance(entries, dict) and len(entries) <= 32, 'archive-retirement-mandate-invalid', 400)
    root = Path(project.root)
    for archive, replacement in entries.items():
        name = slug(archive)
        target = c.safe_path(root, archive)
        c.require(target.is_dir(), 'archive-path-invalid', 400)
        if replacement != '':
            c.require(slug(replacement) != name, 'archive-replacement-invalid', 400)
            c.safe_path(root, replacement, exists=False)


@contextmanager
def project_guard(project):
    key = int.from_bytes(bytes.fromhex(c.digest(['archive-retirement', project.pk])[:16]), 'big', signed=True)
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_try_advisory_lock(%s)', [key])
        c.require(cursor.fetchone()[0], 'archive-retirement-busy')
    try:
        yield
    finally:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_unlock(%s)', [key])


def actor_scope(actor, data, *, working):
    project = Project.objects.filter(pk=data['project_id']).first()
    c.require(project is not None, 'project-not-found', 404)
    c.scope(actor, project)
    run_id = data.get('run_id', '')
    c.require(isinstance(run_id, str), 'archive-retirement-fields-invalid', 400)
    if not run_id:
        c.require(actor.role == 'admin', 'administrator-required', 403)
        return project, None
    run = c.run_scope(actor, run_id, project.pk, owner=False)
    is_parent = run.mode == 'piloted' and run.mandate.get('orchestrator_id') == actor.pk
    c.require(actor.pk == run.actor_id or is_parent, 'archive-retirement-run-authority-required', 403)
    if working:
        c.working(run)
        c.require(c.no_pending(run), 'archive-retirement-protected')
    return project, run


def inspect_worker(project, path, remove=None):
    try:
        user = pwd.getpwuid(project.owner_uid)
    except KeyError:
        raise c.Refused('archive-retirement-owner-unavailable') from None
    c.require(user.pw_uid != 0 and os.geteuid() in (0, user.pw_uid),
              'archive-retirement-owner-unavailable')
    options = {}
    if os.geteuid() == 0:
        options = {'user': user.pw_uid, 'group': user.pw_gid,
                   'extra_groups': os.getgrouplist(user.pw_name, user.pw_gid)}
    code = 'archive-retirement-uncertain' if remove else 'archive-retirement-source-unavailable'
    try:
        result = subprocess.run(
            [sys.executable, '-I', str(Path(io.__file__).resolve())],
            input=json.dumps([project.root, path, remove]), text=True, capture_output=True,
            timeout=30, cwd='/', env={'PATH': os.defpath, 'LANG': 'C.UTF-8'}, **options,
        )
        c.require(result.returncode == 0, code)
        return json.loads(result.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        raise c.Refused(code) from None


def verified_archive(project, archive, *, completed=False):
    root = Path(project.root)
    directory = c.safe_path(root, archive)
    c.require(directory.is_dir(), 'archive-path-invalid', 400)
    from cab_platform.statistics_documents import read_source
    try:
        proposal, _ = read_source(root, directory / 'proposal.md', 1024 * 1024)
        tasks, _ = read_source(root, directory / 'tasks.md', 1024 * 1024) if completed else (b'', None)
    except (OSError, ValueError):
        raise c.Refused('archive-retirement-proof-required') from None
    observed = parse_tasks(tasks)
    c.require(proposal.strip() and (not completed or observed and all(task['completed'] for task in observed)),
              'archive-retirement-proof-required')
    return directory


def require_idle(project, archive, change):
    c.require(not Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists(),
              'maintenance-in-progress', 503)
    target_runs = Run.objects.filter(project=project, change=change)
    c.require(not target_runs.exclude(state__in=RUN_TERMINAL, suspension='').exists(),
              'archive-retirement-protected')
    c.require(all(c.no_pending(run) for run in target_runs), 'archive-retirement-protected')
    root = Path(project.root)
    key = 'file:' + str(root / archive)
    overlapping_paths = [str(parent) for parent in Path(archive).parents if str(parent) != '.']
    overlapping_paths.append(archive)
    overlapping_keys = ['file:' + str(root / relative) for relative in overlapping_paths]
    c.require(not (
        GitFileReservation.objects.filter(Q(path__in=overlapping_paths) | Q(path__startswith=archive+'/'),
                                          project=project, active=True).exists()
        or Lease.objects.filter(Q(run__in=target_runs) | Q(resource__key__in=overlapping_keys)
                                | Q(resource__key__startswith=key+'/'), state='HELD').exists()
        or GitDelivery.objects.filter(project=project, state__in=('PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN')).exists()
        or StatisticsJob.objects.filter(project=project, state__in=('RUNNING', 'UNKNOWN')).exists()
    ), 'archive-retirement-protected')


def snapshot(actor, project, run, archive, replacement):
    change = slug(archive)
    c.require(isinstance(replacement, str), 'archive-path-invalid', 400)
    if run is not None:
        entries = run.mandate.get('archive_retirements', {})
        c.require(archive in entries and entries[archive] == replacement,
                  'archive-retirement-outside-mandate', 403)
        c.require(run.change != change, 'archive-retirement-current-change')
    require_idle(project, archive, change)
    verified_archive(project, archive)
    archive_digest = inspect_worker(project, archive)['digest']
    replacement_digest = None
    if replacement:
        replacement_id = slug(replacement)
        c.require(replacement_id != change, 'archive-replacement-invalid', 400)
        root = Path(project.root)
        c.require(not (root/'openspec/changes'/replacement_id).exists(), 'archive-replacement-not-archived')
        candidates = list((root/'openspec/changes/archive').glob('????-??-??-'+replacement_id))
        c.require(candidates == [root/replacement], 'archive-replacement-not-archived')
        verified_archive(project, replacement, completed=True)
        replacement_digest = inspect_worker(project, replacement)['digest']
    facts = {'project_id': project.pk, 'archive': archive, 'change': change,
             'replacement': replacement, 'run_id': run.run_id if run else '',
             'archive_digest': archive_digest, 'replacement_digest': replacement_digest}
    binding = {'actor': actor.pk, 'framing': run.mandate.get('framing_digest') if run else None}
    return {**facts, 'preview_digest': c.digest({**facts, **binding})}


def record_for(project, request_id):
    return Event.objects.filter(project=project, kind=EVENT, data__request_id=request_id).first()


def read_receipt(event, actor, run):
    c.require(event is not None, 'archive-retirement-not-found', 404)
    c.require(event.data['actor'] == actor.pk and event.run_id == (run.pk if run else None),
              'archive-retirement-receipt-authority-required', 403)
    return {key: value for key, value in event.data.items() if key not in ('actor', 'slot')}


def write_state(event, state, **values):
    event.data = {**event.data, 'state': state, **values}
    event.save(update_fields=['data'])


def reconcile(event, project):
    relative = event.data['archive']
    target = c.safe_path(Path(project.root), relative, exists=False)
    c.require(not target.exists(), 'archive-retirement-source-returned')
    attempt = event.data.get('statistics_attempt', 0) + 1
    request_id = 'ARCHIVE-SGS-' + c.digest([project.pk, event.pk, attempt])
    write_state(event, 'RETIRED', statistics_attempt=attempt, statistics_request_id=request_id)
    try:
        result = sgs.sync(project, request_id, full=True)
        status = ProjectStatistics.objects.get(project=project)
        c.require(result['state'] == 'COMPLETED'
                  and status.sha256 == result['result']['global_sha256']
                  and status.sha256 == sgs.file_hash(project, Path(project.root)/'STATISTICS.md'),
                  'archive-retirement-global-divergent')
        c.require(not target.exists()
                  and all(row.get('path') != relative+'/STATISTICS.md' for row in status.manifest)
                  and not ChangeSource.objects.filter(
                      change__project=project, path=relative, present=True,
                  ).exists(), 'archive-retirement-source-still-counted')
    except (c.Refused, OSError, ValueError, DatabaseError) as error:
        write_state(event, 'RETIRED', statistics='PENDING',
                    statistics_error=getattr(error, 'code', type(error).__name__))
        return
    write_state(event, 'COMPLETED', statistics='VERIFIED', statistics_error=None,
                global_sha256=status.sha256, statistics_job_id=result['job_id'])


def command(actor, action, data):
    allowed = {'project_id', 'run_id'}
    fields = {
        'preview': {'archive', 'replacement'},
        'remove': {'archive', 'replacement', 'request_id', 'preview_digest', 'confirm'},
        'status': {'request_id'},
        'resume': {'request_id'},
    }
    c.require(action in fields and 'project_id' in data and set(data) <= allowed | fields[action],
              'archive-retirement-fields-invalid', 400)
    project, run = actor_scope(actor, data, working=action == 'preview')
    archive = data.get('archive')
    replacement = data.get('replacement', '')
    if action == 'preview':
        return snapshot(actor, project, run, archive, replacement)
    request_id = c.identifier(data.get('request_id'))
    if action == 'status':
        return read_receipt(record_for(project, request_id), actor, run)
    with project_guard(project):
        event = record_for(project, request_id)
        if action == 'resume':
            saved = read_receipt(event, actor, run)
            c.require(saved['state'] in ('RETIRED', 'COMPLETED'), 'archive-retirement-uncertain')
            if saved['state'] == 'RETIRED':
                reconcile(event, project)
            return read_receipt(event, actor, run)
        c.require(data.get('confirm') is True, 'archive-retirement-confirmation-required', 400)
        if event:
            saved = read_receipt(event, actor, run)
            c.require(saved['archive'] == archive and saved['replacement'] == replacement
                      and saved['preview_digest'] == data.get('preview_digest'), 'archive-retirement-request-conflict')
            return saved
        with git_guard():
            with transaction.atomic():
                # Sérialise le contrôle avec l’admission de nouveaux RUN du projet.
                Project.objects.select_for_update().get(pk=project.pk)
                project, run = actor_scope(actor, data, working=True)
                c.require(not Event.objects.filter(
                    project=project, kind=EVENT, data__archive=archive,
                    data__state__in=('UNKNOWN', 'RETIRED'),
                ).exists(), 'archive-retirement-uncertain')
                facts = snapshot(actor, project, run, archive, replacement)
                c.require(facts['preview_digest'] == data.get('preview_digest'), 'archive-preview-stale')
                event = Event.objects.create(project=project, run=run, kind=EVENT, data={
                    **facts, 'actor': actor.pk, 'request_id': request_id, 'state': 'UNKNOWN',
                    'slot': secrets.token_hex(16), 'retired': False, 'statistics': 'PENDING',
                })
            try:
                with transaction.atomic():
                    Project.objects.select_for_update().get(pk=project.pk)
                    project, run = actor_scope(actor, data, working=True)
                    require_idle(project, archive, facts['change'])
                    c.require(not replacement or inspect_worker(project, replacement)['digest']
                              == facts['replacement_digest'], 'archive-preview-stale')
                    result = inspect_worker(project, archive, {
                        'expected': facts['archive_digest'], 'slot': event.data['slot'],
                    })
                    c.require(result.get('removed') is True, 'archive-retirement-uncertain')
                    write_state(event, 'RETIRED', retired=True)
            except c.Refused as error:
                event.refresh_from_db()
                write_state(event, 'UNKNOWN', error=error.code)
                return read_receipt(event, actor, run)
        reconcile(event, project)
        return read_receipt(event, actor, run)
