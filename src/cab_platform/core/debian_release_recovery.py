"""Reprise du reçu d’une release Debian GitHub incertaine et absente sur preuves."""

import os
from urllib.parse import quote

from django.db import transaction

from .. import session_delivery as delivery
from ..connector_process import identity
from ..delivery_recovery import admin
from ..forge_publish_artifacts import PUBLICATION_ERRORS, artifact_identity, get_json, local_plan, remote
from ..forge_repository import identity as forge_identity
from ..git_commit_remove import context
from ..preexisting_git import git_guard
from ..publication_identity import checked_asset, download_asset
from . import commands as c
from .models import Event, GitDelivery, GitDeliveryReservation, GitSessionEffect, Maintenance, Operation, Project

ACTIONS = ('inspect_uncertain_debian_release', 'resume_uncertain_debian_release')
ADMISSION = 'delivery-uncertain-debian-release-resumed'
KEY = 'release:GITHUB'
PLAN_KEY = 'debian_release_recovery'


def validate_steps(steps):
    """Photographie des états acquis, sans assimiler une émission à son résultat."""
    state, receipt = steps[KEY]
    progress = receipt.get('progress', {})
    phases = {item['key']: item['state'] for item in progress.get('steps', ())}
    c.require(state == 'UNKNOWN' and receipt.get('executed') is True
              and receipt.get('publisher') == 'cab'
              and receipt.get('error') == 'session-delivery-artifact-publication-unconfirmed'
              and progress.get('kinds') == ['debian']
              and phases.get('debian-release') == 'FAILED'
              and phases.get('debian-retention') == 'PENDING',
              'debian-release-recovery-issue-unproven')
    for key, (state, metadata) in steps.items():
        if key == KEY:
            continue
        if key.startswith('verify:') or key == 'retire':
            valid = state == 'PENDING' and not metadata
        else:
            valid = state == 'COMPLETED'
        c.require(valid, 'debian-release-recovery-steps-divergent', details={'step': key})


def require_absence(client, root, version):
    """Confirme aussi les brouillons, que la route par tag peut masquer."""
    response = client.get(root + '/releases/tags/' + quote(version, safe=''))
    c.require(response.status_code == 404, 'debian-release-recovery-release-unconfirmed',
              details={'http_status': response.status_code})
    batch = 50
    for page in range(1, 41):
        releases, _ = get_json(client, root + '/releases', params={'page': page, 'per_page': batch})
        c.require(isinstance(releases, list) and len(releases) <= batch
                  and all(isinstance(item, dict) and isinstance(item.get('tag_name'), str) for item in releases),
                  'debian-release-recovery-inventory-unconfirmed')
        c.require(all(item['tag_name'] != version for item in releases),
                  'debian-release-recovery-release-present')
        if len(releases) < batch:
            return
    raise c.Refused('debian-release-recovery-inventory-incomplete')


def observed_releases(row, plan, values, packages):
    from ..forge_publish_artifacts import existing, release_assets

    verified = {}
    try:
        for target in plan['forges']:
            forge = target['name']
            c.require(forge_identity(row.project, values, forge) == target['signature'],
                      'debian-release-recovery-forge-divergent')
            with remote(row.project, values, forge) as (client, base, _api, root, *_):
                if forge == 'GITHUB':
                    require_absence(client, root, row.version)
                    verified[forge] = {'release': 'absent'}
                    continue
                route = '/' if forge == 'GITLAB' else '/tags/'
                release = existing(client, root + '/releases' + route + quote(row.version, safe=''))
                c.require(release and release.get('tag_name') == row.version and not release.get('draft'),
                          'debian-release-recovery-acquired-release-divergent')
                assets = release_assets(release, forge)
                digests = []
                for package in packages:
                    matching = [item for item in assets if isinstance(item, dict)
                                and item.get('name') == package['name']]
                    c.require(len(matching) == 1, 'debian-release-recovery-acquired-asset-divergent')
                    digests.append(checked_asset(package, matching[0], lambda asset, size:
                                                   download_asset(client, base, forge, asset, size)))
                verified[forge] = {'assets': digests}
    except PUBLICATION_ERRORS as error:
        if isinstance(error, c.Refused):
            raise
        raise c.Refused('debian-release-recovery-remote-unavailable') from error
    return verified


def snapshot(row, *, previous=None):
    run = row.run
    c.working(run)
    plan = row.plan if previous is None else previous['plan']
    entry = run.configuration.get('stage_protocol', {}).get('current', {})
    gate = entry.get('cab', {})
    c.require(plan.get('debian') and not plan.get('docker') and not plan.get('git_only')
              and not plan.get('defer_releases') and plan.get('project_version_after_commit') is True
              and plan.get('worktree_cleanup', {}).get('state') == 'COMPLETED'
              and list(item['name'] for item in plan['forges']).count('GITHUB') == 1
              and row.state == ('UNKNOWN' if previous is None else 'RUNNING')
              and row.commit_oid and row.tag_oid and row.git_index.state == 'COMMITTED',
              'debian-release-recovery-state-protected')
    c.require(entry.get('stage') == 11 and not entry.get('validated') and gate.get('state') == 'ADMITTED'
              and gate.get('execution_finished') is True and gate.get('reference') == plan.get('publication_ref')
              and gate.get('version') == row.version and gate.get('scope') == plan.get('scope'),
              'debian-release-recovery-stage-divergent')
    c.require(not Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists()
              and not GitDelivery.objects.filter(project_id=row.project_id,
                  state__in=('PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN')).exclude(pk=row.pk).exists()
              and not Operation.objects.filter(run__project_id=row.project_id).exclude(state__in=c.TERMINAL).exists()
              and not GitSessionEffect.objects.filter(run__project_id=row.project_id,
                                                     state__in=('INTENT', 'RUNNING', 'UNKNOWN')).exists()
              and not GitDeliveryReservation.objects.filter(project_id=row.project_id, released__isnull=True)
              .exclude(delivery=row).exists(), 'debian-release-recovery-effects-protected')
    rows = {step.key: step for step in row.steps.order_by('pk')}
    steps = {key: (step.state, step.receipt) for key, step in rows.items()}
    c.require(set(steps) == set(delivery._delivery_keys(plan)) and KEY in steps,
              'debian-release-recovery-steps-divergent')
    if previous is not None:
        c.require(steps[KEY] == ('PENDING', {}), 'debian-release-recovery-steps-divergent')
        steps[KEY] = ('UNKNOWN', previous['receipt'])
    validate_steps(steps)
    commit = steps['commit'][1]
    effect = GitSessionEffect.objects.filter(
        run=run, git_index=row.git_index, state='COMPLETED', request_id=f'delivery-{row.pk}-commit', receipt=commit,
    ).first()
    options, env = context(row.project)
    branch, head = delivery._head(row.project, options, env)
    tag = delivery._git(row.project, options, env, 'rev-parse', '--verify', 'refs/tags/' + row.version)
    index_digest = delivery._index_digest(row.git_index.index_path, row.project.owner_uid)
    c.require(effect is not None and head == commit.get('commit') == row.commit_oid
              and branch == commit.get('branch') == plan['git']['branch']
              and tag.returncode == 0 and tag.stdout.decode('ascii').strip() == row.tag_oid == commit.get('tag_oid')
              and index_digest == commit.get('session_index_digest'), 'debian-release-recovery-local-proof-divergent')
    version_digest = steps['project-version'][1].get('after_sha256')
    source = delivery.file_operation(row.project, {'op': 'env-read'})
    c.require(version_digest and source['digest'] == version_digest
              and (not plan.get('artifact_config_digest')
                   or delivery.configuration_digest(source['content']) == plan['artifact_config_digest']),
              'debian-release-recovery-config-divergent')
    metadata = delivery.artifact_source(row.project, row.version, worktree_env_digest=version_digest,
                                       config_digest=plan.get('artifact_config_digest'),
                                       expected_source_digest=source['digest'])
    values = metadata['values']
    c.require(metadata['state'] == 'ready' and values.get('PROJECT_VERSION') == row.version,
              'debian-release-recovery-config-divergent')
    options = {'delivery_id': row.pk} if plan.get('isolated_artifacts') else {}
    packages = local_plan(row.project, values, version=row.version, **options).get('debian', [])
    c.require(packages and all(item.get('version') == row.version for item in packages),
              'debian-release-recovery-package-unavailable')
    artifact = artifact_identity('debian', packages)
    if options:
        c.require(artifact == steps['build:debian'][1].get('artifact'), 'debian-release-recovery-package-divergent')
    references = [delivery.verify_version(row.project, item['name'], row.version, row.commit_oid, row.tag_oid,
                                          item['signature'], item['branch'], readonly_metadata=values)
                  for item in plan['forges']]
    observed = observed_releases(row, plan, values, packages)
    return {
        'delivery_id': row.pk, 'run_id': run.run_id, 'attempt': entry['attempt'], 'version': row.version,
        'commit': row.commit_oid, 'tag_oid': row.tag_oid, 'commit_effect': effect.pk, 'index_digest': index_digest,
        'plan_digest': c.digest(plan), 'steps_digest': c.digest(steps), 'source_digest': source['digest'],
        'artifact': artifact, 'references': references, 'releases': observed,
    }


def dispatch(actor, data):
    admin(actor)
    inspect = data['action'] == ACTIONS[0]
    fields = {'action', 'project_id', 'run_id', 'delivery_id'}
    if not inspect:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(data['action'] in ACTIONS and set(data) == fields and type(data['delivery_id']) is int,
              'debian-release-recovery-fields-invalid', 400)
    run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False)
    rows = GitDelivery.objects.select_related('project', 'run', 'git_index').filter(run=run, pk=data['delivery_id'])
    if inspect:
        row = rows.first()
        c.require(row is not None, 'debian-release-recovery-not-found', 404)
        proof = snapshot(row)
        return {'proof': proof, 'expected_digest': c.digest(proof), 'effects_issued': False}

    request = c.identifier(data['request_id'])
    reason = data['authorization']
    c.require(isinstance(reason, str) and 20 <= len(reason.strip()) <= 2000,
              'debian-release-recovery-authorization-required', 400)
    fingerprint = c.digest(data)
    with git_guard(), transaction.atomic():
        Project.objects.select_for_update(no_key=True).get(pk=run.project_id)
        c.run_scope(actor, run.run_id, run.project_id, lock=True, owner=False)
        row = rows.select_for_update(of=('self',)).first()
        c.require(row is not None, 'debian-release-recovery-not-found', 404)
        prior = Event.objects.filter(run=run, kind=ADMISSION, data__request_id=request).first()
        if prior is not None:
            c.require(prior.data['fingerprint'] == fingerprint, 'debian-release-recovery-request-conflict')
            return {'receipt': prior.data['proof'], 'delivery': delivery._delivery_view(row)}
        proof = snapshot(row)
        c.require(c.digest(proof) == data['expected_digest'], 'debian-release-recovery-preview-stale')
        executor = identity(os.getpid())
        c.require(executor is not None, 'debian-release-recovery-worker-unavailable')
        step = row.steps.select_for_update().get(key=KEY, state='UNKNOWN')
        recorded = Event.objects.create(project_id=row.project_id, run=run, kind=ADMISSION, data={
            'request_id': request, 'fingerprint': fingerprint, 'authorization': reason, 'authority': actor.pk,
            'proof': proof, 'previous': {'plan': row.plan, 'receipt': step.receipt},
        })
        from ..stage_substeps import phase

        reference = 'publication-debian-release-' + c.digest(request)[:32]
        phase(run, 'publication', reference, 'RUNNING',
              {'delivery_id': row.pk, 'prior': row.plan['publication_ref'], 'release': KEY})
        row.plan = {**row.plan, PLAN_KEY: recorded.pk, 'recovery_publication_ref': reference}
        row.state, row.executor = 'PENDING', executor
        row.save(update_fields=['plan', 'state', 'executor', 'updated'])
        step.state, step.receipt = 'PENDING', {}
        step.save(update_fields=['state', 'receipt', 'updated'])
        transaction.on_commit(lambda: delivery._launch_delivery(row.pk))
        return {'receipt': proof, 'delivery': delivery._delivery_view(row)}


def worker_input(row):
    recorded = Event.objects.filter(pk=row.plan[PLAN_KEY], run=row.run, kind=ADMISSION).first()
    c.require(recorded is not None, 'debian-release-recovery-admission-missing')
    previous = recorded.data['previous']
    original = previous['plan']
    reference = 'publication-debian-release-' + c.digest(recorded.data['request_id'])[:32]
    c.require(row.plan == {**original, PLAN_KEY: recorded.pk, 'recovery_publication_ref': reference},
              'debian-release-recovery-plan-divergent')
    proof = snapshot(row, previous=previous)
    c.require(proof == recorded.data['proof'], 'debian-release-recovery-preview-stale')
    return {**row.plan, 'env_sha256': proof['source_digest'], 'preserve_debian_assets': True}


def recover_pending():
    """Relance uniquement l’admission durable qui n’a pas encore démarré."""
    from ..connector_process import alive

    candidates = GitDelivery.objects.filter(state='PENDING', plan__has_key=PLAN_KEY,
                                            run__state__in=('WORKING', 'FINALIZATION_PENDING'),
                                            run__suspension='').order_by('pk')[:20]
    for row in candidates:
        if alive(row.executor):
            continue
        with transaction.atomic():
            if Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists():
                return
            current = GitDelivery.objects.select_for_update().get(pk=row.pk)
            if (current.state != 'PENDING' or current.executor != row.executor
                    or current.plan.get(PLAN_KEY) != row.plan[PLAN_KEY]):
                continue
            executor = identity(os.getpid())
            if executor is None:
                return
            current.executor = executor
            current.save(update_fields=['executor', 'updated'])
            transaction.on_commit(lambda key=current.pk: delivery._launch_delivery(key))
