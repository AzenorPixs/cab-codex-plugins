"""Prévisualisation et suppression explicite des données d’un projet."""
import json
import os
from pathlib import Path
import pwd
import stat
import subprocess
import sys
from uuid import uuid4

from django.db import IntegrityError, connection, transaction
from django.db.models import Q

from .core import commands as c, models as m
from .paths import config


TERMINAL_RUNS = ('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START')
ACTIVE_EFFECTS = ('INTENT', 'PENDING', 'QUEUED', 'RUNNING', 'UNKNOWN', 'PARTIAL')
INTENT = 'project_deletion_intent'


def project_for_deletion(actor, project_id, *, lock=False):
    c.require(actor.active and actor.role == 'admin', 'administrator-required', 403)
    rows = m.Project.objects.select_for_update() if lock else m.Project.objects
    project = rows.filter(pk=project_id).first()
    c.require(project is not None, 'project-deletion-not-found', 404)
    return project


def stopped_global_index_job(job):
    """Reconnaît l'ancien reçu d'une indexation seule du rapport global."""
    from .core.statistics_service import ACTIVE, alive

    receipt = job.result.get('global_index', {})
    return (
        job.state == 'UNKNOWN' and job.action == 'sync' and not job.expected
        and job.result.get('error') == 'statistics-global-index-divergent'
        and not job.result.get('child')
        and receipt.get('path') == 'STATISTICS.md' and receipt.get('state') == 'RUNNING'
        and job.result.get('indexed_documents') == {'STATISTICS.md': receipt}
        and job.owner_pid > 0 and bool(job.owner_start)
        and job.pk not in ACTIVE and not alive(job.owner_pid, job.owner_start)
    )


def require_terminal_runs(runs, *, delete_files):
    pending = runs.exclude(state__in=TERMINAL_RUNS, suspension='')
    if not delete_files:
        c.require(not pending.exists(), 'project-deletion-busy')
        return

    from .core.run_lifecycle import terminal_proof

    for run in pending:
        c.require(run.state == 'CLOSED' and run.suspension == 'IMPORT_PROTECTED'
                  and run.mandate.get('legacy_snapshot_id'), 'project-deletion-busy')
        try:
            terminal_proof(run)
        except (c.Refused, OSError, ValueError):
            raise c.Refused('project-deletion-busy') from None


def require_idle(project, *, delete_files):
    project_rows = {'project': project}
    runs = m.Run.objects.filter(**project_rows)
    c.require(project.creation_state == 'READY', 'project-deletion-busy')
    require_terminal_runs(runs, delete_files=delete_files)
    c.require(not (
        m.Operation.objects.filter(run__in=runs).exclude(state__in=c.TERMINAL).exists()
        or m.Lease.objects.filter(run__in=runs, state='HELD').exists()
        or m.GitFileReservation.objects.filter(**project_rows, active=True).exists()
        or m.GitSessionEffect.objects.filter(git_index__change__project=project, state__in=ACTIVE_EFFECTS).exists()
        or m.GitDelivery.objects.filter(**project_rows, state__in=ACTIVE_EFFECTS).exists()
        or m.TerminalGitCommit.objects.filter(**project_rows, state__in=ACTIVE_EFFECTS).exists()
        or m.MeasurementPeriod.objects.filter(run__in=runs, ended__isnull=True).exists()
        or m.VersionPolicyMigration.objects.filter(**project_rows, state__in=ACTIVE_EFFECTS).exists()
        or m.ProjectArtifactBuild.objects.filter(**project_rows, state__in=ACTIVE_EFFECTS).exists()
        or m.ProjectForgeArtifactPublication.objects.filter(**project_rows, state__in=ACTIVE_EFFECTS).exists()
        or m.McpDisconnectRecovery.objects.filter(**project_rows, finished__isnull=True).exists()
        or m.Incident.objects.filter(Q(project=project) | Q(run__in=runs)).exclude(state='RESOLVED').exists()
        or m.Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists()
    ), 'project-deletion-busy')
    jobs = m.StatisticsJob.objects.filter(**project_rows, state__in=ACTIVE_EFFECTS)
    if delete_files:
        c.require(all(stopped_global_index_job(job) for job in jobs), 'project-deletion-busy')
    else:
        c.require(not jobs.exists(), 'project-deletion-busy')


def root_identity(project):
    root = Path(project.root)
    configured = config().get('projects_root')
    base = Path(configured) if isinstance(configured, str) else Path('/')
    c.require(
        base.is_absolute() and base != Path('/') and base.resolve() == base
        and root != base and root.is_relative_to(base) and root.resolve() == root,
        'project-deletion-root-unsafe',
    )
    for value in m.Project.objects.exclude(pk=project.pk).values_list('root', flat=True):
        other = Path(value)
        c.require(not root.is_relative_to(other) and not other.is_relative_to(root),
                  'project-deletion-root-shared')
    try:
        info = root.lstat()
    except OSError:
        raise c.Refused('project-deletion-root-unsafe') from None
    c.require(stat.S_ISDIR(info.st_mode) and info.st_uid == project.owner_uid,
              'project-deletion-root-unsafe')
    return [info.st_dev, info.st_ino]


def details(actor, project, delete_files):
    require_idle(project, delete_files=delete_files)
    identity = root_identity(project) if delete_files else None
    name = project.public_metadata.get('values', {}).get('PROJECT_NAME') or project.name
    records = {
        key: list(model.objects.filter(project=project).order_by('pk').values_list('pk', flat=True))
        for key, model in (('changes', m.Change), ('sessions', m.CodingSession), ('runs', m.Run))
    }
    counts = {key: len(ids) for key, ids in records.items()}
    selection = {'project_id': project.pk, 'name': name, 'root': project.root,
                 'delete_files': delete_files, 'counts': counts}
    digest = c.digest({**selection, 'actor': actor.pk, 'root_identity': identity,
                       'created': project.created.isoformat(), 'records': records})
    return {**selection, 'deletion_digest': digest}, identity


def preview(actor, project_id, delete_files):
    project = project_for_deletion(actor, project_id)
    c.require(INTENT not in project.configuration, 'project-deletion-unconfirmed')
    return details(actor, project, delete_files)[0]


def purge(project, *, delete_files):
    """Retire les dépendances protégées en gardant les parents partagés."""
    project_rows = {'project': project}
    runs = m.Run.objects.filter(**project_rows)
    changes = m.Change.objects.filter(**project_rows)
    sessions = m.CodingSession.objects.filter(**project_rows)
    indexes = m.GitSessionIndex.objects.filter(change__in=changes)
    deliveries = m.GitDelivery.objects.filter(**project_rows)
    stages = m.ChangeStage.objects.filter(change__in=changes)
    cycles = m.RunCycleIteration.objects.filter(run__in=runs)
    passages = m.ChangeStageIteration.objects.filter(stage__in=stages)
    tokens = m.CycleTokenUsage.objects.filter(**project_rows)
    sources = m.ChangeSource.objects.filter(change__in=changes)
    documents = m.StatisticsDocument.objects.filter(source__in=sources)
    jobs = m.StatisticsJob.objects.filter(**project_rows)
    notices = m.Notification.objects.filter(**project_rows)
    legacy_ids = {run['legacy_snapshot_id'] for run in runs.values_list('mandate', flat=True)
                  if type(run.get('legacy_snapshot_id')) is int}
    legacy = m.LegacySnapshot.objects.filter(pk__in=legacy_ids)
    # Un export SQLite peut contenir plusieurs projets dans un même instantané.
    if delete_files:
        legacy = legacy.exclude(payload__format='sqlite-zlib-fernet')
    foreign = (
        m.Run.objects.exclude(**project_rows).filter(
            mandate__legacy_snapshot_id__in=list(legacy.values_list('pk', flat=True))),
        legacy.exclude(payload__format='cab2-registry'),
        m.Run.objects.exclude(**project_rows).filter(Q(change_record__in=changes) | Q(coding_session__in=sessions)),
        m.GitChange.objects.exclude(**project_rows).filter(Q(change__in=changes) | Q(initial_run__in=runs)),
        m.GitSessionIndex.objects.exclude(change__in=changes).filter(Q(session__in=sessions) | Q(initial_run__in=runs)),
        m.GitFileReservation.objects.exclude(**project_rows).filter(git_index__in=indexes),
        m.GitSessionEffect.objects.exclude(git_index__in=indexes).filter(run__in=runs),
        deliveries.exclude(git_index__in=indexes),
        m.GitDelivery.objects.exclude(**project_rows).filter(Q(run__in=runs) | Q(git_index__in=indexes)),
        m.GitDeliveryStep.objects.exclude(delivery__in=deliveries).filter(stage_iteration__in=passages),
        m.ChangeStage.objects.exclude(change__in=changes).filter(parent__in=stages),
        m.ChangeStageIteration.objects.exclude(stage__in=stages).filter(
            Q(parent__in=passages) | Q(cycle__in=cycles) | Q(run__in=runs)),
        m.CycleTokenUsage.objects.exclude(**project_rows).filter(
            Q(change__in=changes) | Q(session__in=sessions) | Q(run__in=runs)
            | Q(stage_passage__in=passages) | Q(action__in=passages)),
        m.SessionAgent.objects.exclude(session__in=sessions).filter(stage_passage__in=passages),
        m.SessionAgent.objects.filter(session__in=sessions).exclude(stage_passage__in=passages),
        m.Event.objects.filter(run__in=runs, project__isnull=False).exclude(**project_rows),
        m.Incident.objects.filter(Q(run__in=runs), project__isnull=False).exclude(**project_rows),
        m.Notice.objects.exclude(**project_rows).filter(producer__in=runs),
        m.TerminalGitCommit.objects.exclude(**project_rows).filter(run__in=runs),
        m.StatisticsLock.objects.exclude(**project_rows).filter(owner__in=jobs),
    )
    c.require(not any(rows.exists() for rows in foreign), 'project-deletion-shared-data')

    tokens.delete()
    passages.update(parent=None)
    passages.delete()
    stages.update(parent=None)
    stages.delete()
    cycles.delete()

    m.GitDeliveryStep.objects.filter(delivery__in=deliveries).delete()
    deliveries.delete()
    m.GitFileReservation.objects.filter(**project_rows).delete()
    m.GitSessionEffect.objects.filter(git_index__in=indexes).delete()
    indexes.delete()
    m.GitChange.objects.filter(**project_rows).delete()
    m.TerminalGitCommit.objects.filter(**project_rows).delete()

    for model in (m.Lease, m.Subscription, m.MeasurementPeriod, m.MeasurementAction,
                  m.RunEvidence, m.FinalizationPlan, m.SessionArchive, m.Workshop, m.Metric):
        model.objects.filter(run__in=runs).delete()
    for model in (m.Event, m.Incident):
        model.objects.filter(Q(project=project) | Q(run__in=runs)).delete()
    m.Notice.objects.filter(**project_rows).delete()
    m.SessionProjection.objects.filter(Q(project_id=project.pk) | Q(binding__in=runs)).delete()
    m.ResourceReservation.objects.filter(project_id=project.pk).delete()
    m.ProjectMetadataProjection.objects.filter(pk=project.pk).delete()
    m.Operation.objects.filter(run__in=runs).delete()

    m.StatisticsRevision.objects.filter(document__in=documents).delete()
    m.StatisticsMetric.objects.filter(document__in=documents).delete()
    documents.delete()
    sources.delete()
    m.StatisticsLock.objects.filter(**project_rows).delete()
    jobs.delete()
    m.ProjectStatistics.objects.filter(**project_rows).delete()

    m.McpDisconnectRecovery.objects.filter(**project_rows).delete()
    m.NotificationReceipt.objects.filter(pk__in=notices.values('pk')).delete()
    notices.delete()
    m.VersionPolicyMigration.objects.filter(**project_rows).delete()
    m.EvidenceProducer.objects.filter(**project_rows).delete()
    m.ChangeTask.objects.filter(change__in=changes).delete()
    runs.delete()
    legacy.delete()
    changes.delete()
    sessions.delete()
    root = Path(project.root)
    other_roots = (Path(value) for value in m.Project.objects.exclude(pk=project.pk).values_list('root', flat=True))
    other_keys = Q()
    for other in other_roots:
        if root.is_relative_to(other):
            break
        if other.is_relative_to(root):
            other_keys |= Q(pk='file:' + str(other)) | Q(pk__startswith='file:' + str(other) + '/')
    else:
        m.Resource.objects.filter(
            Q(pk='file:' + project.root) | Q(pk__startswith='file:' + project.root + '/'),
            lease__isnull=True,
        ).exclude(other_keys).delete()
    project.delete()
    connection.check_constraints()


# Le worker hérite uniquement des droits du propriétaire du projet.
# Les descripteurs empêchent de suivre un lien remplacé pendant le parcours.
_REMOVE_ROOT = r"""
import json
import os
import re
import stat
import sys
from contextlib import ExitStack
from pathlib import PurePath

root, identity = json.load(sys.stdin)
flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def mount(fd):
    with open(f'/proc/self/fdinfo/{fd}') as info:
        return next(line for line in info if line.startswith('mnt_id:'))


def walk(fd, mount_id, erase):
    if not os.access('.', os.W_OK | os.X_OK, dir_fd=fd):
        raise ValueError('directory not writable')
    with os.scandir(fd) as entries:
        for entry in entries:
            if entry.is_dir(follow_symlinks=False):
                child = os.open(entry.name, flags, dir_fd=fd)
                try:
                    if mount(child) != mount_id:
                        raise ValueError('mount')
                    walk(child, mount_id, erase)
                    if erase:
                        current = os.stat(entry.name, dir_fd=fd, follow_symlinks=False)
                        if not os.path.samestat(current, os.fstat(child)):
                            raise ValueError('directory changed')
                        os.rmdir(entry.name, dir_fd=fd)
                finally:
                    os.close(child)
            elif erase:
                os.unlink(entry.name, dir_fd=fd)


with ExitStack() as stack:
    try:
        parent = os.open('/', flags)
        stack.callback(os.close, parent)
        parts = PurePath(root).parts[1:]
        for part in parts[:-1]:
            parent = os.open(part, flags, dir_fd=parent)
            stack.callback(os.close, parent)
        name = parts[-1]
        fd = os.open(name, flags, dir_fd=parent)
        stack.callback(os.close, fd)
        info = os.fstat(fd)
        mount_id = mount(fd)
        if [info.st_dev, info.st_ino] != identity or mount_id != mount(parent):
            raise ValueError('root changed or mounted')
        with open('/proc/self/mountinfo') as mounts:
            for line in mounts:
                mount_path = re.sub(r'\\([0-7]{3})', lambda match: chr(int(match[1], 8)), line.split()[4])
                if PurePath(mount_path).is_relative_to(root):
                    raise ValueError('mounted entry')
        if not os.access('.', os.W_OK | os.X_OK, dir_fd=parent):
            raise ValueError('parent not writable')
        walk(fd, mount_id, False)
    except (OSError, ValueError, StopIteration, RecursionError):
        sys.exit(2)

    try:
        walk(fd, mount_id, True)
        current = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if not os.path.samestat(info, current):
            raise ValueError('root changed')
        os.rmdir(name, dir_fd=parent)
        os.fsync(parent)
    except (OSError, ValueError, StopIteration, RecursionError):
        sys.exit(3)
"""


def remove_root(project, identity):
    try:
        user = pwd.getpwuid(project.owner_uid)
    except KeyError:
        raise c.Refused('project-deletion-root-unsafe') from None
    c.require(user.pw_uid != 0 and os.geteuid() in (0, user.pw_uid),
              'project-deletion-root-unsafe')
    options = {}
    if os.geteuid() == 0:
        options.update(user=user.pw_uid, group=user.pw_gid,
                       extra_groups=os.getgrouplist(user.pw_name, user.pw_gid))
    try:
        result = subprocess.run(
            [sys.executable, '-I', '-c', _REMOVE_ROOT], input=json.dumps([project.root, identity]),
            text=True, capture_output=True, timeout=60, cwd='/',
            env={'PATH': os.defpath, 'LANG': 'C.UTF-8'}, **options,
        )
    except OSError:
        raise c.Refused('project-deletion-root-unsafe') from None
    except subprocess.TimeoutExpired:
        raise c.Refused('project-deletion-unconfirmed') from None
    c.require(result.returncode != 2, 'project-deletion-root-unsafe')
    c.require(result.returncode == 0, 'project-deletion-unconfirmed')


def delete(actor, project_id, *, purge_cab, delete_files, confirm, expected_digest):
    c.require(purge_cab is True and confirm is True, 'project-deletion-confirmation-required', 400)
    intent = uuid4().hex if delete_files else None
    disk_finished = False
    try:
        if intent:
            with transaction.atomic():
                project = project_for_deletion(actor, project_id, lock=True)
                c.require(INTENT not in project.configuration, 'project-deletion-unconfirmed')
                snapshot, _ = details(actor, project, delete_files)
                c.require(snapshot['deletion_digest'] == expected_digest, 'project-deletion-preview-stale')
                project.configuration = {**project.configuration, INTENT: intent}
                project.save(update_fields=['configuration'])
        with transaction.atomic():
            with connection.cursor() as cursor:
                # Même verrou transactionnel que les opérations Git de CAB.
                cursor.execute('SELECT pg_try_advisory_xact_lock(%s, %s)', [7348501, 7348502])
                c.require(cursor.fetchone()[0], 'project-deletion-busy')
                if intent:
                    # Fige le catalogue pendant le contrôle des racines et l’effacement.
                    cursor.execute('LOCK TABLE projects IN SHARE ROW EXCLUSIVE MODE')
            project = project_for_deletion(actor, project_id, lock=True)
            c.require(project.configuration.get(INTENT) == intent, 'project-deletion-unconfirmed')
            snapshot, identity = details(actor, project, delete_files)
            c.require(snapshot['deletion_digest'] == expected_digest, 'project-deletion-preview-stale')
            purge(project, delete_files=delete_files)
            if intent:
                remove_root(project, identity)
                disk_finished = True
    except (c.Refused, IntegrityError) as error:
        if disk_finished:
            raise c.Refused('project-deletion-unconfirmed') from None
        if intent and (not isinstance(error, c.Refused) or error.code != 'project-deletion-unconfirmed'):
            with transaction.atomic():
                project = m.Project.objects.select_for_update().filter(pk=project_id).first()
                if project is not None and project.configuration.get(INTENT) == intent:
                    del project.configuration[INTENT]
                    project.save(update_fields=['configuration'])
        if isinstance(error, IntegrityError):
            raise c.Refused('project-deletion-shared-data') from None
        raise
    return {'deleted': True, 'files_deleted': delete_files}
