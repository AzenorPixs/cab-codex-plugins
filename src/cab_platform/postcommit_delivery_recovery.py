'''Continuation administrative après un interblocage sans émission aval.'''

import os

from django.db import transaction

from . import session_delivery as delivery
from .connector_process import identity
from .core import commands as c
from .core.models import Event, GitDelivery, GitDeliveryReservation, GitSessionEffect, Maintenance
from .core.models import Project, ProjectArtifactBuild, ProjectForgeArtifactPublication
from .delivery_recovery import admin
from .git_commit_remove import context
from .preexisting_git import git_guard
from .undispatched_delivery_recovery import WORKER_INTERRUPTED


ACTIONS = ('inspect_interrupted_postcommit', 'resume_interrupted_postcommit')
RESUMED = 'postcommit-deadlock-resume-admitted'
LOCAL_STEPS = frozenset({'version', 'version-projection', 'commit', 'project-version'})


def verify_interruption(current, observed):
    c.require(observed.get('delivery_id') == current.pk and observed.get('sqlstate') == '40P01'
              and observed.get('plan_digest') == c.digest(current.plan)
              and observed.get('executor') == current.executor and observed.get('active_steps') == [],
              'postcommit-interruption-unproven')


def verify_steps(current, steps):
    by_key = {step['key']: step for step in steps}
    c.require(set(by_key) == set(delivery._delivery_keys(current.plan)) and LOCAL_STEPS <= by_key.keys(),
              'postcommit-steps-divergent')
    for key, step in by_key.items():
        expected = 'COMPLETED' if key in LOCAL_STEPS else 'PENDING'
        c.require(step['state'] == expected and (key in LOCAL_STEPS or not step['receipt']),
                  'postcommit-downstream-dispatched')
    commit = by_key['commit']['receipt']
    version = by_key['project-version']['receipt']
    c.require(commit.get('state') == 'COMPLETED' and commit.get('commit') == current.commit_oid
              and commit.get('tag_oid') == current.tag_oid and commit.get('tag') == current.version
              and version.get('version') == current.version and version.get('verified') is True,
              'postcommit-local-receipts-divergent')
    return commit


def snapshot(current):
    run = current.run
    c.working(run)
    c.require(not run.review and not run.mandate.get('native_frozen_at')
              and current.state == 'UNKNOWN' and current.concurrent
              and current.plan.get('project_version_after_commit') is True
              and current.commit_oid and current.tag_oid and current.git_index.state == 'COMMITTED',
              'postcommit-state-protected')
    entry = run.configuration.get('stage_protocol', {}).get('current', {})
    stage = entry.get('cab', {})
    c.require(entry.get('stage') == 11 and not entry.get('validated')
              and stage.get('state') == 'ADMITTED' and stage.get('execution_finished') is True
              and stage.get('reference') and stage['reference'] == current.plan.get('publication_ref')
              and stage.get('version') == current.version and stage.get('scope') == current.plan.get('scope'),
              'postcommit-stage-divergent')

    interruption = Event.objects.filter(
        run=run, kind=WORKER_INTERRUPTED, data__delivery_id=current.pk, created__gte=current.created,
    ).last()
    c.require(interruption is not None, 'postcommit-interruption-unproven')
    verify_interruption(current, interruption.data)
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
    tag = delivery._git(project, options, env, 'rev-parse', '--verify', 'refs/tags/' + current.version)
    index_digest = delivery._index_digest(current.git_index.index_path, project.owner_uid)
    c.require(branch == commit.get('branch') == current.plan['git']['branch'] and head == current.commit_oid
              and tag.returncode == 0 and tag.stdout.decode('ascii').strip() == current.tag_oid
              and index_digest == commit.get('session_index_digest'),
              'postcommit-local-references-divergent')
    config = delivery.file_operation(project, {'op': 'env-read'})
    version = next(item['receipt'] for item in steps if item['key'] == 'project-version')
    c.require(config['digest'] == version.get('after_sha256')
              and delivery.configuration_digest(config['content']) == current.plan.get('artifact_config_digest'),
              'postcommit-version-divergent')
    return {
        'delivery_id': current.pk, 'run_id': run.run_id, 'stage_attempt': entry['attempt'],
        'state': current.state, 'branch': branch, 'commit': head, 'tag_oid': current.tag_oid,
        'index_digest': index_digest, 'project_version_digest': config['digest'],
        'plan_digest': c.digest(current.plan), 'steps_digest': c.digest(steps), 'commit_effect': effect.pk,
        'interruption_id': interruption.pk, 'interruption_digest': c.digest(interruption.data),
    }


def observe_forges(current):
    plan = current.plan
    observed = delivery.delivery_preflight(
        current.project, current.version, defer_releases=plan.get('defer_releases', False),
        git_only=plan.get('git_only', False), allow_current_version=True, concurrent=True,
    )
    fields = ('name', 'branch', 'remote', 'signature')
    selected = lambda values: [{key: forge[key] for key in fields} for forge in values]
    c.require(selected(observed['forges']) == selected(plan['forges']),
              'postcommit-forge-references-divergent')
    return observed


def _prior(current, request_id, fingerprint):
    event = Event.objects.filter(run=current.run, kind=RESUMED, data__request_id=request_id).first()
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

    before = snapshot(current)
    forges = observe_forges(current)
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
            'interruption_id': before['interruption_id'], 'commit_replayed': False,
        }
        c.event(current.run, RESUMED, {
            'request_id': request_id, 'fingerprint': fingerprint, 'authorization': authorization,
            'authority': actor.pk, 'original_proof': before, 'receipt': receipt,
        })
        current.state = 'PENDING'
        current.executor = executor
        current.plan = {**current.plan, 'resume_committed': True}
        current.save(update_fields=['state', 'executor', 'plan', 'updated'])
        transaction.on_commit(lambda: delivery._launch_delivery(current.pk))
        return {'receipt': receipt, 'delivery': delivery._delivery_view(current), 'replay': False}
