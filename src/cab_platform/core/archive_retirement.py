"""Retrait OpenSpec autorisé et réconciliation du registre SGS sur reçu."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import pwd
import re
import secrets
import subprocess
import sys

from django.db import DatabaseError, connection, transaction
from django.db.models import Q

from cab_platform import archive_retirement_io as io
from cab_platform import statistics_documents as documents
from cab_platform.preexisting_git import git_guard

from . import commands as c, statistics_service as sgs
from .models import (
    Actor, ChangeSource, Event, GitDelivery, GitFileReservation, Lease, Maintenance,
    Operation, Project, ProjectStatistics, Run, StatisticsDocument, StatisticsJob,
)
from .monitor import parse_tasks


EVENT = 'openspec-archive-retirement'
RUN_TERMINAL = ('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START')
HISTORY = 'historique/sgs.json'
COVERAGE = 'historique/reprise.json'


def slug(relative):
    try:
        return io.archive_slug(relative)
    except ValueError:
        raise c.Refused('archive-path-invalid', 400) from None


def historical_reports(root: Path, replacement: str) -> dict:
    """Lit les copies historiques stables, adressées par leur archive d’origine."""
    manifest = f'{replacement}/{HISTORY}'
    try:
        raw, _ = documents.read_source(root, root / manifest, 64 * 1024)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        raise c.Refused('archive-statistics-history-invalid') from None
    declaration = {}
    try:
        rows = json.loads(raw)
        c.require(isinstance(rows, list) and 0 < len(rows) <= 32,
                  'archive-statistics-history-invalid')
        for row in rows:
            c.require(isinstance(row, dict) and set(row) == {'archive', 'sha256'},
                      'archive-statistics-history-invalid')
            archive, digest = row['archive'], row['sha256']
            change = io.archive_slug(archive)
            c.require(change != io.archive_slug(replacement) and archive not in declaration
                      and isinstance(digest, str) and re.fullmatch(r'[0-9a-f]{64}', digest),
                      'archive-statistics-history-invalid')
            path = f'{replacement}/historique/{Path(archive).name}/STATISTICS.md'
            report, _ = documents.read_source(root, root / path)
            c.require(documents.sha(report) == digest, 'archive-statistics-history-divergent')
            declaration[archive] = {
                'change': change, 'path': path, 'origin_path': f'{archive}/STATISTICS.md',
                'sha256': digest, 'manifest_path': manifest, 'manifest_sha256': documents.sha(raw),
                'status': 'ready', 'content': report.decode(),
            }
    except (OSError, ValueError):
        raise c.Refused('archive-statistics-history-invalid') from None
    return declaration


def historical_entries(project, sources, current: list) -> list:
    root = Path(project.root)
    live = {item['path']: item for item in current}
    declared = {source.path: historical_reports(root, source.path) for source in sources if source.archived}
    origins = {}
    retained = []
    for path, reports in declared.items():
        for archive, report in reports.items():
            origins.setdefault(archive, {})[path] = report
    for archive, holders in origins.items():
        if len(holders) == 1:
            report, = holders.values()
        else:
            # Pendant un transfert, l’hôte précédent reste l’autorité jusqu’au retrait.
            origin_hosts = [path for path in holders if not (set(declared[path]) & holders.keys())]
            c.require(len(holders) == 2 and len(origin_hosts) == 1
                      and len({item['sha256'] for item in holders.values()}) == 1,
                      'archive-statistics-history-ambiguous')
            report = holders[origin_hosts[0]]
        original = live.get(report['origin_path'])
        if original is not None:
            c.require(original['status'] == 'ready' and original['sha256'] == report['sha256'],
                      'archive-statistics-history-divergent')
        else:
            c.require(not os.path.lexists(root / archive), 'archive-statistics-origin-unavailable')
            retained.append(report)
    return retained


def validate_mandate(project, entries):
    c.require(isinstance(entries, dict) and len(entries) <= 32, 'archive-retirement-mandate-invalid', 400)
    root = Path(project.root)
    for archive, replacement in entries.items():
        name = slug(archive)
        target = c.safe_path(root, archive)
        c.require(target.is_dir(), 'archive-path-invalid', 400)
        paths = replacement_paths(replacement)
        for path in paths:
            c.require(slug(path) != name and path not in entries, 'archive-replacement-invalid', 400)
            c.safe_path(root, path, exists=False)


def replacement_paths(value):
    if isinstance(value, str):
        return [value] if value else []
    c.require(isinstance(value, list) and 0 < len(value) <= 32
              and all(isinstance(path, str) for path in value) and len(set(value)) == len(value),
              'archive-replacement-invalid', 400)
    return value


def project_lock_key(project):
    return int.from_bytes(bytes.fromhex(c.digest(['archive-retirement', project.pk])[:16]), 'big', signed=True)


@contextmanager
def project_guard(project):
    key = project_lock_key(project)
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_try_advisory_lock(%s)', [key])
        c.require(cursor.fetchone()[0], 'archive-retirement-busy')
    try:
        yield
    finally:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_unlock(%s)', [key])


def actor_scope(actor, data, *, working, recovery=False):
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
    c.require(actor.pk == run.actor_id or is_parent or recovery and actor.role == 'admin',
              'archive-retirement-run-authority-required', 403)
    if working:
        c.working(run)
        if run.configuration.get('archive_retirement_cleanup'):
            current = run.configuration.get('stage_protocol', {}).get('current', {})
            c.require(current.get('stage') == 10 and not current.get('validated'),
                      'archive-retirement-cleanup-required')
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
    try:
        proposal, _ = documents.read_source(root, directory / 'proposal.md', 1024 * 1024)
        tasks, _ = documents.read_source(root, directory / 'tasks.md', 1024 * 1024) if completed else (b'', None)
    except (OSError, ValueError):
        raise c.Refused('archive-retirement-proof-required') from None
    observed = parse_tasks(tasks)
    c.require(proposal.strip() and (not completed or observed and all(task['completed'] for task in observed)),
              'archive-retirement-proof-required')
    return directory


def archive_tasks(root, archive):
    raw, _ = documents.read_source(root, root / archive / 'tasks.md', 1024 * 1024)
    tasks, completed = {}, set()
    for task in parse_tasks(raw):
        match = re.match(r'^([0-9]+(?:\.[0-9]+)*)(?:\.\s+|\s+)', task['label'])
        label = task['label']
        number = match[1] if match else 'legacy-' + c.digest([
            documents.sha(raw), task['line'], label,
        ])
        c.require(number not in tasks, 'archive-task-identity-invalid')
        tasks[number] = label[match.end():] if match else label
        if task['completed']:
            completed.add(number)
    return raw, tasks, completed


def completed_tasks(root, archive):
    raw, tasks, completed = archive_tasks(root, archive)
    return raw, {number: label for number, label in tasks.items() if number in completed}


def successful_operations(project, change, ids):
    return set(Operation.objects.filter(
        pk__in=ids, run__project=project, run__change=change, state='COMPLETED',
        request__phase__in=('test', 'verify', 'verification'), receipt__exit_code=0,
    ).values_list('pk', flat=True))


def verify_coverage(project, archive, replacements, *, legacy_recovery=False):
    root = Path(project.root)
    try:
        if legacy_recovery:
            original, tasks = completed_tasks(root, archive)
            if not tasks:
                return
            path, = replacements
            archived = root / path / 'historique' / Path(archive).name / 'tasks.md'
            preserved, _ = documents.read_source(root, archived, 1024 * 1024)
            qualified, targets = completed_tasks(root, path)
            operations = {int(item) for item in re.findall(rb'\b[0-9]{3,8}\b', qualified)}
            c.require(original == preserved and all(
                number in targets and (targets[number] == label or targets[number].startswith(label.rstrip('.') + ' ')
                                       or targets[number].startswith(label + ' '))
                for number, label in tasks.items()
            ) and successful_operations(project, slug(path), operations), 'archive-coverage-incomplete')
            return
        _, tasks, completed = archive_tasks(root, archive)
        if not tasks:
            return
        seen = set()
        for path in replacements:
            _, targets = completed_tasks(root, path)
            document = root / path / COVERAGE
            raw, _ = documents.read_source(root, document, 256 * 1024)
            sources = json.loads(raw)
            rows = sources.get(archive, []) if isinstance(sources, dict) else None
            c.require(isinstance(rows, list) and len(rows) <= len(tasks), 'archive-coverage-invalid')
            for row in rows:
                c.require(isinstance(row, dict) and set(row) == {'source','target','operation','path','sha256'},
                          'archive-coverage-invalid')
                origin, target, operation = row['source'], row['target'], row['operation']
                c.require(isinstance(origin, str) and origin in tasks and origin not in seen
                          and isinstance(target, str) and target in targets and type(operation) is int,
                          'archive-coverage-invalid')
                c.require(isinstance(row['path'], str), 'archive-coverage-invalid')
                proof = c.safe_path(root, f'{path}/{row["path"]}')
                c.require(proof.is_relative_to(root / path) and proof != document, 'archive-coverage-invalid')
                proof_raw, _ = documents.read_source(root, proof, 1024 * 1024)
                inherited = origin in completed and targets[target] == tasks[origin]
                c.require(documents.sha(proof_raw) == row['sha256']
                          and (successful_operations(project, slug(path), [operation])
                               or inherited and successful_operations(project, slug(archive), [operation])),
                          'archive-task-proof-required')
                seen.add(origin)
        c.require(seen == set(tasks), 'archive-coverage-incomplete',
                  details={'uncovered_tasks': sorted(set(tasks) - seen)})
    except (OSError, ValueError, UnicodeError):
        raise c.Refused('archive-coverage-invalid') from None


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


def require_same_run_archive(run, replacements):
    """Le retrait peut suivre l’archivage qualifié du RUN d’accueil."""
    own = [path for path in replacements if slug(path) == run.change]
    if not own:
        return
    from .run_lifecycle import archive_state
    from cab_platform.stage_protocol import KEY, reports

    protocol = run.configuration.get(KEY, {})
    current = protocol.get('current', {})
    archival = protocol.get('active', {}).get('9', {})
    c.require(current.get('stage') == 10 and not current.get('validated')
              and archival.get('validated')
              and any(report['stage'] == 9 and report['attempt'] == archival['attempt']
                      and report['state'] == 'COMPLETED' for report in reports(run)),
              'archive-retirement-same-run-qualification-required')
    archive, _ = archive_state(run)
    c.require(own == [archive], 'archive-replacement-not-archived')


def scoped_worktree(run):
    if run is None or not run.configuration.get('archive_retirement_cleanup'):
        return None
    from cab_platform.git_workspaces import source_project
    from cab_platform.session_delivery import git_only_scope

    if git_only_scope(run) != 'change':
        return None
    workspace = source_project(run)
    c.require(workspace.root != run.project.root, 'archive-retirement-worktree-required')
    return workspace


def scoped_archive_files(project, workspace, run, archive):
    from cab_platform.git_commit_remove import context
    from cab_platform.session_delivery import _git, _head
    from cab_platform.session_git import test_file

    options, env = context(project)
    head = _head(project, options, env)[1]
    c.require(head == _head(workspace, options, env)[1], 'archive-retirement-worktree-base-changed')
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    tree = _git(project, options, env, 'ls-tree', '-r', '-z', '--name-only', head, '--', archive)
    c.require(tree.returncode == 0, 'archive-retirement-source-unavailable')
    files = sorted(name.decode('utf-8') for name in tree.stdout.split(b'\0') if name)
    c.require(files and not any(test_file(path) for path in files), 'archive-retirement-paths-invalid')
    c.require(all(any(path == scope or path.startswith(scope + '/') for scope in run.mandate['paths'])
                  for path in files), 'archive-retirement-outside-mandate', 403)
    for source in (project, workspace):
        root = Path(source.root)
        visible = sorted(str(path.relative_to(root)) for path in (root / archive).rglob('*')
                         if not path.is_dir() or path.is_symlink())
        clean = _git(source, options, env, 'diff', '--quiet', '--no-ext-diff', head, '--', archive)
        c.require(visible == files and clean.returncode == 0, 'archive-retirement-source-divergent')
    return {'base': head, 'files': files}


def record_scoped_removal(event):
    from .models import GitSessionIndex

    run = event.run
    files = event.data['worktree']['files']
    with transaction.atomic():
        index = GitSessionIndex.objects.select_for_update().get(
            change_id=run.change_record_id, session_id=run.coding_session_id)
        c.require(index.state in ('OPEN', 'PENDING'), 'archive-retirement-index-protected')
        origin = index.origin
        index.origin = {**origin, 'finished_writes': {
            **origin.get('finished_writes', {}), **dict.fromkeys(files),
        }, 'archive_retirement_removals': sorted(
            set(origin.get('archive_retirement_removals', ())) | set(files))}
        index.save(update_fields=['origin', 'updated'])
        write_state(event, 'WORKTREE_RETIRED', retired=True, statistics='PROJECT_PENDING')


def scoped_projection_pending(run):
    return Event.objects.filter(run=run, kind=EVENT, data__worktree__isnull=False).exclude(
        data__state='COMPLETED', data__statistics='VERIFIED').exclude(
        data__state='REFUSED_NO_EFFECT').exists()


def reconcile_scoped(event, delivery):
    from cab_platform.git_commit_remove import context
    from cab_platform.git_workspaces import project_published_tree
    from cab_platform.session_delivery import _git, _head

    project = delivery.project
    c.require(event.run_id == delivery.run_id and delivery.commit_oid and delivery.plan.get('git_only')
              and delivery.plan.get('scope') == 'change', 'archive-retirement-publication-unverified')
    steps = list(delivery.steps.filter(key__startswith='verify:').values_list('state', flat=True))
    c.require(steps and all(state == 'COMPLETED' for state in steps),
              'archive-retirement-publication-unverified')
    archive = event.data['archive']
    options, env = context(project)
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    with project_guard(project), git_guard():
        c.require(_head(project, options, env)[1] == delivery.commit_oid,
                  'archive-retirement-publication-divergent')
        tree = _git(project, options, env, 'ls-tree', '-r', '-z', delivery.commit_oid, '--', archive)
        c.require(tree.returncode == 0 and not tree.stdout, 'archive-retirement-publication-divergent')
        try:
            if (Path(project.root) / archive).exists() or any(
                not (Path(project.root) / path).is_dir() for path in replacement_paths(event.data['replacement'])
            ):
                projection = project_published_tree(delivery.run, delivery.commit_oid)
                c.require(projection and projection.get('state') == 'SYNCHRONIZED',
                          'archive-retirement-projection-pending')
            paths = [archive, *replacement_paths(event.data['replacement'])]
            check = _git(project, options, env, 'diff', '--quiet', '--no-ext-diff',
                         delivery.commit_oid, '--', *paths)
            c.require(check.returncode == 0 and not os.path.lexists(Path(project.root) / archive),
                      'archive-retirement-projection-pending')
            for path in paths[1:]:
                verified_archive(project, path, completed=True)
        except (c.Refused, OSError, ValueError) as error:
            write_state(event, 'WORKTREE_RETIRED', statistics='PROJECT_PENDING',
                        statistics_error=getattr(error, 'code', type(error).__name__))
            return
        write_state(event, 'RETIRED', statistics='PENDING', publication_commit=delivery.commit_oid)
    with project_guard(project):
        reconcile(event, project)


def reconcile_scoped_publication(delivery):
    events = Event.objects.filter(run=delivery.run, kind=EVENT, data__worktree__isnull=False,
                                  data__state__in=('WORKTREE_RETIRED', 'RETIRED')).order_by('pk')
    for event in events:
        try:
            reconcile_scoped(event, delivery)
        except (c.Refused, OSError, ValueError) as error:
            write_state(event, event.data['state'], statistics_error=getattr(error, 'code', type(error).__name__))


def snapshot(actor, project, run, archive, replacement, *, legacy_recovery=False):
    change = slug(archive)
    replacements = replacement_paths(replacement)
    if run is not None:
        entries = run.mandate.get('archive_retirements', {})
        c.require(archive in entries and entries[archive] == replacement,
                  'archive-retirement-outside-mandate', 403)
        c.require(run.change != change, 'archive-retirement-current-change')
        require_same_run_archive(run, replacements)
    require_idle(project, archive, change)
    workspace = scoped_worktree(run)
    scoped = scoped_archive_files(project, workspace, run, archive) if workspace else None
    review_project = workspace or project
    verified_archive(review_project, archive)
    root = Path(review_project.root)
    archive_digest = inspect_worker(review_project, archive)['digest']
    replacement_digests = {}
    copies = {}
    for path in replacements:
        replacement_id = slug(path)
        c.require(replacement_id != change, 'archive-replacement-invalid', 400)
        c.require(not (root/'openspec/changes'/replacement_id).exists(), 'archive-replacement-not-archived')
        candidates = list((root/'openspec/changes/archive').glob('????-??-??-'+replacement_id))
        c.require(candidates == [root/path], 'archive-replacement-not-archived')
        verified_archive(review_project, path, completed=True)
        replacement_digests[path] = inspect_worker(review_project, path)['digest']
        for origin, report in historical_reports(root, path).items():
            c.require(origin not in copies, 'archive-statistics-history-ambiguous')
            copies[origin] = report
    verify_coverage(review_project, archive, replacements, legacy_recovery=legacy_recovery)
    if run and run.configuration.get('archive_retirement_cleanup') and (root / archive / 'STATISTICS.md').is_file():
        c.require(archive in copies, 'archive-statistics-preservation-required')
    hosted = historical_reports(root, archive)
    c.require(not hosted or archive in copies and all(
        origin in copies and copies[origin]['sha256'] == report['sha256']
        and copies[origin]['manifest_path'] == copies[archive]['manifest_path']
        for origin, report in hosted.items()
    ), 'archive-statistics-history-host-protected')
    expected = {origin: report['path'] for origin, report in hosted.items()}
    if archive in copies:
        expected[archive] = copies[archive]['origin_path']
    if expected:
        state = ProjectStatistics.objects.filter(project=project).first()
        c.require(state is not None and state.inventory_complete
                  and state.sha256 == sgs.file_hash(project, Path(project.root) / 'STATISTICS.md'),
                  'archive-statistics-origin-unverified')
        sources = list(ChangeSource.objects.filter(change__project=project, present=True, archived=True))
        c.require(scoped or set(replacements) <= {source.path for source in sources},
                  'archive-statistics-replacement-unverified')
        historical_entries(project, sources, state.manifest)
        for origin, path in expected.items():
            digest = copies[origin]['sha256']
            c.require(sgs.file_hash(project, Path(project.root) / path) == digest and sum(
                row['path'] == path and row['sha256'] == digest and row['status'] == 'ready'
                for row in state.manifest
            ) == 1, 'archive-statistics-origin-unverified')
    retained = {origin: {key: value for key, value in copies[origin].items() if key != 'content'}
                for origin in expected}
    facts = {'project_id': project.pk, 'archive': archive, 'change': change,
             'replacement': replacement, 'run_id': run.run_id if run else '',
             'archive_digest': archive_digest,
             'replacement_digest': replacement_digests.get(replacements[0]) if len(replacements) == 1 else None}
    if isinstance(replacement, list):
        facts['replacement_digests'] = replacement_digests
    if archive in retained:
        facts['retained_statistics'] = retained.pop(archive)
    if retained:
        facts['retained_contributions'] = list(retained.values())
    if scoped:
        facts['worktree'] = scoped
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
        retained_reports = list(event.data.get('retained_contributions', []))
        if event.data.get('retained_statistics'):
            retained_reports.append(event.data['retained_statistics'])
        for retained in retained_reports:
            c.require(sum(row == retained for row in status.manifest) == 1
                      and sum(row.get('origin_path') == retained['origin_path']
                              for row in status.manifest) == 1,
                      'archive-retirement-retained-statistics-divergent')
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
        'tasks': {'archive'},
        'remove': {'archive', 'replacement', 'request_id', 'preview_digest', 'confirm'},
        'status': {'request_id'},
        'resume': {'request_id'},
        'reconcile': {'request_id', 'preview_digest', 'confirm'},
    }
    c.require(action in fields and 'project_id' in data and set(data) <= allowed | fields[action],
              'archive-retirement-fields-invalid', 400)
    project, run = actor_scope(actor, data, working=action == 'preview', recovery=action == 'reconcile')
    archive = data.get('archive')
    replacement = data.get('replacement', '')
    if action == 'preview':
        return snapshot(actor, project, run, archive, replacement)
    if action == 'tasks':
        slug(archive)
        root = Path(project.root)
        try:
            raw, tasks, completed = archive_tasks(root, archive)
        except (OSError, ValueError, UnicodeError) as error:
            raise c.Refused('archive-coverage-invalid') from error
        return {'archive': archive, 'tasks_sha256': documents.sha(raw),
                'tasks': [{'reference': reference, 'label': label, 'completed': reference in completed}
                          for reference, label in tasks.items()]}
    request_id = c.identifier(data.get('request_id'))
    if action == 'status':
        return read_receipt(record_for(project, request_id), actor, run)
    if action == 'resume' and run is not None:
        event = record_for(project, request_id)
        if event is not None and event.data.get('worktree') and event.data.get('state') in ('WORKTREE_RETIRED','RETIRED'):
            read_receipt(event, actor, run)
            delivery = GitDelivery.objects.filter(run=run, state='COMPLETED').order_by('-pk').first()
            c.require(delivery is not None, 'archive-retirement-publication-unverified')
            reconcile_scoped(event, delivery)
            return read_receipt(event, actor, run)
    with project_guard(project):
        event = record_for(project, request_id)
        if action == 'reconcile':
            return recover_legacy(actor, project, run, event, data)
        if action == 'resume':
            saved = read_receipt(event, actor, run)
            c.require(saved['state'] in ('PREPARED', 'RETIRED', 'COMPLETED'), 'archive-retirement-uncertain')
            if saved['state'] == 'PREPARED':
                with git_guard():
                    with transaction.atomic():
                        Project.objects.select_for_update().get(pk=project.pk)
                        actor_scope(actor, data, working=True)
                        facts = snapshot(actor, project, run, saved['archive'], saved['replacement'])
                        c.require(facts['preview_digest'] == saved['preview_digest'], 'archive-preview-stale')
                    if not dispatch_removal(project, event):
                        return read_receipt(event, actor, run)
                reconcile(event, project)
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
                    data__state__in=('PREPARED', 'UNKNOWN', 'RETIRED', 'WORKTREE_RETIRED'),
                ).exists(), 'archive-retirement-uncertain')
                facts = snapshot(actor, project, run, archive, replacement)
                c.require(facts['preview_digest'] == data.get('preview_digest'), 'archive-preview-stale')
                event = Event.objects.create(project=project, run=run, kind=EVENT, data={
                    **facts, 'actor': actor.pk, 'request_id': request_id, 'state': 'PREPARED',
                    'slot': secrets.token_hex(16), 'retired': False, 'statistics': 'PENDING',
                })
            if not dispatch_removal(project, event):
                return read_receipt(event, actor, run)
        if not event.data.get('worktree'):
            reconcile(event, project)
        return read_receipt(event, actor, run)


def dispatch_removal(project, event, replacement_digest=None):
    facts = event.data
    workspace = scoped_worktree(event.run) if facts.get('worktree') else None
    target = workspace or project
    expected = facts.get('replacement_digests', {})
    if isinstance(facts['replacement'], str) and facts['replacement']:
        expected = {facts['replacement']: replacement_digest or facts['replacement_digest']}
    try:
        c.require(all(inspect_worker(target, path)['digest'] == digest
                      for path, digest in expected.items()), 'archive-preview-stale')
    except c.Refused as error:
        write_state(event, 'REFUSED_NO_EFFECT', error=error.code)
        return False
    write_state(event, 'UNKNOWN', dispatched=True, error=None)
    try:
        result = inspect_worker(target, facts['archive'], {
            'expected': facts['archive_digest'], 'slot': facts['slot'],
        })
        c.require(result.get('removed') is True, 'archive-retirement-uncertain')
    except c.Refused as error:
        write_state(event, 'UNKNOWN', error=error.code)
        return False
    if workspace:
        record_scoped_removal(event)
    else:
        write_state(event, 'RETIRED', retired=True)
    return True


def verified_published_replacement(run, replacement):
    """Tolère le rapport SGS de clôture ajouté au remplacement déjà diffusé."""
    from cab_platform.git_commit_remove import context, run as git
    commit = GitDelivery.objects.filter(run=run, state='COMPLETED').exclude(
        commit_oid='',
    ).order_by('-pk').values_list('commit_oid', flat=True).first()
    c.require(commit and re.fullmatch(r'[0-9a-f]{40,64}', commit), 'archive-preview-stale')
    options, env = context(run.project)
    changed = git(run.project, options, env, 'diff', '--name-only', '-z', '--no-ext-diff',
                  '--no-renames', commit, '--', replacement)
    extra = git(run.project, options, env, 'ls-files', '--others', '-z', '--', replacement)
    report = replacement + '/STATISTICS.md'
    paths = set(changed.stdout.split(b'\0')) | set(extra.stdout.split(b'\0'))
    c.require(changed.returncode == extra.returncode == 0
              and paths <= {b'', report.encode()}, 'archive-preview-stale')
    if report.encode() in paths:
        digest = sgs.file_hash(run.project, Path(run.project.root) / report)
        c.require(digest and StatisticsDocument.objects.filter(
            source__change__project=run.project, source__path=replacement,
            source__present=True, sha256=digest, status='ready',
        ).exists(), 'archive-preview-stale')
    return commit


def recover_legacy(actor, project, run, event, data):
    c.require(actor.role == 'admin' and run is not None, 'administrator-required', 403)
    c.require(event is not None and event.run_id == run.pk, 'archive-retirement-not-found', 404)
    original_actor = Actor.objects.get(pk=event.data['actor'])
    c.require(data.get('confirm') is True and data.get('preview_digest') == event.data['preview_digest'],
              'archive-retirement-confirmation-required', 400)
    if event.data['state'] == 'COMPLETED':
        return read_receipt(event, original_actor, run)
    if event.data['state'] == 'RETIRED':
        reconcile(event, project)
        return read_receipt(event, original_actor, run)
    c.require(event.data['state'] == 'UNKNOWN' and not event.data.get('dispatched')
              and event.data.get('error') == 'archive-retirement-protected' and not event.data['retired'],
              'archive-retirement-uncertain')
    c.require(run.state in RUN_TERMINAL and not run.suspension and c.no_pending(run),
              'archive-retirement-protected')
    with git_guard():
        with transaction.atomic():
            Project.objects.select_for_update().get(pk=project.pk)
            archive = event.data['archive']
            quarantine = Path(project.root) / Path(archive).parent / ('.cab-archive-retirement-' + event.data['slot'])
            c.require(not os.path.lexists(quarantine), 'archive-retirement-uncertain')
            facts = snapshot(original_actor, project, run, archive, event.data['replacement'], legacy_recovery=True)
            unchanged = {key: value for key, value in facts.items()
                         if key not in ('replacement_digest', 'preview_digest')}
            c.require(all(event.data.get(key) == value for key, value in unchanged.items()),
                      'archive-preview-stale')
            commit = None
            if facts['replacement_digest'] != event.data['replacement_digest']:
                commit = verified_published_replacement(run, facts['replacement'])
            # L’ancien refus est conservé avant la première admission de la mutation disque.
            Event.objects.create(project=project, run=run, kind='archive-retirement-reconciled-no-effect', data={
                'request_id': event.data['request_id'], 'receipt': read_receipt(event, original_actor, run),
                'actor': actor.pk, 'archive_digest': facts['archive_digest'], 'publication_commit': commit,
                'verified_replacement_digest': facts['replacement_digest'],
            })
        if not dispatch_removal(project, event, facts['replacement_digest']):
            return read_receipt(event, original_actor, run)
    reconcile(event, project)
    return read_receipt(event, original_actor, run)
