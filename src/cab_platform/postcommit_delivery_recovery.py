'''Continuation administrative après commit et avant tout effet aval.'''

from copy import copy
import hashlib
import os
from pathlib import Path
import stat
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory

from django.db import transaction

from . import session_delivery as delivery
from .connector_process import identity
from .core import commands as c
from .core.models import ChangeStageIteration, Event, GitDelivery, GitDeliveryReservation, GitSessionEffect, Maintenance
from .core.models import Actor, GitFileReservation, Project, ProjectArtifactBuild, ProjectForgeArtifactPublication
from .delivery_recovery import admin
from .git_commit_remove import context
from .preexisting_git import git_guard
from .undispatched_delivery_recovery import WORKER_INTERRUPTED


ACTIONS = ('inspect_interrupted_postcommit', 'resume_interrupted_postcommit')
RESUMED = 'postcommit-deadlock-resume-admitted'
PRESERVED_RESUMED = 'postcommit-preserved-resume-admitted'
VERSIONED_PROJECTION_RESUMED = 'postcommit-versioned-projection-resume-admitted'
CLEANUP_LOCK_RESUMED = 'postcommit-cleanup-lock-resume-admitted'
LOCAL_STEPS = frozenset({'version', 'version-projection', 'commit', 'project-version'})


FINAL_RETIREMENT = 'finish-verified-delivery-retirement'


def final_retirement_state(states):
    if (states.get('commit') != 'COMPLETED'
            or any(value not in ('COMPLETED', 'SKIPPED') for key, value in states.items() if key != 'retire')):
        return None
    return {'PENDING': 'retire', 'COMPLETED': 'attest'}.get(states.get('retire'))


def final_retirement_proof(run):
    """Sélectionne la seule action encore admissible après les effets aval vérifiés."""
    step = run.configuration.get('stage_protocol', {}).get('current', {})
    publication = step.get('cab', {})
    c.require(step.get('stage') == 11 and not step.get('validated')
              and publication.get('state') == 'ADMITTED' and publication.get('execution_finished'),
              'postcommit-retirement-stage-divergent')
    current = GitDelivery.objects.filter(run=run, state='UNKNOWN', version=publication.get('version')).select_related(
        'project', 'git_index',
    ).first()
    c.require(current is not None and current.plan.get('publication_ref') == publication.get('reference')
              and current.commit_oid and c.revision(run) == current.plan.get('source_revision'),
              'postcommit-retirement-delivery-divergent')
    steps = dict((item.key, (item.state, item.receipt)) for item in current.steps.all())
    c.require(set(steps) == set(delivery._delivery_keys(current.plan)), 'postcommit-steps-divergent')
    action = final_retirement_state({key: value[0] for key, value in steps.items()})
    c.require(action is not None, 'postcommit-retirement-effects-protected')
    interruption = Event.objects.filter(run=run, kind=WORKER_INTERRUPTED, data__delivery_id=current.pk).last()
    c.require(interruption is not None and interruption.data.get('plan_digest') == c.digest(current.plan)
              and interruption.data.get('executor') == current.executor and interruption.data.get('active_steps') == [],
              'postcommit-interruption-unproven')
    index = current.git_index
    commit = steps['commit'][1]
    c.require(commit.get('commit') == current.commit_oid and (commit.get('tag_oid') or '') == current.tag_oid
              and GitSessionEffect.objects.filter(run=run, git_index=index, state='COMPLETED',
                  request_id=f'delivery-{current.pk}-commit', receipt=commit).exists(),
              'postcommit-local-receipts-divergent')
    c.require(not Maintenance.objects.filter(state__in=('PREPARED','INSTALLING')).exists()
              and not GitDeliveryReservation.objects.filter(delivery=current,released__isnull=True).exists()
              and not GitSessionEffect.objects.filter(git_index=index,state__in=('INTENT','RUNNING','UNKNOWN')).exists(),
              'postcommit-retirement-effects-protected')
    for forge in current.plan['forges']:
        verified = steps['verify:'+forge['name']]
        c.require(verified[0] == 'COMPLETED' and verified[1].get('verified') is True,
                  'postcommit-retirement-forge-unverified')
    if 'verify:package' in steps:
        from re import fullmatch
        package = steps['verify:package'][1]
        c.require(package.get('verified') and fullmatch('[a-f0-9]{64}',package.get('package_sha256','')),
                  'postcommit-retirement-package-unverified')
    retire_id = f'delivery-{current.pk}-retire'
    if action == 'retire':
        c.require(index.state == 'COMMITTED' and not steps['retire'][1]
                  and not GitSessionEffect.objects.filter(run=run,request_id=retire_id).exists(),
                  'postcommit-retirement-effect-exists')
        options, env = context(current.project)
        tag = 'refs/tags/'+current.version if current.tag_oid else None
        if tag:
            target = delivery._git(current.project,options,env,'rev-parse','--verify',tag+'^{commit}')
            real_tag = delivery._git(current.project,options,env,'rev-parse','--verify',tag)
            c.require(target.returncode == real_tag.returncode == 0
                      and target.stdout.decode().strip() == current.commit_oid
                      and real_tag.stdout.decode().strip() == current.tag_oid,'session-delivery-tag-changed')
        else:
            c.require(delivery._head(current.project,options,env)[1] == current.commit_oid,
                      'session-delivery-head-changed')
        keep = delivery._git(current.project,options,env,'rev-parse','--verify',index.keep_ref)
        c.require(keep.returncode == 0 and keep.stdout.decode().strip() == index.keep_oid
                  and delivery._git(current.project,options,
                      {**env,'GIT_INDEX_FILE':index.index_path,'GIT_OPTIONAL_LOCKS':'0'},
                      'diff','--cached','--quiet',index.keep_oid,'--').returncode == 0,
                  'postcommit-retirement-index-divergent')
    else:
        effect = GitSessionEffect.objects.filter(run=run,git_index=index,request_id=retire_id,state='COMPLETED').first()
        c.require(index.state == 'RETIRED' and steps['retire'][1].get('verified') is True
                  and effect is not None and effect.receipt.get('state') == 'COMPLETED'
                  and effect.receipt.get('cleanup_pending') is False,
                  'postcommit-retirement-proof-incomplete')
    return {'action': FINAL_RETIREMENT, 'operation': action, 'delivery_id': current.pk, 'attempt': step['attempt'],
            'commit': current.commit_oid, 'tag_oid': current.tag_oid, 'keep_oid': index.keep_oid,
            'steps_digest': c.digest(steps), 'plan_digest': c.digest(current.plan),
            'interruption_id': interruption.pk}


def _finish_retirement(delivery_id, action):
    from django.db import close_old_connections

    close_old_connections()
    try:
        if action == 'retire':
            delivery._retire_index(delivery_id, reconciled=True)
        delivery.attest_delivery(delivery_id)
        delivery._set_delivery_state(delivery_id,'COMPLETED')
    except Exception as error:
        close_old_connections()
        delivery._set_delivery_state(delivery_id,'UNKNOWN',
            worker_interruption={'code':getattr(error,'code',type(error).__name__)})
    finally:
        close_old_connections()


def resume_final_retirement(run, proof, request_id):
    from threading import Thread

    current = GitDelivery.objects.select_for_update().get(pk=proof['delivery_id'],run=run)
    c.require(all(proof.get(key) == value for key,value in final_retirement_proof(run).items()),
              'run-recovery-preview-stale')
    executor = identity(os.getpid())
    c.require(executor is not None,'session-delivery-worker-unavailable')
    current.state = 'RUNNING'
    current.executor = executor
    current.save(update_fields=['state','executor','updated'])
    transaction.on_commit(lambda: Thread(target=_finish_retirement,args=(current.pk,proof['operation']),
                                         name='cab-resume-delivery-retirement',daemon=True).start())
    return {'state':'ADMITTED','delivery_id':current.pk,'operation':proof['operation'],
            'request_id':request_id}


def scoped_cicd_interruption_candidate(current):
    plan = current.plan
    return (current.state == 'UNKNOWN' and not current.concurrent
            and plan.get('scope') == 'change' and plan.get('worktree_version') is True
            and plan.get('project_version_after_commit') is True
            and not plan.get('git_only') and not plan.get('preserve_version')
            and not plan.get('full_publication_worktree') and bool(current.tag_oid)
            and not plan.get('worktree_cleanup') and not plan.get('workspace_projection'))


def verify_scoped_cicd_interruption(current, observed):
    verify_interruption(current, observed)
    c.require(not GitDeliveryReservation.objects.filter(delivery=current).exclude(
        step__in=LOCAL_STEPS,
    ).exists(), 'postcommit-downstream-dispatched')


def cleanup_lock_candidate(current):
    plan = current.plan
    return (current.state == 'UNKNOWN' and not current.concurrent
            and not plan.get('git_only') and not plan.get('full_publication_worktree')
            and not plan.get('preserve_version') and plan.get('project_version_after_commit') is True
            and bool(current.commit_oid) and bool(current.tag_oid)
            and plan.get('worktree_cleanup', {}).get('state') == 'COMPLETED')


def verify_interruption(current, observed, *, cleanup_lock=False):
    reason = observed.get('code')
    if cleanup_lock:
        # Les travailleurs historiques ne joignaient pas toujours le SQLSTATE à cette exception.
        interruption_attested = reason == 'NotSupportedError' and observed.get('sqlstate') in (None, '0A000')
    elif current.plan.get('preserve_version'):
        interruption_attested = isinstance(reason, str) and reason.isidentifier()
    else:
        interruption_attested = observed.get('sqlstate') == '40P01'
    c.require(observed.get('delivery_id') == current.pk and interruption_attested
              and observed.get('plan_digest') == c.digest(current.plan)
              and observed.get('executor') == current.executor and observed.get('active_steps') == [],
              'postcommit-interruption-unproven')


def attested_forge_steps(current, steps):
    """Sépare les envois déjà vérifiés des destinations encore vierges sous NV."""
    plan = current.plan
    if not (plan.get('git_only') and plan.get('preserve_version') and not current.tag_oid):
        return ()
    completed = set()
    forges = {'forge:' + target['name']: target for target in plan['forges']}
    expected = {*forges, *('verify:' + target['name'] for target in plan['forges'])}
    c.require(expected <= steps.keys(), 'postcommit-steps-divergent')
    for key, target in forges.items():
        step = steps[key]
        if step['state'] != 'COMPLETED':
            continue
        receipt = step['receipt']
        c.require(receipt.get('commit') == current.commit_oid
                  and receipt.get('branch') == target['branch']
                  and receipt.get('previous') == (target['remote'] or None)
                  and receipt.get('tag') is None and receipt.get('tag_oid') is None
                  and receipt.get('verified') is True, 'postcommit-forge-receipt-divergent')
        completed.add(key)

    if not completed:
        return ()
    c.require(not GitDeliveryReservation.objects.filter(
        delivery=current, step__in=forges.keys() - completed,
    ).exists(), 'postcommit-downstream-dispatched')
    verified = set()
    for key, target in forges.items():
        verify_key = 'verify:' + target['name']
        check = steps[verify_key]
        if check['state'] != 'COMPLETED':
            continue
        receipt = check['receipt']
        c.require(completed == forges.keys() and receipt.get('commit') == current.commit_oid
                  and receipt.get('branch') == target['branch'] and receipt.get('tag') is None
                  and receipt.get('verified') is True, 'postcommit-forge-receipt-divergent')
        verified.add(verify_key)
    return tuple(sorted(completed | verified))


def verify_steps(current, steps, *, completed=()):
    preserved = current.plan.get('preserve_version') is True
    version_after_commit = current.plan.get('project_version_after_commit') is True
    full = current.plan.get('full_publication_worktree') is True
    local = LOCAL_STEPS - {'project-version'} if preserved or full and not version_after_commit else LOCAL_STEPS
    by_key = {step['key']: step for step in steps}
    c.require(set(by_key) == set(delivery._delivery_keys(current.plan)) and local <= by_key.keys(),
              'postcommit-steps-divergent')
    for key, step in by_key.items():
        if key in completed:
            continue
        expected = ('SKIPPED' if preserved and key in ('version', 'version-projection')
                    or full and version_after_commit and not delivery.uses_prepared_version(current.plan)
                    and key == 'version-projection'
                    else 'COMPLETED' if key in local else 'PENDING')
        c.require(step['state'] == expected and (key in local or not step['receipt']),
                  'postcommit-downstream-dispatched')
    commit = by_key['commit']['receipt']
    if preserved:
        c.require(not current.tag_oid and commit.get('tag_oid') is None and commit.get('tag') is None
                  and by_key['version']['receipt'] == {
                      'reason': 'NV', 'after_sha256': current.plan['env_sha256'],
                  } and by_key['version-projection']['receipt'] == {'reason': 'NV'},
                  'postcommit-local-receipts-divergent')
    else:
        c.require(commit.get('tag_oid') == current.tag_oid and commit.get('tag') == current.version,
                  'postcommit-local-receipts-divergent')
        if 'project-version' in local:
            version = by_key['project-version']['receipt']
            c.require(version.get('version') == current.version and version.get('verified') is True,
                      'postcommit-local-receipts-divergent')
    c.require(commit.get('state') == 'COMPLETED' and commit.get('commit') == current.commit_oid,
              'postcommit-local-receipts-divergent')
    return commit


def projection_boundary(current):
    """Retient uniquement un arrêt enregistré sur des réservations étrangères."""
    from .git_workspaces import projection_for_delivery, view

    run = current.run
    plan = current.plan
    cleanup = plan.get('worktree_cleanup', {})
    projection = plan.get('workspace_projection', {})
    workspace = view(run)
    c.require(plan.get('git_only') is True and plan.get('preserve_version') is True
              and cleanup.get('state') == 'RETAINED'
              and cleanup.get('reason') == 'git-alignment-projection-unconfirmed'
              and cleanup.get('commit') == projection.get('commit') == projection.get('head') == current.commit_oid
              and workspace.get('state') == 'PREPARED'
              and cleanup.get('branch') == workspace.get('branch')
              and cleanup.get('worktree') == workspace.get('root')
              and projection.get('state') == 'PENDING' and not projection.get('pending'),
              'postcommit-projection-history-divergent')
    conflicts = projection.get('conflicts', [])
    paths = sorted({item['path'] for item in conflicts if item.get('reason') == 'foreign-reservation'})
    c.require(paths and len(paths) == len(conflicts) and set(paths) <= set(projection.get('paths', [])),
              'postcommit-projection-history-divergent')
    phase = ChangeStageIteration.objects.filter(
        run=run, reference=c.digest([run.pk, 'phase', f'worktree-cleanup-{current.pk}']),
        state='FAILED', ended_at__isnull=False, receipt__contains=cleanup,
    ).first()
    evidence = Event.objects.filter(
        run=run, kind='git-worktree-projection-observed', data=projection, created__gte=current.created,
    ).order_by('-pk').first()
    c.require(phase is not None and evidence is not None and evidence.created <= phase.ended_at,
              'postcommit-projection-history-divergent')
    observed = projection_for_delivery(current)
    c.require(not observed.get('conflicts') and not observed.get('reason')
              and observed.get('head') == observed.get('commit') == current.commit_oid
              and observed.get('parent') == projection.get('parent')
              and observed.get('paths') == projection['paths']
              and set(observed.get('pending', [])) <= set(paths),
              'postcommit-projection-still-protected', details={
                  'conflicts': observed.get('conflicts', []), 'reason': observed.get('reason'),
              })
    return {'event_id': evidence.pk, 'cleanup_id': phase.pk, 'paths': paths,
            'commit': current.commit_oid}


def retained_local_projection(current):
    cleanup = current.plan.get('worktree_cleanup', {})
    projection = current.plan.get('workspace_projection', {})
    conflicts = projection.get('conflicts', [])
    return (
        current.state == 'UNKNOWN' and cleanup.get('state') == 'RETAINED'
        and cleanup.get('reason') == 'git-alignment-projection-unconfirmed'
        and projection.get('state') == 'PENDING' and not projection.get('pending')
        and not projection.get('reason') and bool(conflicts)
        and all(item.get('reason') == 'local-edits-protected' for item in conflicts)
    )


def versioned_projection_candidate(current):
    return (not current.plan.get('preserve_version')
            and current.plan.get('project_version_after_commit') is True and bool(current.tag_oid)
            and retained_local_projection(current))


def preserved_projection_candidate(current):
    plan = current.plan
    return (plan.get('scope') == 'change' and plan.get('git_only') is True
            and plan.get('preserve_version') is True and not plan.get('project_version_after_commit')
            and not current.tag_oid and retained_local_projection(current))


def projection_git(current, *argv, data=None):
    options, env = context(current.project)
    result = delivery._git(current.project, options, env, *argv, data=data)
    c.require(result.returncode == 0, 'postcommit-local-projection-git-refused',
              details={'operation': argv[0]})
    return result.stdout


def projection_backup(current, path, captured, local):
    """Conserve les octets bruts dans une ref Git interne, hors des refs publiées."""
    from .git_commit_remove import OID

    key = hashlib.sha256(path.encode()).hexdigest()
    ref = f'refs/cab/projection-preimages/{current.pk}/{key}'
    project = current.project
    options, env = context(project)
    existing = delivery._git(project, options, env, 'rev-parse', '--verify', '--quiet', ref)
    c.require(existing.returncode in (0, 1), 'postcommit-local-projection-backup-unavailable')
    if existing.returncode == 0:
        oid = existing.stdout.decode('ascii').strip()
        c.require(OID.fullmatch(oid), 'postcommit-local-projection-backup-divergent')
        raw = projection_git(current, 'cat-file', 'blob', oid)
        c.require(hashlib.sha256(raw).hexdigest() == captured['sha256'],
                  'postcommit-local-projection-backup-divergent', details={'path': path})
        return raw, ref, oid
    c.require(local is not None, 'postcommit-local-projection-backup-missing', details={'path': path})
    return local, ref, None


def verify_imported_projection(current, path, captured, target_sha):
    from .git_workspaces import view
    from .preexisting_git import fingerprint

    workspace = view(current.run)
    origin = current.git_index.origin
    initial = workspace.get('initial_files', {}).get(path)
    write_preimage = origin.get('git_write_capture', {}).get(path, {}).get('file')
    c.require(workspace.get('state') == 'PREPARED' and initial == captured
              and write_preimage and write_preimage['sha256'] == captured['sha256']
              and path in origin.get('staged_sources', ())
              and path in current.plan['git']['paths']
              and fingerprint(workspace['root'], path)['sha256'] == target_sha,
              'postcommit-local-projection-import-unproven', details={'path': path})


def projection_file(current, conflict, captured, *, apply=False):
    from .preexisting_git import fingerprint

    path = conflict['path']
    project = current.project
    expected = conflict['published']
    base = conflict['before']
    c.require(base and expected and base[0] == expected[0] in ('100644', '100755')
              and conflict['target'] == expected and captured
              and bool(captured['mode'] & stat.S_IXUSR) == (expected[0] == '100755'),
              'postcommit-local-projection-entry-unproven', details={'path': path})
    target = c.safe_path(Path(project.root), path)
    before = fingerprint(project.root, path)
    published = projection_git(current, 'cat-file', 'blob', expected[1])
    target_sha = hashlib.sha256(published).hexdigest()
    original = before == captured
    already_projected = (before['sha256'] == target_sha
                         and all(before[key] == captured[key] for key in ('mode', 'uid', 'gid')))
    c.require(original or already_projected, 'postcommit-local-projection-file-divergent',
              details={'path': path})
    local, ref, oid = projection_backup(current, path, captured, target.read_bytes() if original else None)
    c.require(hashlib.sha256(local).hexdigest() == captured['sha256']
              and fingerprint(project.root, path) == before,
              'postcommit-local-projection-file-divergent', details={'path': path})
    parent = projection_git(current, 'cat-file', 'blob', base[1])
    with TemporaryDirectory(prefix='cab-postcommit-merge-') as tmp:
        names = [str(Path(tmp, name)) for name in ('published', 'parent', 'local')]
        for name, content in zip(names, (published, parent, local), strict=True):
            Path(name).write_bytes(content)
        try:
            merged = subprocess.run(['/usr/bin/git', 'merge-file', '-p', '--', *names],
                                    cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
        except subprocess.TimeoutExpired as error:
            raise c.Refused('postcommit-local-projection-merge-unavailable') from error
    if 1 <= merged.returncode <= 127 and preserved_projection_candidate(current):
        # The qualified worktree already resolved an overlapping edit against
        # the same imported bytes. Check that provenance before reusing it.
        verify_imported_projection(current, path, captured, target_sha)
    else:
        c.require(merged.returncode == 0 and merged.stdout == published,
                  'postcommit-local-projection-merge-divergent', details={'path': path})
    if apply and oid is None:
        oid = projection_git(current, '-c', 'core.fsync=all', 'hash-object', '-w', '--stdin',
                             data=local).decode('ascii').strip()
        projection_git(current, '-c', 'core.fsync=all', 'update-ref', ref, oid, '0' * len(oid))
        _, _, stored = projection_backup(current, path, captured, None)
        c.require(stored == oid, 'postcommit-local-projection-backup-divergent', details={'path': path})
    return {'path': path, 'preimage': captured, 'backup_ref': ref, 'backup_oid': oid,
            'target_sha256': target_sha, 'pending': original}, published


def versioned_projection_boundary(current):
    from .git_workspaces import projection_for_delivery, view

    from .core.models import Lease, Operation
    from .requested_effects import pending

    run = current.run
    c.require(run.mode == 'direct' and run.actor.active and not run.suspension
              and not run.mandate.get('legacy_snapshot_id')
              and not pending(run)
              and not Operation.objects.filter(run=run).exclude(state__in=c.TERMINAL).exists()
              and not Lease.objects.filter(run=run, state='HELD', operation__isnull=False).exists(),
              'postcommit-local-projection-effects-protected')
    plan = current.plan
    cleanup = plan['worktree_cleanup']
    projection = plan['workspace_projection']
    workspace = view(run)
    c.require(workspace.get('state') == 'PREPARED'
              and cleanup.get('worktree') == workspace.get('root')
              and cleanup.get('branch') == workspace.get('branch')
              and cleanup.get('commit') == projection.get('head') == projection.get('commit') == current.commit_oid,
              'postcommit-local-projection-history-divergent')
    conflicts = {item['path']: item for item in projection['conflicts']}
    names = sorted(conflicts)
    c.require(set(names) <= set(projection['paths']) and len(names) == len(projection['conflicts']),
              'postcommit-local-projection-history-divergent')
    phase = ChangeStageIteration.objects.filter(
        run=run, reference=c.digest([run.pk, 'phase', f'worktree-cleanup-{current.pk}']),
        state='FAILED', ended_at__isnull=False, receipt__contains=cleanup,
    ).first()
    evidence = Event.objects.filter(
        run=run, kind='git-worktree-projection-observed', data=projection, created__gte=current.created,
    ).order_by('-pk').first()
    c.require(phase and evidence and evidence.created <= phase.ended_at,
              'postcommit-local-projection-history-divergent')
    c.require(not GitFileReservation.objects.filter(
        project=current.project, path__in=names, active=True,
    ).exclude(git_index_id=current.git_index_id).exists(),
              'postcommit-local-projection-reserved')
    observed = projection_for_delivery(current)
    c.require(not observed.get('pending') and not observed.get('reason')
              and all(observed.get(key) == projection.get(key) for key in ('head', 'commit', 'parent', 'paths'))
              and all(c.digest(conflicts.get(item['path'])) == c.digest(item) for item in observed['conflicts']),
              'postcommit-local-projection-still-protected', details={'conflicts': observed.get('conflicts', [])})
    initial = workspace.get('initial_files', {})
    files = [projection_file(current, conflicts[path], initial.get(path))[0] for path in names]
    c.require({item['path'] for item in files if item['pending']}
              == {item['path'] for item in observed['conflicts']},
              'postcommit-local-projection-proof-changed')
    return {'event_id': evidence.pk, 'cleanup_id': phase.pk, 'files': files}


def apply_versioned_projection(current, boundary):
    from .git_workspaces import projection_for_delivery
    from .preexisting_git import fingerprint

    project = current.project
    conflicts = {item['path']: item for item in current.plan['workspace_projection']['conflicts']}
    prepared = [
        projection_file(current, conflicts[item['path']], item['preimage'], apply=True)
        for item in boundary['files']
    ]
    # Toutes les sauvegardes précèdent le premier remplacement. Un arrêt laisse
    # les refs disponibles pour vérifier aussi les fichiers déjà projetés.
    fresh = versioned_projection_boundary(current)
    c.require(fresh == {**boundary, 'files': [item for item, _ in prepared]},
              'postcommit-local-projection-proof-changed')
    for item, published in prepared:
        if not item['pending']:
            continue
        path, before = item['path'], item['preimage']
        target = c.safe_path(Path(project.root), path)
        candidate = NamedTemporaryFile(dir=target.parent, prefix='.cab-projection-', delete=False)
        try:
            with candidate:
                candidate.write(published)
                candidate.flush()
                if os.geteuid() == 0:
                    os.fchown(candidate.fileno(), before['uid'], before['gid'])
                os.fchmod(candidate.fileno(), before['mode'])
                os.fsync(candidate.fileno())
            c.require(fingerprint(project.root, path) == before,
                      'postcommit-local-projection-file-divergent', details={'path': path})
            os.replace(candidate.name, target)
        finally:
            Path(candidate.name).unlink(missing_ok=True)
        directory = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    observed = projection_for_delivery(current)
    c.require(observed['state'] == 'SYNCHRONIZED' and observed['head'] == current.commit_oid,
              'postcommit-local-projection-still-protected')
    c.event(current.run, 'git-worktree-projection-observed', observed)
    return observed, fresh


def finish_projection(current, boundary):
    from .git_workspaces import projection_for_delivery

    # Les réservations et références peuvent changer après l’aperçu.
    with git_guard(), transaction.atomic():
        current = GitDelivery.objects.select_for_update(of=('self',)).select_related(
            'project', 'run', 'git_index',
        ).get(pk=current.pk)
        c.require(projection_boundary(current) == boundary, 'postcommit-projection-proof-changed')
        result = projection_for_delivery(current, apply=True)
        c.require(result['state'] == 'SYNCHRONIZED' and result['commit'] == boundary['commit'],
                  'postcommit-projection-still-protected')
        current.plan = {**current.plan, 'workspace_projection': result}
        current.plan.pop('resume_worktree_projection')
        current.save(update_fields=['plan', 'updated'])
        c.event(current.run, 'git-worktree-projection-observed', result)


def retained_cleanup_boundary(current):
    """Vérifie la reprise partielle d’un retrait après projection réussie."""
    from .branch_alignment import integrated_report_paths
    from .git_workspaces import projection_for_delivery, view

    run = current.run
    plan = current.plan
    cleanup = plan.get('worktree_cleanup', {})
    projection = plan.get('workspace_projection', {})
    workspace = view(run)
    c.require(cleanup.get('state') == 'RETAINED'
              and cleanup.get('reason') == 'git-alignment-worktree-local-content'
              and workspace.get('state') == 'PREPARED'
              and cleanup.get('commit') == projection.get('commit') == current.commit_oid
              and cleanup.get('worktree') == workspace.get('root')
              and cleanup.get('branch') == workspace.get('branch')
              and projection.get('state') == 'SYNCHRONIZED'
              and projection_for_delivery(current).get('state') == 'SYNCHRONIZED',
              'postcommit-cleanup-history-divergent')
    prior = Event.objects.filter(
        run=run, kind=PRESERVED_RESUMED, data__receipt__delivery_id=current.pk,
        data__receipt__commit=current.commit_oid, data__receipt__projection_boundary__isnull=False,
    ).order_by('-pk').first()
    c.require(prior is not None, 'postcommit-cleanup-history-divergent')
    options, env = context(current.project)
    reports = integrated_report_paths(current, workspace['base'], options, env)
    c.require(reports, 'postcommit-cleanup-reports-unproven')
    return {'admission_id': prior.pk, 'reports': reports}


def versioned_cleanup_boundary(current):
    from .branch_alignment import imported_preimages
    from .git_workspaces import projection_for_delivery, view

    run = current.run
    plan = current.plan
    cleanup = plan.get('worktree_cleanup', {})
    projection = plan.get('workspace_projection', {})
    workspace = view(run)
    c.require(cleanup.get('state') == 'RETAINED'
              and cleanup.get('reason') == 'git-alignment-worktree-local-content'
              and workspace.get('state') == 'PREPARED'
              and cleanup.get('commit') == projection.get('commit') == current.commit_oid
              and cleanup.get('worktree') == workspace.get('root')
              and cleanup.get('branch') == workspace.get('branch')
              and projection.get('state') == 'SYNCHRONIZED'
              and projection_for_delivery(current).get('state') == 'SYNCHRONIZED',
              'postcommit-cleanup-history-divergent')
    phase = ChangeStageIteration.objects.filter(
        run=run, reference=c.digest([run.pk, 'phase', f'worktree-cleanup-{current.pk}']),
        state='FAILED', ended_at__isnull=False, receipt__contains=cleanup,
    ).first()
    proof = Event.objects.filter(
        run=run, kind='git-worktree-projection-observed', data=projection, created__gte=current.created,
    ).order_by('-pk').first()
    c.require(phase is not None and proof is not None and proof.created <= phase.ended_at,
              'postcommit-cleanup-history-divergent')
    options, env = context(current.project)
    imports = imported_preimages(current, workspace['base'], options, env)
    c.require(imports, 'postcommit-imports-unproven')
    return {'cleanup_id': phase.pk, 'projection_id': proof.pk, 'preimages': imports}


def retired_projection(current):
    from .git_workspaces import projection_for_delivery, view

    cleanup = current.plan.get('worktree_cleanup', {})
    if cleanup.get('state') != 'COMPLETED':
        return False
    workspace = view(current.run)
    observed = projection_for_delivery(current)
    return (workspace.get('state') == 'RETIRED'
            and workspace.get('retirement') == current.pk
            and workspace.get('commit') == cleanup.get('commit') == current.commit_oid
            and workspace.get('root') == cleanup.get('worktree')
            and current.plan.get('workspace_projection', {}).get('state') == 'SYNCHRONIZED'
            and observed.get('state') == 'SYNCHRONIZED'
            and observed.get('commit') == observed.get('head') == current.commit_oid)


def cleanup_lock_boundary(current, interruption):
    from .git_workspaces import view

    verify_interruption(current, interruption.data, cleanup_lock=True)
    workspace = view(current.run)
    cleanup = current.plan['worktree_cleanup']
    projection = current.plan.get('workspace_projection', {})
    c.require(retired_projection(current) and workspace.get('branch') == cleanup.get('branch')
              and workspace.get('root') and not os.path.lexists(workspace['root']),
              'postcommit-cleanup-lock-retirement-unproven')
    c.require(Event.objects.filter(run=current.run, kind='git-worktree-projection-observed',
                                  data=projection, created__gte=current.created,
                                  created__lte=interruption.created).exists(),
              'postcommit-cleanup-lock-projection-unproven')
    c.require(not GitDeliveryReservation.objects.filter(delivery=current).exclude(step__in=LOCAL_STEPS).exists(),
              'postcommit-downstream-dispatched')
    return {'interruption_id': interruption.pk, 'interruption_digest': c.digest(interruption.data),
            'cleanup_digest': c.digest(cleanup), 'projection_digest': c.digest(projection)}


def resume_observation(current, request_id):
    """Rattache l’effet restant à un nouveau passage si le précédent est terminal."""
    from .stage_substeps import phase

    original = current.plan['publication_ref']
    previous = current.plan.get('recovery_publication_ref', original)
    reference = c.digest([current.run_id, 'phase', previous])
    if not ChangeStageIteration.objects.filter(run=current.run, reference=reference,
                                                ended_at__isnull=False).exists():
        return previous
    resumed = 'publication-postcommit-' + c.digest(request_id)[:32]
    phase(current.run, 'publication', resumed, 'RUNNING',
          {'delivery_id': current.pk, 'prior': previous, 'commit_replayed': False})
    return resumed


def interrupted_worktree_candidate(current):
    plan = current.plan
    return (current.state == 'UNKNOWN' and plan.get('scope') == 'change'
            and not plan.get('full_publication_worktree') and bool(current.commit_oid)
            and plan.get('worktree_cleanup', {}).get('state') == 'RUNNING'
            and plan.get('workspace_projection', {}).get('state') == 'SYNCHRONIZED')


def interrupted_worktree_boundary(current, interruption):
    from .branch_alignment import SESSION_REF, _shared_workspace, _worktrees, local_heads
    from .git_workspaces import KEY, projection_for_delivery

    c.require(interruption.data.get('sqlstate') == '40P01', 'postcommit-cleanup-interruption-unproven')
    verify_interruption(current, interruption.data)
    run = current.run
    workspace = run.configuration.get(KEY, {})
    cleanup = current.plan['worktree_cleanup']
    projection = current.plan['workspace_projection']
    commit = current.commit_oid
    root, branch = workspace.get('root'), workspace.get('branch', '')
    ref = 'refs/heads/' + branch
    c.require(root and Path(root).is_absolute() and SESSION_REF.fullmatch(ref)
              and workspace.get('state') not in ('RETIRED', 'TRANSFERRED')
              and workspace.get('target') == current.plan['git']['branch']
              and cleanup == {'state': 'RUNNING', 'worktree': root, 'branch': branch, 'commit': commit}
              and not _shared_workspace(run, branch), 'postcommit-cleanup-worktree-divergent')
    c.require(Event.objects.filter(run=run, kind='git-worktree-projection-observed',
                                  data=projection, created__gte=current.created,
                                  created__lte=interruption.created).exists()
              and Event.objects.filter(run=run, kind='run-progress', data__delivery_id=current.pk,
                                       data__phase='CLEANUP', created__gte=current.created,
                                       created__lte=interruption.created).exists(),
              'postcommit-cleanup-provenance-unavailable')
    c.require(not GitDeliveryReservation.objects.filter(delivery=current).exclude(step__in=LOCAL_STEPS).exists(),
              'postcommit-downstream-dispatched')
    options, env = context(current.project)
    trees = _worktrees(current.project, options, env)
    c.require(not os.path.lexists(root) and root not in trees
              and not any(tree.get('branch') == ref for tree in trees.values())
              and ref not in local_heads(current.project, options, env, trees=trees),
              'postcommit-cleanup-retirement-incomplete')
    observed = projection_for_delivery(current)
    c.require(observed.get('state') == projection.get('state') == 'SYNCHRONIZED'
              and observed.get('head') == observed.get('commit') == projection.get('commit') == commit,
              'postcommit-cleanup-projection-divergent')
    retired = {**workspace, 'state': 'RETIRED', 'commit': commit, 'retirement': current.pk}
    source = copy(run)
    source.configuration = {**run.configuration, KEY: retired}
    c.require(c.revision(source) == current.plan['source_revision'],
              'postcommit-cleanup-source-divergent')
    return {'interruption_id': interruption.pk, 'interruption_digest': c.digest(interruption.data),
            'workspace_digest': c.digest(workspace), 'cleanup_digest': c.digest(cleanup),
            'projection_digest': c.digest(projection), 'retired': retired}


def attest_interrupted_worktree(current, boundary):
    from .branch_alignment import _record_cleanup
    from .git_workspaces import KEY

    run = current.run
    run.configuration = {**run.configuration, KEY: boundary['retired']}
    run.save(update_fields=['configuration', 'updated'])
    cleanup = {**current.plan['worktree_cleanup'], 'state': 'COMPLETED', 'reconciled': True}
    current.plan = {**current.plan, 'worktree_cleanup': cleanup,
                    'verified_interrupted_worktree_retirement': boundary}
    _record_cleanup(current, 'COMPLETED', cleanup)


def snapshot(current):
    run = current.run
    c.working(run)
    plan = current.plan
    preserved = plan.get('preserve_version') is True
    workspace = plan.get('publication_workspace', {})
    full_cleanup = (plan.get('full_publication_worktree') is True
                    and workspace.get('state') in ('CLEANING', 'RETAINED')
                    and workspace.get('commit') == current.commit_oid)
    versioned_projection = versioned_projection_candidate(current)
    versioned_cleanup = (not preserved and current.state == 'PARTIAL'
                         and plan.get('project_version_after_commit') is True and bool(current.tag_oid))
    cleanup_lock = cleanup_lock_candidate(current)
    interrupted_retirement = interrupted_worktree_candidate(current)
    scoped_cicd_interruption = scoped_cicd_interruption_candidate(current)
    supported = scoped_cicd_interruption or interrupted_retirement or cleanup_lock or full_cleanup or ((plan.get('git_only') is True and not plan.get('project_version_after_commit')
                  and not current.tag_oid) if preserved else
                 (versioned_projection or versioned_cleanup or current.concurrent and plan.get('project_version_after_commit') is True
                  and current.tag_oid))
    c.require(not run.review and not run.mandate.get('native_frozen_at')
              and (current.state == 'UNKNOWN' or current.state == 'PARTIAL'
                   and (preserved or versioned_cleanup or full_cleanup))
              and supported and current.commit_oid
              and current.git_index.state == 'COMMITTED', 'postcommit-state-protected')
    entry = run.configuration.get('stage_protocol', {}).get('current', {})
    stage = entry.get('cab', {})
    c.require(entry.get('stage') == 11 and not entry.get('validated')
              and stage.get('state') == 'ADMITTED' and stage.get('execution_finished') is True
              and stage.get('reference') and stage['reference'] == current.plan.get('publication_ref')
              and stage.get('version') == current.version and stage.get('scope') == current.plan.get('scope'),
              'postcommit-stage-divergent')
    if preserved or versioned_cleanup or full_cleanup or cleanup_lock or interrupted_retirement or scoped_cicd_interruption:
        from .core.models import Lease, Operation
        from .requested_effects import pending
        c.require((full_cleanup or versioned_cleanup or cleanup_lock or interrupted_retirement
                   or scoped_cicd_interruption and stage.get('git_only') is False
                   and stage.get('preserve_version') is False and stage.get('project_version_after_commit') is True
                   or stage.get('preserve_version') is True and stage.get('git_only') is True)
                  and (full_cleanup or cleanup_lock or interrupted_retirement
                       or c.revision(run) == plan.get('source_revision')
                       or retired_projection(current))
                  and not Operation.objects.filter(run=run).exclude(state__in=c.TERMINAL).exists()
                  and not Lease.objects.filter(run=run, state='HELD', operation__isnull=False).exists()
                  and not pending(run), 'postcommit-effects-protected')

    if full_cleanup:
        c.require(run.stage == 10 and workspace.get('registration') and workspace.get('root'),
                  'postcommit-cleanup-history-divergent')
        boundary = {'publication_workspace_boundary': c.digest(workspace)}
    elif versioned_projection or preserved_projection_candidate(current):
        key = 'versioned_projection_boundary' if versioned_projection else 'preserved_projection_boundary'
        boundary = {key: versioned_projection_boundary(current)}
    elif versioned_cleanup:
        boundary = {'versioned_cleanup_boundary': versioned_cleanup_boundary(current)}
    elif current.state == 'PARTIAL':
        boundary = {'cleanup_boundary': retained_cleanup_boundary(current)}
    elif (preserved and plan.get('worktree_cleanup', {}).get('state') == 'RETAINED'
            and plan.get('workspace_projection', {}).get('state') == 'PENDING'):
        boundary = {'projection_boundary': projection_boundary(current)}
    else:
        interruption = Event.objects.filter(
            run=run, kind=WORKER_INTERRUPTED, data__delivery_id=current.pk, created__gte=current.created,
        ).last()
        c.require(interruption is not None, 'postcommit-interruption-unproven')
        if interrupted_retirement:
            boundary = {'interrupted_worktree_boundary': interrupted_worktree_boundary(current, interruption)}
        elif cleanup_lock:
            boundary = {'cleanup_lock_boundary': cleanup_lock_boundary(current, interruption)}
        else:
            if scoped_cicd_interruption:
                verify_scoped_cicd_interruption(current, interruption.data)
            else:
                verify_interruption(current, interruption.data)
            boundary = {'interruption_id': interruption.pk, 'interruption_digest': c.digest(interruption.data)}
    steps = list(current.steps.order_by('pk').values('key', 'state', 'receipt'))
    completed = attested_forge_steps(current, {step['key']: step for step in steps})
    commit = verify_steps(current, steps, completed=completed)
    if completed:
        boundary['completed_git_steps'] = list(completed)
    effect = GitSessionEffect.objects.filter(
        run=run, request_id=f'delivery-{current.pk}-commit', git_index_id=current.git_index_id,
        state='COMPLETED',
    ).first()
    c.require(effect is not None and effect.receipt == commit, 'postcommit-commit-effect-divergent')
    project = current.project
    c.require(not Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists()
              and not GitDeliveryReservation.objects.filter(delivery=current, released__isnull=True).exists()
              and not GitSessionEffect.objects.filter(
                  run__project=project, state__in=('INTENT', 'RUNNING', 'UNKNOWN'),
              ).exists()
              and not GitDelivery.objects.filter(
                  project=project, state__in=('PENDING', 'RUNNING', 'UNKNOWN', 'PARTIAL'),
              ).exclude(pk=current.pk).exists()
              and not ProjectArtifactBuild.objects.filter(project=project, created__gte=current.created).exists()
              and not ProjectForgeArtifactPublication.objects.filter(
                  project=project, created__gte=current.created,
              ).exists(),
              'postcommit-effects-protected')
    options, env = context(project)
    branch, head = delivery._head(project, options, env)
    index_digest = delivery._index_digest(current.git_index.index_path, project.owner_uid)
    c.require(branch == commit.get('branch') == plan['git']['branch'] and head == current.commit_oid
              and index_digest == commit.get('session_index_digest'), 'postcommit-local-references-divergent')
    config = delivery.file_operation(project, {'op': 'env-read'})
    if preserved:
        c.require(config['digest'] == plan['env_sha256'], 'postcommit-version-divergent')
    else:
        tag = delivery._git(project, options, env, 'rev-parse', '--verify', 'refs/tags/' + current.version)
        c.require(tag.returncode == 0 and tag.stdout.decode('ascii').strip() == current.tag_oid,
                  'postcommit-local-references-divergent')
        if full_cleanup and not plan.get('project_version_after_commit'):
            version_digest = plan['env_sha256']
        else:
            version = next(item['receipt'] for item in steps if item['key'] == 'project-version')
            version_digest = version.get('after_sha256')
        c.require(config['digest'] == version_digest
                  and (not current.concurrent or delivery.configuration_digest(config['content'])
                       == plan.get('artifact_config_digest')),
                  'postcommit-version-divergent')
    return {
        'delivery_id': current.pk, 'run_id': run.run_id, 'stage_attempt': entry['attempt'],
        'state': current.state, 'branch': branch, 'commit': head, 'tag_oid': current.tag_oid,
        'index_digest': index_digest, 'project_version_digest': config['digest'],
        'plan_digest': c.digest(current.plan), 'steps_digest': c.digest(steps), 'commit_effect': effect.pk,
        **boundary,
    }


def observe_forges(current, completed=()):
    plan = current.plan
    preserved = plan.get('preserve_version') is True
    observed = delivery.delivery_preflight(
        current.project, current.version, defer_releases=plan.get('defer_releases', False),
        git_only=plan.get('git_only', False), preserve_version=preserved,
        allow_current_version=True, concurrent=current.concurrent,
    )
    fields = ('name', 'branch', 'remote', 'signature') + (('tag_snapshot',) if preserved else ())
    c.require(all(item.get('tag_snapshot') for item in plan['forges']) if preserved else True,
              'postcommit-forge-references-divergent')
    selected = lambda values: [{key: forge[key] for key in fields} for forge in values]
    expected = [{**target, 'remote': current.commit_oid}
                if 'forge:' + target['name'] in completed else target for target in plan['forges']]
    c.require(selected(observed['forges']) == selected(expected),
              'postcommit-forge-references-divergent')
    return observed


def _prior(current, request_id, fingerprint):
    event = Event.objects.filter(
        run=current.run, kind__in=(RESUMED, PRESERVED_RESUMED, VERSIONED_PROJECTION_RESUMED, CLEANUP_LOCK_RESUMED),
        data__request_id=request_id,
    ).first()
    if event is None:
        return None
    c.require(event.data['fingerprint'] == fingerprint, 'postcommit-request-conflict')
    current.refresh_from_db()
    return {'receipt': event.data['receipt'], 'delivery': delivery._delivery_view(current), 'replay': False}


def dispatch(actor, data):
    admin(actor)
    inspect = data['action'] == ACTIONS[0]
    fields = {'action', 'project_id', 'run_id', 'delivery_id'}
    if not inspect:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(data['action'] in ACTIONS and set(data) == fields and type(data['delivery_id']) is int,
              'postcommit-fields-invalid', 400)
    run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False)
    current = GitDelivery.objects.select_related('project', 'run', 'git_index').filter(
        pk=data['delivery_id'], run=run,
    ).first()
    c.require(current is not None, 'postcommit-delivery-not-found', 404)
    if not inspect:
        request_id = c.identifier(data['request_id'])
        authorization = data['authorization']
        c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
                  'postcommit-authorization-required', 400)
        fingerprint = c.digest(data)
        prior = _prior(current, request_id, fingerprint)
        if prior is not None:
            return prior

    try:
        before = snapshot(current)
        forges = observe_forges(current, before.get('completed_git_steps', ()))
    except c.Refused:
        if not inspect:
            prior = _prior(current, request_id, fingerprint)
            if prior is not None:
                return prior
        raise
    expected = c.digest({'local': before, 'preflight': forges})
    if inspect:
        return {'proof': before, 'forges': [
            {key: item[key] for key in ('name', 'branch', 'remote')} for item in forges['forges']
        ], 'expected_digest': expected, 'effects_issued': False}

    with git_guard(), transaction.atomic():
        Project.objects.select_for_update(no_key=True).get(pk=run.project_id)
        c.run_scope(actor, run.run_id, run.project_id, owner=False, lock=True)
        current = GitDelivery.objects.select_for_update(of=('self',)).select_related(
            'project', 'run', 'git_index',
        ).get(pk=current.pk)
        prior = _prior(current, request_id, fingerprint)
        if prior is not None:
            return prior
        c.require(snapshot(current) == before and data['expected_digest'] == expected,
                  'postcommit-recovery-snapshot-divergent')
        executor = identity(os.getpid())
        c.require(executor is not None, 'postcommit-worker-unavailable')
        projection_key = ('preserved_projection_boundary' if current.plan.get('preserve_version')
                          else 'versioned_projection_boundary')
        if projection_key in before:
            projected, verified = apply_versioned_projection(current, before[projection_key])
            current.plan = {**current.plan, 'workspace_projection': projected,
                            'verified_local_projection_resume': request_id}
            c.require(c.revision(current.run) == current.plan.get('source_revision'),
                      'postcommit-local-projection-source-divergent')
        if 'interrupted_worktree_boundary' in before:
            attest_interrupted_worktree(current, before['interrupted_worktree_boundary'])
        receipt = {
            'delivery_id': current.pk, 'request_id': request_id, 'original_state': current.state,
            'commit': current.commit_oid, 'tag_oid': current.tag_oid, 'expected_digest': expected,
            'commit_replayed': False,
            **{name: before[name] for name in ('interruption_id', 'projection_boundary', 'cleanup_boundary',
                                              'versioned_cleanup_boundary', 'publication_workspace_boundary',
                                              'cleanup_lock_boundary', 'interrupted_worktree_boundary',
                                              'completed_git_steps') if name in before},
        }
        resumed = PRESERVED_RESUMED if current.plan.get('preserve_version') else RESUMED
        if projection_key in before:
            receipt[projection_key] = verified
            if projection_key == 'versioned_projection_boundary':
                resumed = VERSIONED_PROJECTION_RESUMED
        if 'cleanup_lock_boundary' in before:
            resumed = CLEANUP_LOCK_RESUMED
        c.event(current.run, resumed, {
            'request_id': request_id, 'fingerprint': fingerprint, 'authorization': authorization,
            'authority': actor.pk, 'original_proof': before, 'receipt': receipt,
        })
        current.state = 'PENDING'
        current.executor = executor
        current.plan = {**current.plan, 'resume_committed': True}
        if 'cleanup_lock_boundary' in before:
            current.plan['verified_cleanup_lock_resume'] = request_id
        if 'completed_git_steps' in before:
            current.plan['verified_git_progress'] = before['completed_git_steps']
        if 'projection_boundary' in before:
            current.plan['resume_worktree_projection'] = before['projection_boundary']
        if 'publication_ref' in current.plan:
            current.plan['recovery_publication_ref'] = resume_observation(current, request_id)
        current.save(update_fields=['state', 'executor', 'plan', 'updated'])
        transaction.on_commit(lambda: delivery._launch_delivery(current.pk))
        return {'receipt': receipt, 'delivery': delivery._delivery_view(current), 'replay': False}


def recover_versioned_projections():
    """Réconcilie les preuves postcommit locales et les envois Git attestés."""
    actor = Actor.objects.filter(pk='system-admin', active=True, uid=0, role='admin').first()
    if actor is None:
        return
    from django.db.models import Q

    candidates = GitDelivery.objects.filter(
        Q(plan__workspace_projection__state='PENDING',
          plan__worktree_cleanup__reason='git-alignment-projection-unconfirmed',
          plan__project_version_after_commit=True)
        | Q(plan__recover_attested_forges=True, steps__key__startswith='forge:', steps__state='COMPLETED'),
        state='UNKNOWN', run__state__in=('WORKING', 'FINALIZATION_PENDING'), run__suspension='',
    ).select_related('run', 'project', 'git_index').distinct().order_by('updated', 'pk')
    for current in candidates.iterator():
        git_progress = current.plan.get('recover_attested_forges') is True
        if not (git_progress or versioned_projection_candidate(current)):
            continue
        kind = 'git-progress' if git_progress else 'versioned-projection'
        request = {'project_id': current.project_id, 'run_id': current.run.run_id, 'delivery_id': current.pk}
        try:
            preview = dispatch(actor, {**request, 'action': ACTIONS[0]})
            identity = (f'{current.pk}-{preview["proof"]["steps_digest"][:16]}'
                        if git_progress else str(current.pk))
            dispatch(actor, {
                **request, 'action': ACTIONS[1], 'request_id': f'auto-{kind}-{identity}',
                'expected_digest': preview['expected_digest'],
                'authorization': 'Politique CAB de reprise automatique sur projection Git attestée.',
            })
        except (c.Refused, OSError) as error:
            diagnostic = {'delivery_id': current.pk, 'reason': getattr(error, 'code', type(error).__name__)}
            if isinstance(error, c.Refused) and error.details and 'path' in error.details:
                diagnostic['path'] = error.details['path']
            event_kind = kind + '-recovery-protected'
            last = Event.objects.filter(run=current.run, kind=event_kind,
                                        data__delivery_id=current.pk).order_by('-pk').first()
            if last is None or last.data != diagnostic:
                c.event(current.run, event_kind, diagnostic)

    # Une admission durable peut survivre à la chute du superviseur avant son
    # callback. Le worker réclame PENDING sous verrou avant toute exécution.
    admitted = GitDelivery.objects.filter(
        Q(plan__has_key='verified_local_projection_resume') | Q(plan__has_key='verified_cleanup_lock_resume')
        | Q(plan__has_key='verified_interrupted_worktree_retirement') | Q(plan__has_key='verified_git_progress'),
        state='PENDING', run__state__in=('WORKING', 'FINALIZATION_PENDING'), run__suspension='',
        plan__resume_committed=True,
    )
    from .connector_process import alive

    for current in admitted.iterator():
        if not alive(current.executor):
            with transaction.atomic():
                row = GitDelivery.objects.select_for_update().filter(pk=current.pk, state='PENDING').first()
                if row is None or row.executor != current.executor or alive(row.executor):
                    continue
                executor = identity(os.getpid())
                if executor is not None:
                    row.executor = executor
                    row.save(update_fields=['executor', 'updated'])
                    transaction.on_commit(lambda key=row.pk: delivery._launch_delivery(key))
