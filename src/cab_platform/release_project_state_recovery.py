"""Reprise administrative d’une release arrêtée avant émission."""

import base64
import os
from pathlib import Path
import re

from django.db import transaction
from django.utils.dateparse import parse_datetime

from . import session_delivery as delivery
from .connector_process import identity
from .core import commands as c
from .core.models import (
    Event, GitDelivery, GitDeliveryReservation, GitSessionEffect, Lease,
    Operation, Project, ProjectArtifactBuild, ProjectForgeArtifactPublication,
)
from .delivery_recovery import admin
from .forge_publish_artifacts import (
    DIGEST, PUBLICATION_ERRORS, PublicationProgress, artifact_identity, confirm_forge_docker,
    confirm_gitlab_registry, docker_registry, local_plan, registry_digest, registry_login, remote,
)
from .forge_repository import identity as forge_identity
from .git_commit_remove import context
from .preexisting_git import git_guard
from .project_metadata import PROJECT_STATE, PROJECT_STATES, read_metadata


ACTIONS = ('inspect_project_state_release', 'resume_project_state_release')
RECORDED = 'delivery-project-state-release-resumed'
DRIFT = 'session-delivery-config-changed'
SHA256 = re.compile(r'[0-9a-f]{64}')


def configuration_proof(content, state, frozen_digest):
    """Inverse la ligne canonique sans modifier le fichier ni exposer ses octets."""
    c.require(state in PROJECT_STATES and isinstance(frozen_digest, str)
              and SHA256.fullmatch(frozen_digest), 'release-project-state-proof-invalid')
    raw = base64.b64decode(content, validate=True)
    suffix = f'{PROJECT_STATE}={state}\n'.encode('ascii')
    c.require(raw.endswith(suffix), 'release-project-state-assignment-divergent')
    before = raw[:-len(suffix)]
    candidates = [before]
    if before.endswith(b'\n'):
        candidates.append(before[:-1])
    matching = []
    for candidate in candidates:
        if re.search(rb'^\s*PROJECT_STATE\s*=', candidate, re.MULTILINE):
            continue
        newline = b'\n' if candidate and not candidate.endswith(b'\n') else b''
        if candidate + newline + suffix != raw:
            continue
        if delivery.configuration_digest(base64.b64encode(candidate)) == frozen_digest:
            matching.append(candidate)
    c.require(len(matching) == 1, 'release-project-state-configuration-divergent')
    return delivery.configuration_digest(content)


def preservation_markers(intent_id):
    return {'intent_id': intent_id, 'original_receipt_preserved': True}


def matching_markers(receipt, intent_id):
    return (intent_id is not None and type(receipt.get('intent_id')) is int
            and receipt['intent_id'] == intent_id and receipt.get('original_receipt_preserved') is True)


def failure_time(step, intent_id=None):
    c.require(step.state == 'FAILED', 'release-project-state-step-divergent')
    receipt = step.receipt
    if 'intent_id' in receipt or 'original_receipt_preserved' in receipt:
        c.require(matching_markers(receipt, intent_id), 'release-project-state-effect-protected')
        receipt = {key: value for key, value in receipt.items() if key not in preservation_markers(intent_id)}
    c.require(set(receipt) <= {'blocked_by', 'publisher', 'error', 'progress'}
              and receipt.get('blocked_by') is None and receipt.get('publisher') == 'cab'
              and receipt.get('error') == DRIFT, 'release-project-state-effect-protected')
    progress = receipt.get('progress', {})
    steps = progress.get('steps', [])
    pristine = PublicationProgress(('docker',)).snapshot()
    c.require(set(progress) == set(pristine) and progress['kinds'] == pristine['kinds']
              and len(steps) == len(pristine['steps'])
              and steps[1:] == pristine['steps'][1:],
              'release-project-state-effect-protected')
    config = steps[0]
    c.require(config.get('key') == 'configuration' and config.get('state') == 'FAILED'
              and config.get('error') == DRIFT and config.get('details') == {}
              and isinstance(config.get('at'), str), 'release-project-state-step-divergent')
    try:
        at = parse_datetime(config['at'])
    except ValueError:
        at = None
    c.require(at is not None and at.tzinfo is not None and at <= step.updated,
              'release-project-state-step-divergent')
    return at


def automatic_event(row, failed_at):
    events = list(Event.objects.filter(
        project_id=row.project_id, created__gte=row.created,
        kind__in=('project-state-initialized', 'project-state-transition-recorded', 'project-state-advanced'),
    ).order_by('pk')[:2])
    c.require(len(events) == 1, 'release-project-state-event-ambiguous')
    event = events[0]
    data = event.data
    c.require(event.run_id is None and event.kind == 'project-state-initialized'
              and row.created < event.created < failed_at
              and set(data) == {'state', 'observation', 'automatic'}
              and data.get('automatic') is True and data.get('state') in PROJECT_STATES
              and isinstance(data.get('observation'), str) and SHA256.fullmatch(data['observation']),
              'release-project-state-event-unproven')
    return event


def configuration(row, event):
    snapshot = delivery.file_operation(row.project, {'op': 'env-read'})
    normalized = configuration_proof(snapshot['content'], event.data['state'],
                                     row.plan.get('artifact_config_digest'))
    metadata = read_metadata(row.project.root, with_digest=True)
    values = metadata['values']
    c.require(metadata['state'] == 'ready' and snapshot['digest'] == metadata['source_digest']
              and values.get(PROJECT_STATE) == event.data['state']
              and values.get('PROJECT_ID') == row.project.identifier == Path(row.project.root).name,
              'release-project-state-configuration-divergent')
    return snapshot['digest'], normalized, values


def acquired_manifest(project, values, forge, release, artifact):
    """Relit le manifeste versionné sur une destination dont le reçu est acquis."""
    try:
        with remote(project, values, forge) as (_client, base, _api, _root, owner, repo, token, public):
            registry = docker_registry(base, forge, public, values)
            repository = (owner + '/' + repo).lower()
            tag = artifact['tag']
            compatibility = release['progress'].get('docker_compatibility', {})
            if forge == 'GITLAB' and (expected := compatibility.get('published_digest')):
                c.require(isinstance(expected, str) and DIGEST.fullmatch(expected),
                          'release-project-state-artifact-divergent')
                confirm_gitlab_registry(base, registry, repository, owner.rsplit('/', 1)[-1],
                                       token, (tag,), artifact['image_id'], platform_digest=expected)
                return expected
            with registry_login(registry, owner, token) as (args, _env):
                remote_name = registry + '/' + repository
                digest = registry_digest(args, remote_name, tag)
                confirm_forge_docker(args, base, registry, owner, repo, forge, token,
                                     (tag,), artifact['image_id'])
                c.require(registry_digest(args, remote_name, tag) == digest,
                          'release-project-state-artifact-divergent')
                return digest
    except PUBLICATION_ERRORS as error:
        raise c.Refused('release-project-state-acquired-image-unconfirmed', 409) from error


def native_resume(row, commit):
    """Relie les marqueurs à l’admission et au démarrage observés de la reprise native."""
    if 'intent_id' not in commit:
        return None
    intent_id = commit['intent_id']
    c.require(type(intent_id) is int and intent_id > 0
              and row.plan.get('recovery_intent', intent_id) == intent_id,
              'release-project-state-native-resume-unproven')
    events = Event.objects.filter(project_id=row.project_id, run=row.run)
    admitted = events.filter(pk=intent_id, kind='session-effect-admitted').first()
    starts = list(events.filter(kind='session-postcommit-recovery-started', data__intent_id=intent_id)[:2])
    c.require(admitted is not None and len(starts) == 1, 'release-project-state-native-resume-unproven')
    started = starts[0]
    request = admitted.data.get('request', {})
    observed = admitted.data.get('observed', {})
    original = started.data.get('original', {})
    c.require(request.get('kind') == observed.get('kind') == 'resume'
              and request.get('mode') == observed.get('mode') == 'recovery'
              and request.get('project_id') == row.project_id and request.get('run_id') == row.run.run_id
              and request.get('delivery_id') == original.get('delivery_id') == row.pk
              and observed.get('version') == original.get('version') == row.version
              and request.get('version') in (None, '', row.version)
              and request.get('request_id') == admitted.data.get('request_id')
              and bool(request.get('request_id'))
              and observed.get('delivery') == original
              and original.get('commit') and original['commit'] != row.commit_oid
              and original.get('tag_oid')
              and row.created <= admitted.created <= started.created and admitted.pk < started.pk,
              'release-project-state-native-resume-unproven')
    return admitted, started


def prove_commit(row, commit, event, resumed):
    c.require(commit.get('commit') == row.commit_oid and commit.get('tag_oid') == row.tag_oid,
              'release-project-state-commit-unproven')
    effects = GitSessionEffect.objects.filter(run=row.run, git_index_id=row.git_index_id, state='COMPLETED')
    if resumed is None:
        c.require(effects.filter(request_id=f'delivery-{row.pk}-commit', receipt=commit).exists(),
                  'release-project-state-commit-unproven')
        return {}
    admitted, started = resumed
    receipt = {key: value for key, value in commit.items() if key != 'intent_id'}
    effect = effects.filter(request_id=f'EFFECT-{admitted.pk}', receipt=receipt).first()
    c.require(effect is not None and started.created <= effect.created <= effect.updated < event.created,
              'release-project-state-commit-unproven')
    return {'native_resume': {
        'intent_id': admitted.pk, 'request_id': admitted.data['request_id'],
        'admission_digest': c.digest(admitted.data), 'started_event': started.pk,
        'started_digest': c.digest(started.data), 'commit_effect': effect.pk,
    }}


def observe_identity(row, values, steps, release_key):
    project = row.project
    plan = row.plan
    commit = steps['commit'].receipt
    options, env = context(project)
    branch, head = delivery._head(project, options, env)
    tag = delivery._git(project, options, env, 'rev-parse', '--verify', 'refs/tags/' + row.version)
    c.require(branch == commit.get('branch') == plan['git']['branch'] and head == row.commit_oid
              and tag.returncode == 0 and tag.stdout.decode('ascii').strip() == row.tag_oid
              and delivery._index_digest(row.git_index.index_path, project.owner_uid)
              == commit.get('session_index_digest'), 'release-project-state-local-references-divergent')
    build = steps['build:docker'].receipt
    artifact = build.get('artifact')
    selected = local_plan(project, values, version=row.version, delivery_id=row.pk).get('docker')
    c.require(build.get('source_commit') == row.commit_oid and build.get('exit_code') == 0
              and artifact and artifact.get('tag') == row.version and selected
              and artifact_identity('docker', selected) == artifact,
              'release-project-state-artifact-divergent')
    observed = {}
    acquired = {}
    for target in plan['forges']:
        forge = target['name']
        c.require(forge_identity(project, values, forge) == target['signature']
                  and (forge != 'GITLAB' or values.get('REMOTE_GITLAB_REGISTRY', '') == target.get('registry')),
                  'release-project-state-target-divergent')
        release = steps['release:' + forge].receipt
        if 'release:' + forge != release_key:
            confirmed = any(step.get('key') == 'docker-confirm' and step.get('state') == 'COMPLETED'
                            for step in release.get('progress', {}).get('steps', []))
            c.require(confirmed and release.get('publisher') == 'cab'
                      and release.get('version') == release.get('tag') == row.version
                      and release.get('exit_code') == 0, 'release-project-state-acquired-release-unproven')
            acquired[forge] = acquired_manifest(project, values, forge, release, artifact)
        observed[forge] = delivery.verify_version(
            project, forge, row.version, row.commit_oid, row.tag_oid, target['signature'], target['branch'],
            readonly_metadata=values,
        )
    return {'artifact': artifact, 'references': observed, 'acquired_manifests': acquired}


def protection(row):
    run = row.run
    c.working(run)
    from .project_artifacts import ACTIVE as FACTORY_ACTIVE
    from .requested_effects import pending

    project = row.project_id
    c.require(not run.review and not run.mandate.get('native_frozen_at')
              and not run.mandate.get('legacy_snapshot_id')
              and not GitDelivery.objects.filter(
                  project_id=project, state__in=('PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN'),
              ).exclude(pk=row.pk).exists()
              and not GitDeliveryReservation.objects.filter(
                  project_id=project, released__isnull=True,
              ).exclude(delivery=row).exists()
              and not GitSessionEffect.objects.filter(
                  run__project_id=project, state__in=('INTENT', 'RUNNING', 'UNKNOWN'),
              ).exists()
              and not Operation.objects.filter(run=run).exclude(state__in=c.TERMINAL).exists()
              and not Lease.objects.filter(run=run, state='HELD', operation__isnull=False).exists()
              and not ProjectArtifactBuild.objects.filter(project_id=project, state__in=FACTORY_ACTIVE).exists()
              and not ProjectForgeArtifactPublication.objects.filter(
                  project_id=project, state__in=FACTORY_ACTIVE,
              ).exists() and not pending(run), 'release-project-state-concurrency-protected')


def snapshot(row):
    protection(row)
    plan = row.plan
    c.require(row.state == 'PARTIAL' and row.commit_oid and row.tag_oid
              and row.git_index.state == 'COMMITTED' and row.project_id == row.run.project_id
              and plan.get('scope') == 'project' and plan.get('docker') is True
              and plan.get('debian') is False and plan.get('isolated_artifacts') is True
              and not plan.get('defer_releases') and not plan.get('release_project_state_recovery')
              and not plan.get('waiting_step'), 'release-project-state-delivery-ineligible')
    entry = row.run.configuration.get('stage_protocol', {}).get('current', {})
    stage = entry.get('cab', {})
    c.require(entry.get('stage') == 11 and not entry.get('validated')
              and stage.get('state') == 'ADMITTED' and stage.get('delivery_id', row.pk) == row.pk
              and stage.get('version') == row.version and stage.get('scope') == 'project'
              and stage.get('source_revision') == plan.get('source_revision')
              and stage.get('reference') and stage['reference'] == plan.get('publication_ref'),
              'release-project-state-passage-divergent')
    steps = {step.key: step for step in row.steps.order_by('pk')}
    releases = {'release:' + target['name'] for target in plan['forges']}
    c.require(set(steps) == set(delivery._delivery_keys(plan)) and len(releases) >= 2,
              'release-project-state-forges-divergent')
    failed = [key for key in releases if steps[key].state == 'FAILED']
    c.require(len(failed) == 1, 'release-project-state-step-divergent')
    key = failed[0]
    commit = steps['commit'].receipt
    resumed = native_resume(row, commit)
    intent_id = resumed[0].pk if resumed else None
    for name, step in steps.items():
        if name == key:
            continue
        if name.startswith('verify:') or name == 'retire':
            metadata = step.receipt
            pending = not metadata or (matching_markers(metadata, intent_id)
                                        and metadata == preservation_markers(intent_id))
            ok = step.state == 'PENDING' and pending
        elif name in ('version', 'version-projection', 'project-version'):
            ok = step.state in ('COMPLETED', 'SKIPPED')
        else:
            ok = step.state == 'COMPLETED'
        c.require(ok, 'release-project-state-step-divergent')
    for reservation in GitDeliveryReservation.objects.filter(delivery=row, step=key):
        intent = reservation.intent
        c.require(reservation.released is not None and set(intent) == {'version', 'plan_digest'}
                  and intent['version'] == row.version and isinstance(intent['plan_digest'], str)
                  and SHA256.fullmatch(intent['plan_digest']), 'release-project-state-effect-protected')
    event = automatic_event(row, failure_time(steps[key], intent_id))
    commit_proof = prove_commit(row, commit, event, resumed)
    source_digest, normalized, values = configuration(row, event)
    identities = observe_identity(row, values, steps, key)
    return {
        'project_id': row.project_id, 'run_id': row.run.run_id, 'delivery_id': row.pk,
        'version': row.version, 'commit': row.commit_oid, 'tag_oid': row.tag_oid,
        'stage_attempt': entry['attempt'], 'release': key, 'frozen_digest': plan['artifact_config_digest'],
        'source_digest': source_digest, 'configuration_digest': normalized,
        'original_plan_digest': c.digest(plan),
        'steps_digest': c.digest([(name, step.state, step.receipt) for name, step in steps.items()]),
        'event_id': event.pk, 'event_digest': c.digest(event.data), **commit_proof, **identities,
    }, steps[key]


def dispatch(actor, data):
    admin(actor)
    inspect = data['action'] == ACTIONS[0]
    fields = {'action', 'project_id', 'run_id', 'delivery_id'}
    if not inspect:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(data['action'] in ACTIONS and set(data) == fields and type(data['delivery_id']) is int,
              'release-project-state-fields-invalid', 400)
    run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False)
    rows = GitDelivery.objects.select_related('project', 'run', 'git_index').filter(run=run, pk=data['delivery_id'])
    if inspect:
        row = rows.first()
        c.require(row is not None, 'release-project-state-delivery-not-found', 404)
        proof, _step = snapshot(row)
        return {'proof': proof, 'expected_digest': c.digest(proof), 'effects_issued': False}

    request_id = c.identifier(data['request_id'])
    reason = data['authorization']
    c.require(isinstance(reason, str) and 20 <= len(reason.strip()) <= 2000,
              'release-project-state-authorization-required', 400)
    fingerprint = c.digest(data)
    with git_guard(), transaction.atomic():
        Project.objects.select_for_update(no_key=True).get(pk=run.project_id)
        c.run_scope(actor, run.run_id, run.project_id, lock=True, owner=False)
        row = rows.select_for_update(of=('self',)).first()
        c.require(row is not None, 'release-project-state-delivery-not-found', 404)
        prior = Event.objects.filter(run=run, kind=RECORDED, data__request_id=request_id).first()
        if prior is not None:
            c.require(prior.data['fingerprint'] == fingerprint, 'release-project-state-request-conflict')
            return {'receipt': prior.data['receipt'], 'delivery': delivery._delivery_view(row)}
        proof, step = snapshot(row)
        c.require(data['expected_digest'] == c.digest(proof), 'release-project-state-preview-stale')
        executor = identity(os.getpid())
        c.require(executor is not None, 'release-project-state-worker-unavailable')
        receipt = {**proof, 'request_id': request_id, 'expected_digest': data['expected_digest']}
        recorded = Event.objects.create(project_id=row.project_id, run=run, kind=RECORDED, data={
            'request_id': request_id, 'fingerprint': fingerprint, 'authorization': reason,
            'authority': actor.pk, 'receipt': receipt, 'failed_receipt': step.receipt,
            'failed_updated': step.updated.isoformat(), 'original_plan': row.plan,
        })
        from .stage_substeps import phase

        reference = 'publication-project-state-release-' + c.digest(request_id)[:32]
        phase(run, 'publication', reference, 'RUNNING',
              {'delivery_id': row.pk, 'prior': row.plan['publication_ref'], 'release': step.key})
        row.plan = {**row.plan, 'release_project_state_recovery': recorded.pk,
                    'recovery_publication_ref': reference}
        row.executor = executor
        row.state = 'PENDING'
        GitDeliveryReservation.objects.get_or_create(
            project_id=row.project_id, delivery=row, resource='project', released__isnull=True,
            defaults={'step': 'project', 'intent': {'request_id': request_id}},
        )
        step.state = 'PENDING'
        step.receipt = {}
        step.save(update_fields=['state', 'receipt', 'updated'])
        row.save(update_fields=['state', 'executor', 'plan', 'updated'])
        transaction.on_commit(lambda: delivery._launch_delivery(row.pk))
        return {'receipt': receipt, 'delivery': delivery._delivery_view(row)}


def worker_input(row):
    """Revalide la preuve avant de fournir la configuration au seul publisher ciblé."""
    protection(row)
    plan = row.plan
    recorded = Event.objects.filter(
        pk=plan['release_project_state_recovery'], project_id=row.project_id, run=row.run, kind=RECORDED,
    ).first()
    c.require(recorded is not None, 'release-project-state-receipt-unproven')
    proof = recorded.data['receipt']
    original = recorded.data['original_plan']
    key = proof['release']
    steps = {step.key: step for step in row.steps.order_by('pk')}
    failed = recorded.data['failed_receipt']
    view = [(name, 'FAILED', failed) if name == key else (name, step.state, step.receipt)
            for name, step in steps.items()]
    c.require(proof['delivery_id'] == row.pk and proof['version'] == row.version
              and proof['commit'] == row.commit_oid and proof['tag_oid'] == row.tag_oid
              and c.digest(original) == proof['original_plan_digest']
              and plan == {**original, 'release_project_state_recovery': recorded.pk,
                           'recovery_publication_ref': plan['recovery_publication_ref']}
              and steps[key].state == 'PENDING' and not steps[key].receipt
              and c.digest(view) == proof['steps_digest'], 'release-project-state-receipt-divergent')
    event = automatic_event(row, parse_datetime(failed['progress']['steps'][0]['at']))
    commit = steps['commit'].receipt
    commit_proof = prove_commit(row, commit, event, native_resume(row, commit))
    c.require(commit_proof.get('native_resume') == proof.get('native_resume'),
              'release-project-state-native-resume-unproven')
    source_digest, normalized, values = configuration(row, event)
    c.require(event.pk == proof['event_id'] and c.digest(event.data) == proof['event_digest']
              and source_digest == proof['source_digest'] and normalized == proof['configuration_digest'],
              'release-project-state-preview-stale')
    observed = observe_identity(row, values, steps, key)
    c.require(observed == {name: proof[name] for name in ('artifact', 'references', 'acquired_manifests')},
              'release-project-state-identities-divergent')
    return key, {**plan, 'artifact_config_digest': normalized, 'expected_release_source': source_digest}
