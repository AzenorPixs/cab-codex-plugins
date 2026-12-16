'''Continuation administrative après commit et avant tout effet aval.'''

import os

from django.db import transaction

from . import session_delivery as delivery
from .connector_process import identity
from .core import commands as c
from .core.models import ChangeStageIteration, Event, GitDelivery, GitDeliveryReservation, GitSessionEffect, Maintenance
from .core.models import Project, ProjectArtifactBuild, ProjectForgeArtifactPublication
from .delivery_recovery import admin
from .git_commit_remove import context
from .preexisting_git import git_guard
from .undispatched_delivery_recovery import WORKER_INTERRUPTED


ACTIONS = ('inspect_interrupted_postcommit', 'resume_interrupted_postcommit')
RESUMED = 'postcommit-deadlock-resume-admitted'
PRESERVED_RESUMED = 'postcommit-preserved-resume-admitted'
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


def verify_interruption(current, observed):
    reason = observed.get('code')
    interruption_attested = (isinstance(reason, str) and reason.isidentifier()
                             if current.plan.get('preserve_version') else observed.get('sqlstate') == '40P01')
    c.require(observed.get('delivery_id') == current.pk and interruption_attested
              and observed.get('plan_digest') == c.digest(current.plan)
              and observed.get('executor') == current.executor and observed.get('active_steps') == [],
              'postcommit-interruption-unproven')


def verify_steps(current, steps):
    preserved = current.plan.get('preserve_version') is True
    local = LOCAL_STEPS - {'project-version'} if preserved else LOCAL_STEPS
    by_key = {step['key']: step for step in steps}
    c.require(set(by_key) == set(delivery._delivery_keys(current.plan)) and local <= by_key.keys(),
              'postcommit-steps-divergent')
    for key, step in by_key.items():
        expected = ('SKIPPED' if preserved and key in ('version', 'version-projection')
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
        version = by_key['project-version']['receipt']
        c.require(commit.get('tag_oid') == current.tag_oid and commit.get('tag') == current.version
                  and version.get('version') == current.version and version.get('verified') is True,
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


def snapshot(current):
    run = current.run
    c.working(run)
    plan = current.plan
    preserved = plan.get('preserve_version') is True
    versioned_cleanup = (not preserved and current.state == 'PARTIAL'
                         and plan.get('project_version_after_commit') is True and bool(current.tag_oid))
    supported = ((plan.get('git_only') is True and not plan.get('project_version_after_commit')
                  and not current.tag_oid) if preserved else
                 (versioned_cleanup or current.concurrent and plan.get('project_version_after_commit') is True
                  and current.tag_oid))
    c.require(not run.review and not run.mandate.get('native_frozen_at')
              and (current.state == 'UNKNOWN' or current.state == 'PARTIAL' and (preserved or versioned_cleanup))
              and supported and current.commit_oid
              and current.git_index.state == 'COMMITTED', 'postcommit-state-protected')
    entry = run.configuration.get('stage_protocol', {}).get('current', {})
    stage = entry.get('cab', {})
    c.require(entry.get('stage') == 11 and not entry.get('validated')
              and stage.get('state') == 'ADMITTED' and stage.get('execution_finished') is True
              and stage.get('reference') and stage['reference'] == current.plan.get('publication_ref')
              and stage.get('version') == current.version and stage.get('scope') == current.plan.get('scope'),
              'postcommit-stage-divergent')
    if preserved or versioned_cleanup:
        from .core.models import Lease, Operation
        from .requested_effects import pending
        c.require((versioned_cleanup or stage.get('preserve_version') is True and stage.get('git_only') is True)
                  and (c.revision(run) == plan.get('source_revision') or retired_projection(current))
                  and not Operation.objects.filter(run=run).exclude(state__in=c.TERMINAL).exists()
                  and not Lease.objects.filter(run=run, state='HELD', operation__isnull=False).exists()
                  and not pending(run), 'postcommit-effects-protected')

    if versioned_cleanup:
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
        verify_interruption(current, interruption.data)
        boundary = {'interruption_id': interruption.pk, 'interruption_digest': c.digest(interruption.data)}
    steps = list(current.steps.order_by('pk').values('key', 'state', 'receipt'))
    commit = verify_steps(current, steps)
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
        version = next(item['receipt'] for item in steps if item['key'] == 'project-version')
        c.require(config['digest'] == version.get('after_sha256')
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


def observe_forges(current):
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
    c.require(selected(observed['forges']) == selected(plan['forges']),
              'postcommit-forge-references-divergent')
    return observed


def _prior(current, request_id, fingerprint):
    event = Event.objects.filter(
        run=current.run, kind__in=(RESUMED, PRESERVED_RESUMED), data__request_id=request_id,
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
        forges = observe_forges(current)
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
        receipt = {
            'delivery_id': current.pk, 'request_id': request_id, 'original_state': current.state,
            'commit': current.commit_oid, 'tag_oid': current.tag_oid, 'expected_digest': expected,
            'commit_replayed': False,
            **{name: before[name] for name in ('interruption_id', 'projection_boundary', 'cleanup_boundary', 'versioned_cleanup_boundary') if name in before},
        }
        resumed = PRESERVED_RESUMED if current.plan.get('preserve_version') else RESUMED
        c.event(current.run, resumed, {
            'request_id': request_id, 'fingerprint': fingerprint, 'authorization': authorization,
            'authority': actor.pk, 'original_proof': before, 'receipt': receipt,
        })
        current.state = 'PENDING'
        current.executor = executor
        current.plan = {**current.plan, 'resume_committed': True}
        if 'projection_boundary' in before:
            current.plan['resume_worktree_projection'] = before['projection_boundary']
        if 'publication_ref' in current.plan:
            current.plan['recovery_publication_ref'] = resume_observation(current, request_id)
        current.save(update_fields=['state', 'executor', 'plan', 'updated'])
        transaction.on_commit(lambda: delivery._launch_delivery(current.pk))
        return {'receipt': receipt, 'delivery': delivery._delivery_view(current), 'replay': False}
