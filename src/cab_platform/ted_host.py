"""Qualification et report d'un changement sur un déploiement local."""
import hashlib
import json
import logging
import os
import re
import stat
import subprocess
import time
import uuid
from pathlib import Path
from urllib.parse import quote

from django.db import transaction

from .core import commands as c
from .core.models import Event, FinalizationPlan, Operation, Run
from .paths import STATE, atomic_json, read_json
from . import ted_active_files, ted_live_evidence, ted_package, ted_template_assets, ted_web


OPEN = ('ACTIVE', 'REVIEWED', 'REPORTED', 'RESTORE_PENDING')
TERMINAL_RUNS = ('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START')
CATALOGUE = 'cab-actions'
PROJECT_WORKTREE = 'project-worktree'
CATALOGUE_MANIFEST = Path('/usr/lib/cab/runtime-manifest.json')
log = logging.getLogger('cab.ted')


def selected(run):
    from .stage_actions import mandates_for
    return 'TED' in mandates_for(run)


def live_contract(run):
    rows = run.configuration.get('catalog_actions', ())
    for row in rows:
        if row.get('type') == 'mandat' and row.get('code') == 'TED':
            from .versioning import version_order_key
            return version_order_key(row['version']) >= version_order_key('0.2.0')
    return False


def scoped_ted_authority(run, *, privileged=False):
    """Réutilise le cadrage CAB établi sous l’identité native du demandeur."""
    c.require(selected(run) and run.mandate.get('decisions_resolved') is True
              and bool(run.mandate.get('framing_digest')), 'ted-run-authority-unavailable', 403)
    if privileged:
        from .core.models import Actor

        owner = run.mandate.get('orchestrator_id') if run.mode == 'piloted' else run.actor_id
        issuer = Actor.objects.filter(pk=owner, active=True, role__in=('admin', 'orchestrator')).first()
        c.require(issuer is not None, 'ted-target-authority-unavailable', 403)
        c.scope(issuer, run.project)


def live_consumer(record):
    return ted_live_evidence.Consumer(**record['consumer'])


def live_revision(record):
    if record.get('profile') == ted_web.PROFILE:
        return record['web_active']
    return c.digest({
        'root': record['root'],
        'files': {item['deployed']: item['current'] for item in record['files'].values()},
    })


def live_options(record):
    return {'components': record['stateful_current']} if 'stateful_current' in record else {}


def current_consumer(record):
    import httpx

    try:
        with httpx.Client(trust_env=False, follow_redirects=False, timeout=5) as client:
            return ted_live_evidence.witness(client, live_consumer(record))
    except ted_live_evidence.LiveEvidenceError as error:
        raise c.Refused(str(error)) from error


def require_live_proof(run, record):
    if not live_contract(run):
        return
    c.require('consumer' in record, 'ted-active-consumer-required')
    proof = record.get('live_proof')
    current = current_consumer(record)
    c.require(current.digest == live_revision(record), 'ted-live-revision-divergent')
    try:
        ted_live_evidence.require_reportable(
            live_consumer(record), current, proof, record['live_checks'], **live_options(record),
        )
    except ted_live_evidence.LiveEvidenceError as error:
        raise c.Refused(str(error)) from error


def state(run):
    return run.configuration.get('ted', {})


def work_started(run):
    return run.operation_set.exclude(request__kind='native').exists()


def verify_caller(actor, run, peer, native_thread, *, read_only=False):
    c.require(peer and peer.get('uid') == actor.uid, 'ted-local-session-required', 403)
    if run.mode == 'direct':
        from .core.connectors import current_worker_run
        current_worker_run(actor, peer, project_id=run.project_id, run_id=run.run_id,
                           native_thread=native_thread, read_only=read_only)
    else:
        from .opencode import session
        c.require(actor.pk in (run.actor_id, run.mandate.get('orchestrator_id')),
                  'ted-session-divergent', 403)
        session(run)


def save(run, record):
    run.configuration = {**run.configuration, 'ted': record}
    run.save(update_fields=['configuration', 'updated'])


def preview_url(run):
    return '/ted-preview/' + quote(run.project_id, safe='') + '/' + quote(run.run_id, safe='') + '/'


def view(record, run=None):
    from . import ted_concurrent
    from .stage_reservations import deployment_key, deployment_keys
    result = {**record, 'deployment_digest': deployment_digest(record)
              if record.get('files') else None,
              **({'reservation_key': deployment_key(record)} if record.get('files') else {})}
    if 'stateful_baseline' in record:
        result['reservation_keys'] = deployment_keys(record)
        if run is not None:
            slot = web_slot(run, record)
            if slot.exists():
                ted_web.trusted(slot)
                intent = read_json(slot / 'intent.json', {})
                result['stateful_operation'] = {
                    'id': intent.get('stateful_operation'),
                    'apply_issued': intent.get('stateful_apply_issued', False),
                    'restore_issued': intent.get('stateful_restore_issued', False),
                }
    if record.get('profile') == PROJECT_WORKTREE:
        proof = record.get('reported_revision')
        if run is not None and run.state == 'WORKING':
            proof = inspect_deployment(run, record)
        result.update(deployment_digest=proof, reservation_key=deployment_key(record),
                      test_target='candidate', portal_updated=False)
    if record.get('consumer'):
        observed = record.get('live_proof', {}).get('digest') == live_revision(record)
        result.update(test_target='active-host', portal_updated=observed)
    if ted_concurrent.private(record):
        result.update(test_target='candidate', portal_updated=False, reservation_keys=deployment_keys(record))
    if record.get('state') == 'FALLBACK':
        result.update(test_target='workshop', portal_updated=False,
                      message="Prévol TED refusé. Les essais utilisent l’atelier ; le portail sert le paquet installé.")
    if run is not None and record.get('frontend_files') is not None:
        result.pop('frontend_files')
        result.update(preview_url=preview_url(run), portal_updated=False,
                      installed_version=record['version'],
                      test_target='candidate' if record['state'] in OPEN else 'workshop',
                      preview_state='AVAILABLE' if record.get('preview') else 'WAITING_FOR_TEST')
    return result

def package_mappings(mappings):
    c.require(isinstance(mappings, dict) and 0 < len(mappings) <= 64,
              'ted-package-files-invalid', 400)
    selected = {}
    for source, deployed in mappings.items():
        c.require(isinstance(source, str) and str(Path(source)) == source
                  and '..' not in Path(source).parts, 'ted-package-files-invalid', 400)
        if source.startswith(ted_package.FRONTEND_PREFIX):
            relative = source.removeprefix(ted_package.FRONTEND_PREFIX)
            c.require(deployed in (source, 'frontend-dev/' + relative)
                      and (relative.startswith('src/') or relative in ted_package.FRONTEND_FILES),
                      'ted-package-files-invalid', 400)
            selected[source] = source
        else:
            c.require(source.startswith(ted_package.SOURCE_PREFIX) and source.endswith('.py')
                      and deployed == ted_package.PAYLOAD_PREFIX + source[len(ted_package.SOURCE_PREFIX):],
                      'ted-package-files-invalid', 400)
            selected[source] = deployed
    return selected


def file(run, root, name, *, catalogue_source=False, allow_create=False, **update):
    from .execution import BeforeEffect, child
    path = c.safe_path(Path(root), name, exists=not allow_create)
    uid = run.actor.uid
    if (catalogue_source and path.exists() and path.stat().st_uid == run.project.owner_uid
            and uid != run.project.owner_uid):
        from .os_access import accessible
        c.require(run.project.owner_uid != 0 and accessible(path, uid, os.R_OK | os.W_OK)
                  and accessible(path.parent, uid, os.W_OK | os.X_OK), 'ted-rights-unavailable', 403)
        uid = run.project.owner_uid
    try:
        action = 'ted-source-file' if allow_create else 'reservation-file'
        return child({'action': action, 'directory': root, 'path': name,
                      **update}, uid, timeout=5)
    except (BeforeEffect, subprocess.TimeoutExpired) as error:
        raise c.Refused('ted-file-unavailable', 409) from error


def version_marker(run, root, marker, profile=None, *, editable=False):
    snapshot = file(run, root, marker)
    if editable:
        c.require(snapshot['editable'], 'ted-version-not-editable', 403)
    value = snapshot['text'].strip()
    if profile == CATALOGUE:
        try:
            manifest = json.loads(value)
            value = manifest['version']
            payload = manifest['payload_sha256']
            c.require(isinstance(payload, dict) and {'python', 'web'} <= set(payload)
                      and all(isinstance(item, str) and re.fullmatch(r'[0-9a-f]{64}', item)
                              for item in payload.values()), 'ted-version-invalid', 400)
        except (ValueError, KeyError, TypeError) as error:
            raise c.Refused('ted-version-invalid', 400) from error
    c.require(isinstance(value, str) and bool(re.fullmatch(r'[0-9]+(?:\.[0-9]+){0,6}', value)),
              'ted-version-invalid')
    return value, snapshot['digest']


def deployment_version(run, root, marker):
    return version_marker(run, root, marker)[0]


def source_version(run, root=None):
    from .project_metadata import read_metadata
    return read_metadata(root or run.project.root, keys=('PROJECT_VERSION',)).get('values', {}).get('PROJECT_VERSION')


def version(run, root, marker):
    from .version_skill import publication_only, rule
    editable = not publication_only(run) and rule(run)['mode'] != 'preserve'
    deployed, _ = version_marker(run, root, marker, editable=editable)
    c.require(source_version(run) == deployed, 'ted-version-mismatch')
    return deployed


def catalogue_version_path(root):
    return STATE / 'ted' / 'versions' / (c.digest(root) + '.json')


def catalogue_version(run, root, marker):
    installed, digest = version_marker(run, str(marker.parent), marker.name, CATALOGUE)
    effective = read_json(catalogue_version_path(root), {})
    return (effective['version'] if effective.get('artifact') == digest else installed), digest


def backup_path(run, source):
    return STATE / 'ted' / str(run.pk) / (hashlib.sha256(source.encode()).hexdigest() + '.json')


def framed(run, source):
    return any(source == scope or source.startswith(scope + '/') for scope in run.mandate['paths'])


def catalogue_mappings(run, mappings):
    c.require(run.project.identifier == 'cab' and isinstance(mappings, dict)
              and 0 < len(mappings) <= 64, 'ted-catalogue-scope-invalid', 403)
    for source, name in mappings.items():
        c.require(isinstance(name, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*\.md', name)
                  and source == 'integrations/prompts/' + name and framed(run, source),
                  'ted-catalogue-scope-invalid', 403)
        c.safe_path(Path(run.project.root), source)
    return mappings


@transaction.atomic
def authorize_catalogue(actor, data):
    from .resource_reservations import resource_guard
    c.require(actor.role == 'admin' and actor.uid == 0 and actor.active,
              'ted-catalogue-admin-required', 403)
    c.require(set(data) == {'project_id','run_id','request_id','files','authorization'},
              'ted-catalogue-fields-invalid', 400)
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    request_id = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    previous = Event.objects.filter(run=run, kind='ted-catalogue-authorized',
                                    data__request_id=request_id).first()
    if previous:
        c.require(previous.data['fingerprint'] == fingerprint, 'ted-catalogue-grant-conflict')
        return previous.data['receipt']
    c.working(run)
    c.require(selected(run) and run.stage == 1 and not work_started(run) and c.no_pending(run)
              and not state(run), 'ted-preflight-protected')
    c.require(isinstance(data['authorization'], str) and 20 <= len(data['authorization'].strip()) <= 2000,
              'ted-catalogue-authorization-required', 400)
    resource_guard()
    scope = catalogue_mappings(run, data['files'])
    receipt = {'run_id':run.run_id, 'generation':run.generation, 'coder':run.actor_id,
               'files':scope, 'request_id':request_id}
    c.event(run, 'ted-catalogue-authorized', {'request_id':request_id, 'fingerprint':fingerprint,
            'administrator':actor.pk, 'receipt':receipt})
    return receipt


def web_candidate_sources_path(run, slot, source_revision):
    return backup_path(run, slot.name + ':candidate-sources:' + source_revision)


def preserve_web_candidate_sources(run, record, slot, journal):
    """Associe les sources cadrées à l’intention avant tout effet actif."""
    if 'candidate_sources' in journal:
        return
    sources = {}
    for item in record['files'].values():
        name = item['deployed']
        present = deployment_file(run, record, name)
        c.require(present['digest'] == item['current'], 'ted-deployment-drift:' + name)
        sources[name] = present['text']
    path = web_candidate_sources_path(run, slot, journal['source_revision'])
    if os.path.lexists(path):
        ted_web.trusted(path.parent)
        ted_web.trusted(path, directory=False)
        c.require(read_json(path) == sources, 'ted-candidate-sources-divergent')
    else:
        atomic_json(path, sources)
    journal['candidate_sources'] = c.digest(sources)
    atomic_json(slot / 'intent.json', journal)


def retained_web_candidate_file(run, record, name):
    slot = web_slot(run, record)
    c.require(os.path.lexists(slot), 'ted-candidate-sources-unavailable')
    ted_web.trusted(slot)
    intent = slot / 'intent.json'
    ted_web.trusted(intent, directory=False)
    journal = read_json(intent)
    c.require(journal.get('root') == record['root']
              and journal.get('baseline') == record['web_baseline']
              and journal.get('source_revision') == web_build_revision(record),
              'ted-candidate-sources-divergent')
    path = web_candidate_sources_path(run, slot, journal['source_revision'])
    c.require(journal.get('candidate_sources') and os.path.lexists(path),
              'ted-candidate-sources-unavailable')
    ted_web.trusted(path.parent)
    ted_web.trusted(path, directory=False)
    sources = read_json(path)
    c.require(isinstance(sources, dict) and c.digest(sources) == journal['candidate_sources'],
              'ted-candidate-sources-divergent')
    for item in record['files'].values():
        if item['deployed'] == name:
            c.require(name in sources and (sources[name] is None or isinstance(sources[name], str)),
                      'ted-candidate-sources-divergent')
            text = sources[name]
            digest = hashlib.sha256(text.encode('utf-8')).hexdigest() if text is not None else None
            c.require(digest == item['current'], 'ted-candidate-sources-divergent')
            return {'path': name, 'digest': digest, 'text': text, 'editable': False}
    raise c.Refused('ted-candidate-sources-divergent')


def deployment_file(run, record, name, **update):
    if record.get('profile') == ted_web.PROFILE:
        if not update and not os.path.lexists(record['web_source']):
            return retained_web_candidate_file(run, record, name)
        new_file = any(item['deployed'] == name and item['baseline'] is None
                       for item in record['files'].values())
        return (write(run, record['web_source'], name, update['expected'], update['content'],
                      allow_create=new_file)
                if update else file(run, record['web_source'], name, allow_create=new_file))
    if record.get('active_package'):
        approval = next((item for item in record['files'].values()
                         if item['deployed'] == name), None)
        c.require(approval is not None, 'ted-package-active-file-unapproved', 403)
        if update:
            approved = approval.get('approved')
            if approved is None:
                scoped_ted_authority(run, privileged=True)
                content = update['content']
                c.require(isinstance(content, str), 'ted-package-active-text-required', 400)
                approved = hashlib.sha256(content.encode('utf-8')).hexdigest()
            return ted_active_files.replace(
                name, update['expected'], update['content'],
                approved={approval['baseline'], approved},
            )
        return ted_active_files.read(name)
    if record.get('profile') == CATALOGUE:
        from .action_catalog import ted_prompt_document
        return ted_prompt_document(name, **update)
    if update:
        return write(run, record['root'], name, update['expected'], update['content'])
    return file(run, record['root'], name)


def catalogue_profile(run, deployment):
    from .action_catalog import BUNDLED, FOLDERS, STATE as catalogue_state
    c.require(set(deployment) == {'profile', 'files'}, 'ted-deployment-invalid', 400)
    mappings = catalogue_mappings(run, deployment['files'])
    grant = Event.objects.filter(run=run, kind='ted-catalogue-authorized').order_by('-pk').first()
    if grant is None:
        scoped_ted_authority(run, privileged=True)
    else:
        c.require(grant.data['receipt']['coder'] == run.actor_id
                  and grant.data['receipt']['generation'] == run.generation
                  and grant.data['receipt']['files'] == mappings, 'ted-catalogue-authorization-divergent', 403)
    marker = CATALOGUE_MANIFEST
    root = catalogue_state / FOLDERS['prompt']
    current_version, marker_digest = catalogue_version(run, str(root), marker)
    c.require(source_version(run) == current_version, 'ted-version-mismatch')
    return ({'profile':CATALOGUE, 'root':str(root), 'test_root':str(BUNDLED),
             'version_root':str(marker.parent), 'version_file':marker.name,
             'version':current_version, 'marker_digest':marker_digest}, mappings)


def package_worker(run, operation, **data):
    from .execution import BeforeEffect, child

    try:
        return child({'action': 'ted-package', 'operation': operation, **data}, run.actor.uid)
    except BeforeEffect as error:
        raise c.Refused(str(error), 409) from error
    except subprocess.TimeoutExpired as error:
        raise c.Refused('ted-package-verification-timeout', 409) from error


def package_profile(run, deployment):
    from .workshops import workshop

    c.require(run.project.identifier == 'cab' and set(deployment) == {'root', 'version_file', 'files'},
              'ted-package-profile-invalid', 400)
    mappings = package_mappings(deployment['files'])
    front = {source for source in mappings if source.startswith(ted_package.FRONTEND_PREFIX)}
    c.require(all(framed(run, source) for source in mappings), 'ted-source-outside-framing', 403)
    observed = package_worker(run, 'installed', **({'frontend': True} if front else {}))
    c.require(observed['version'] == source_version(run), 'ted-version-mismatch')
    c.require(all(name.removeprefix('python/') in observed['files'] for source, name in mappings.items()
                  if source not in front),
              'ted-package-files-invalid', 400)
    record = {'profile':ted_package.PROFILE, 'root':str(ted_package.ROOT),
              'version_file':ted_package.MARKER, 'version':observed['version'],
              'marker_digest':observed['marker_digest'], 'payload_digest':observed['payload_digest']}
    directory = str(workshop(run, testing=True) / ted_package.CANDIDATE)
    if front:
        prepared = package_worker(run, 'prepare', directory=directory, marker_digest=record['marker_digest'],
                                  frontend=True, source_root=run.project.root)
        c.require(all(source.removeprefix('frontend/') in prepared['frontend_files'] for source in front),
                  'ted-package-files-invalid', 400)
        record.update(root=directory, frontend_files=prepared['frontend_files'],
                      installed_web_digest=observed['web_digest'], files={})
        record = rebuild_web(run, record, baseline=True)
        record = qualify_files(run, record, mappings)
        return {**record, 'build_revision': deployment_digest(record)}
    record = qualify_files(run, record, mappings)
    package_worker(run, 'prepare', directory=directory, marker_digest=record['marker_digest'])
    return {**record, 'root':directory}


def worktree_project(run, record=None):
    from .git_workspaces import source_project, view as worktree_view
    from .stage_reservations import enabled

    worktree = worktree_view(run)
    c.require(enabled(run) and worktree['state'] == 'PREPARED', 'ted-project-worktree-required')
    project = source_project(run)
    if record is not None:
        c.require(project.root == record['root'] and worktree['identity'] == record['identity'],
                  'ted-project-worktree-divergent')
    return project, worktree


def deployment_source_root(run):
    from .git_workspaces import admitted, source_project, view as worktree_view

    if admitted(run):
        c.require(worktree_view(run)['state'] == 'PREPARED', 'ted-source-worktree-required')
    return source_project(run).root


def worktree_snapshot(run, record, *, verify_writes=False):
    from .core.models import GitSessionIndex
    from .publication_changelog import PATH as changelog, enabled as managed_changelog
    from .session_git import _git_content, _written_fingerprint, git_snapshot

    project, worktree = worktree_project(run, record)
    snapshot = git_snapshot(project)
    c.require(snapshot['available'] and snapshot['branch'] == worktree['branch'],
              'ted-project-worktree-divergent')
    paths = {path for entry in snapshot['entries'] for path in (entry['path'], entry.get('previous')) if path}
    if managed_changelog(run):
        paths.discard(changelog)
    c.require(all(framed(run, path) for path in paths), 'ted-project-worktree-outside-framing', 403)
    fingerprints = {path: _written_fingerprint(project, path) for path in sorted(paths)}
    if verify_writes:
        index = GitSessionIndex.objects.filter(change_id=run.change_record_id,
                                               session_id=run.coding_session_id).first()
        finished = index.origin.get('finished_writes', {}) if index else {}
        for path, current in fingerprints.items():
            inherited = worktree.get('initial_files', {}).get(path)
            c.require((path in finished and finished[path] == current)
                      or (inherited is not None and _git_content(inherited) == _git_content(current)),
                      'ted-project-worktree-write-unproven:' + path)
    return c.digest({'root': project.root, 'identity': record['identity'], 'head': snapshot['head'],
                     'source_revision': c.revision(run), 'changes': fingerprints})


def verified_package_baseline(run):
    """Attribue un écart sur preuves, sans admettre l'écriture sur cette génération."""
    from .reservation_file_view import FileRefused

    try:
        proof = ted_package.observe_installed(verify_web=True)
        return ted_package.require_installed_payload(proof)
    except FileRefused as error:
        reason = str(error)
        if reason not in ('ted-package-payload-divergent', 'ted-package-web-payload-divergent'):
            raise c.Refused(reason, 409) from error
    except OSError as error:
        raise c.Refused('ted-package-files-unavailable', 409) from error
    reports = Run.objects.filter(
        project_id=run.project_id, state='CLOSED', configuration__ted__state='REPORTED',
        configuration__ted__marker_digest=proof['marker_digest'],
        configuration__ted__version=proof['version'],
    ).order_by('-updated')
    for origin in reports[:32]:
        record = state(origin)
        if not ted_package.reported_payload_matches(proof, record):
            continue
        if not Event.objects.filter(run=origin, kind='ted-report', data__state='REPORTED').exists():
            continue
        try:
            witness = current_consumer(record)
        except c.Refused:
            continue
        if (witness.digest == live_revision(record)
                and ('stateful_current' not in record or witness.components == record['stateful_current'])):
            raise c.Refused('ted-package-reported-deployment-pending-package', 409, details={
                'origin_run': origin.run_id, 'version': proof['version'],
                'remediation': 'Livrer les sources reportées dans un paquet, puis vérifier son installation avec CABU.',
            })
    raise c.Refused(reason, 409)


def active_package_grant(run):
    event = Event.objects.filter(run=run, kind='ted-active-package-authorized').order_by('-pk').first()
    return event.data['receipt'] if event else None


def active_package_retry_grant(run, record):
    if (record.get('state') != 'REFUSED' or record.get('reason') != 'ted-rights-unavailable'
            or not record.get('installed_version')):
        return None
    proof = active_package_grant(run)
    if proof and proof['generation'] == run.generation and proof['coder'] == run.actor_id:
        return proof
    return None


def require_clear_preflight_retry(run):
    from django.utils import timezone
    from .core.models import Lease, ResourceReservation

    c.require(not work_started(run) and not Lease.objects.filter(run=run, state='HELD').exists()
              and not ResourceReservation.objects.filter(run=run, expires__gt=timezone.now()).exists(),
              'ted-effects-protected')


@transaction.atomic
def authorize_active_package(actor, data):
    from .resource_reservations import resource_guard

    c.require(actor.active and actor.role == 'admin' and actor.uid == 0,
              'ted-active-package-administrator-required', 403)
    c.require(set(data) == {'project_id','run_id','request_id','files','authorization'},
              'ted-active-package-fields-invalid', 400)
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    request_id = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    prior = Event.objects.filter(run=run, kind='ted-active-package-authorized',
                                 data__request_id=request_id).first()
    if prior:
        c.require(prior.data['fingerprint'] == fingerprint, 'ted-active-package-request-conflict')
        return prior.data['receipt']
    c.working(run)
    record = state(run)
    retry_grant = active_package_retry_grant(run, record)
    c.require(selected(run) and live_contract(run) and run.project.identifier == 'cab'
              and run.stage == 1 and (not record or retry_grant is not None) and c.no_pending(run),
              'ted-preflight-protected')
    c.require(isinstance(data['authorization'], str) and 20 <= len(data['authorization'].strip()) <= 2000,
              'ted-active-package-authorization-required', 400)
    files = data['files']
    c.require(isinstance(files, dict) and 1 <= len(files) <= 64,
              'ted-active-package-files-invalid', 400)
    resource_guard()
    if retry_grant is not None:
        require_clear_preflight_retry(run)
        c.require(files == {source: item['approved'] for source, item in retry_grant['files'].items()},
                  'ted-active-package-authorization-divergent', 409)
    installed = verified_package_baseline(run)
    scope = {}
    for source, final in sorted(files.items()):
        c.require(framed(run, source) and isinstance(final, str) and ted_live_evidence.DIGEST.fullmatch(final),
                  'ted-active-package-file-unapproved', 403)
        path = ted_active_files.deployed_name(source)
        before = ted_active_files.read(path)['digest']
        c.require(installed['files'].get(path.removeprefix('python/')) == before
                  and (retry_grant is None or retry_grant['files'][source]['baseline'] == before),
                  'ted-active-package-preimage-divergent')
        scope[source] = {'deployed': path, 'baseline': before, 'approved': final}
    receipt = {'files': scope, 'generation': run.generation, 'coder': run.actor_id,
               'version': installed['version'], 'marker_digest': installed['marker_digest'],
               'request_id': request_id}
    c.event(run, 'ted-active-package-authorized', {'request_id': request_id, 'fingerprint': fingerprint,
            'administrator': actor.pk, 'receipt': receipt})
    return receipt


@transaction.atomic
def prepare_active_package_authority(actor, run, deployment):
    # Le témoin HTTP doit pouvoir lire la portée déjà enregistrée lors du prévol.
    from .resource_reservations import resource_guard
    from .stage_protocol import authority

    run = c.run_scope(actor, run.run_id, run.project_id, lock=True, owner=False)
    c.working(run)
    c.require(authority(actor, run) and run.stage == 1 and not work_started(run)
              and c.no_pending(run), 'ted-preflight-protected')
    scoped_ted_authority(run, privileged=True)
    resource_guard()
    if active_package_grant(run) is not None:
        return
    c.require(run.project.identifier == 'cab' and
              deployment.get('version_file') == ted_package.MARKER,
              'ted-package-active-scope-invalid', 403)
    mappings = deployment.get('files')
    c.require(isinstance(mappings, dict) and 0 < len(mappings) <= 64,
              'ted-package-active-files-invalid', 400)
    installed = verified_package_baseline(run)
    files = {}
    for source, target in mappings.items():
        c.require(framed(run, source) and target == ted_active_files.deployed_name(source),
                  'ted-source-outside-framing', 403)
        baseline = installed['files'].get(target.removeprefix('python/'))
        c.require(baseline, 'ted-package-active-preimage-divergent')
        files[source] = {'deployed': target, 'baseline': baseline, 'approved': None}
    proof = {'generation': run.generation, 'coder': run.actor_id, 'files': files,
             'version': installed['version'], 'marker_digest': installed['marker_digest']}
    c.event(run, 'ted-active-package-authorized', {'receipt': proof, 'from_run_scope': True})


def qualify_active_package(run, deployment):
    proof = active_package_grant(run)
    c.require(proof is not None, 'ted-run-authority-unavailable', 403)
    c.require(proof['generation'] == run.generation and proof['coder'] == run.actor_id
              and deployment['version_file'] == ted_package.MARKER
              and deployment['files'] == {key: value['deployed'] for key, value in proof['files'].items()},
              'ted-active-package-authorization-divergent')
    installed = verified_package_baseline(run)
    c.require(installed['version'] == proof['version'] == source_version(run)
              and installed['marker_digest'] == proof['marker_digest'],
              'ted-active-package-preimage-divergent')
    record = {'root': str(ted_package.ROOT), 'version': proof['version'], 'active_package': True,
              'version_file': ted_package.MARKER, 'marker_digest': proof['marker_digest'],
              'files': proof['files']}
    result = qualify_files(run, record, deployment['files'])
    c.require(all(item['baseline'] == proof['files'][key]['baseline'] for key, item in result['files'].items()),
              'ted-active-package-preimage-divergent')
    return {**result, 'effective_versioning': False, 'files': {
        key: {**value, 'approved': proof['files'][key]['approved']}
        for key, value in result['files'].items()
    }}


def build_web_reference(run, descriptor, base, candidate):
    from .execution import build_active_web, prepare_active_web

    original_root = Path(run.project.root)
    dependencies = {}
    for name, path in descriptor['dependencies'].items():
        relative = Path(path)
        parent = original_root if relative.parent == Path('.') else c.safe_path(original_root, str(relative.parent))
        resolved = parent / relative.name
        c.require(not relative.is_absolute() and relative.name not in (c.PROTECTED - {'node_modules'})
                  and not c.SECRET.search(relative.name) and resolved.resolve(strict=True) == resolved
                  and resolved.is_dir(), 'ted-web-dependency-outside-adapter')
        dependencies[name] = str(resolved)
    prepare_active_web(run, base, candidate, descriptor['inputs'], dependencies)
    reference_build = candidate.parent / ('.ted-build-' + uuid.uuid4().hex)
    build_active_web(run, candidate.parent, candidate, reference_build, descriptor['argv'])
    return ted_web.inventory(reference_build, owner=run.actor.uid)


def qualify_web(run, request, *, retry=False, candidate_path=None, previous_files=None,
                reference_root=None, activation=False):
    from .resource_reservations import overlaps
    from .stage_reservations import deployment_conflict, enabled
    from .workshops import workshop

    c.require(set(request) - {'stateful', 'concurrent', 'shared'} == {'profile', 'files'}
              and all(type(request.get(key, False)) is bool for key in ('stateful', 'concurrent', 'shared')),
              'ted-web-preflight-invalid', 400)
    concurrent = request.get('concurrent', False)
    candidate_only = concurrent and not activation
    c.require(not concurrent or enabled(run), 'ted-concurrent-reservations-required')
    files = request['files']
    c.require(isinstance(files, list) and 1 <= len(files) <= 64
              and all(isinstance(item, str) and framed(run, item) for item in files)
              and len(files) == len(set(files)), 'ted-source-outside-framing', 403)
    if request.get('shared'):
        from .ted_concurrent import shared_web_paths

        c.require(concurrent and not request.get('stateful'), 'ted-shared-web-only', 400)
        shared_web_paths(files)
    descriptor = (ted_web.resolve_adapter(run.project_id, stateful=True) if request.get('stateful')
                  else ted_web.resolve_adapter(run.project_id))
    root = Path(descriptor['root'])
    keys = ['deployment:' + str(root)]
    controller = descriptor.get('stateful')
    c.require(not request.get('stateful') or controller is not None, 'ted-stateful-adapter-unavailable')
    c.require(not concurrent or not controller or controller.get('adapter') == 'cab-postgresql',
              'ted-concurrent-adapter-unsupported', 400)
    if request.get('stateful'):
        keys.append('deployment:' + controller['socket'] + '/' + controller['target'])
    if not candidate_only:
        from .core.models import Lease
        leases = Lease.objects.filter(state='HELD', resource__key__startswith='deployment:').exclude(run=run)
        held = tuple(leases.values_list('resource__key', flat=True))
        c.require(not any(deployment_conflict(run, key) or any(overlaps(key, other) for other in held)
                          for key in keys), 'ted-deployment-reserved')
    version, marker = ted_web.version(descriptor)
    c.require(version == source_version(run), 'ted-version-mismatch')
    source = reference_root or deployment_source_root(run)
    base = c.safe_path(Path(source), descriptor['source_dir'])
    mappings = {}
    for item in files:
        path = c.safe_path(Path(source), item, exists=not request.get('stateful'))
        c.require(path.is_relative_to(base) and (path.is_file() or not path.exists()),
                  'ted-web-source-outside-adapter')
        relative = ted_web.public_input(path.relative_to(base).as_posix())
        if not path.exists():
            c.require(path.parent.is_dir() and any(
                relative.is_relative_to(ted_web.public_input(entry)) for entry in descriptor['inputs']
            ), 'ted-web-source-outside-adapter')
        mappings[item] = relative.as_posix()
    candidate = candidate_path or workshop(run, testing=True) / ted_package.CANDIDATE
    if retry and os.path.lexists(candidate):
        info = candidate.lstat()
        c.require(stat.S_ISDIR(info.st_mode) and info.st_uid == run.actor.uid,
                  'ted-web-retry-candidate-untrusted')
        candidate.rename(candidate.with_name('.ted-refused-' + uuid.uuid4().hex))
    record = {'state': 'ACTIVE', 'profile': ted_web.PROFILE, 'root': str(root),
              'version': version, 'marker_digest': marker, 'files': {}, 'web_adapter': descriptor,
              'consumer': {**descriptor['consumer'], 'deployment_root': str(root)},
              'web_source': str(candidate)}
    if concurrent:
        record.update(concurrent=True, concurrent_stateful=request.get('stateful', False),
                      candidate_only=candidate_only)
    if request.get('shared'):
        record['shared'] = True
    if not candidate_only:
        served = ted_web.inventory(root, owner=os.geteuid(), protected=True)
        baseline = ted_package.payload_digest(served)
        checks = ted_web.routes(descriptor, served)
        record.update(web_active=baseline, web_baseline=baseline, live_checks=checks, web_baseline_checks=checks)
        if request.get('stateful'):
            initial = ted_web.stateful_request(controller, 'preflight')
            record['stateful_baseline'] = record['stateful_current'] = ted_web.stateful_revision(initial)
        ted_live_evidence.verify(live_consumer(record), baseline, checks, **live_options(record))
    built = build_web_reference(run, descriptor, base, candidate)
    built_digest = ted_package.payload_digest(built)
    if candidate_only:
        record.update(web_active=built_digest, web_baseline=built_digest)
    else:
        c.require(built_digest == baseline, 'ted-web-baseline-build-divergent')
    for item, relative in mappings.items():
        new_file = request.get('stateful') is True and not (Path(source) / item).exists()
        initial = file(run, source, item, catalogue_source=True, allow_create=new_file)
        copy = file(run, str(candidate), relative, allow_create=new_file)
        c.require(copy['editable'] and initial['editable'], 'ted-rights-unavailable', 403)
        c.require(initial['digest'] == copy['digest'], 'ted-baseline-divergent')
        record['files'][item] = {'deployed': relative, 'baseline': copy['digest'], 'current': copy['digest']}
        previous = (previous_files or {}).get(item)
        if reference_root is None:
            if previous is None and not activation:
                atomic_json(backup_path(run, item), {'text': copy['text']})
            elif previous is not None:
                c.require(previous['baseline'] == copy['digest'], 'ted-source-drift:' + item)
    return record


def reported_web_ancestors(run, record):
    """Retrouve uniquement les bases des reports reliés au dernier report."""
    known = {path: {entry['baseline'], entry['current']} for path, entry in record['files'].items()}
    successor = record
    events = Event.objects.filter(run=run, kind='ted-report-reopened').order_by('-pk')
    for event in events:
        previous = event.data.get('previous', {})
        earlier = previous.get('files', {})
        if (previous.get('state') != 'REPORTED' or not previous.get('live_proof')
                or previous.get('web_adapter') != successor.get('web_adapter')
                or earlier.keys() != successor['files'].keys()
                or any(item.get('source_baseline') != earlier[path].get('current')
                       for path, item in successor['files'].items())
                or event.data.get('receipt', {}).get('previous_deployment_digest') != deployment_digest(previous)
                or not Event.objects.filter(run=run, kind='ted-report', pk__lt=event.pk,
                                            data__digest=c.digest(previous)).exists()):
            break
        for path, item in earlier.items():
            known[path].update((item['baseline'], item['current']))
        successor = previous
    return known


def reconciled_report_source(run, path, reported, merged, packaged):
    """Vérifie le triplet report, fusion CAB, puis base du paquet actif."""
    from .git_commit_remove import context
    from .git_workspaces import view
    from .publication_changelog import git_blob
    from .session_delivery import _git

    workspace = view(run)
    base = workspace.get('base')
    if workspace['state'] != 'PREPARED' or not base or not packaged:
        return False
    event = Event.objects.filter(run=run, kind='git-worktree-baseline-refreshed',
                                 data__target=base).order_by('-pk').first()
    if event is None:
        return False
    writes = event.data.get('writes', {})
    before = writes.get('before', {}).get(path) or {}
    after = writes.get('after', {}).get(path) or {}
    if before.get('sha256') != reported or after.get('sha256') != merged:
        return False
    options, env = context(run.project)
    raw = git_blob(_git, run.project, options, env, base + ':' + path)
    return raw is not None and hashlib.sha256(raw).hexdigest() == packaged


def packaged_report_base_matches(run, record, path, packaged):
    """Relie la base du paquet aux bases Git au report et à la reprise."""
    from .git_commit_remove import context
    from .git_workspaces import view
    from .publication_changelog import git_blob
    from .session_delivery import _git

    workspace = view(run)
    if workspace['state'] != 'PREPARED' or not workspace.get('base') or not packaged:
        return False
    report = Event.objects.filter(run=run, kind='ted-report',
                                  data__digest=c.digest(record)).order_by('-pk').first()
    if report is None:
        return False
    anchor = Event.objects.filter(
        run=run, pk__lt=report.pk,
        kind__in=('git-worktree-prepared', 'git-worktree-baseline-refreshed'),
    ).order_by('-pk').first()
    if anchor is None:
        return False
    report_base = anchor.data.get('target' if anchor.kind == 'git-worktree-baseline-refreshed' else 'base')
    if not report_base:
        return False
    options, env = context(run.project)
    for base in dict.fromkeys((report_base, workspace['base'])):
        raw = git_blob(_git, run.project, options, env, base + ':' + path)
        if raw is None or hashlib.sha256(raw).hexdigest() != packaged:
            return False
    return True


def reopen_reported_web(run, record, args):
    from .core.models import GitDelivery, GitSessionEffect
    from .core.run_lifecycle import guard
    from .publication_boundary import frozen
    from .session_delivery import delivery_version_order
    from .stage_reservations import deployment_keys, require_uses
    from .ted_stateful_plan import MIGRATION_NAME, MIGRATION_PATH, name

    c.require(set(args) == {'request_id', 'digest', 'authorization'}
              and isinstance(args['authorization'], str)
              and 20 <= len(args['authorization'].strip()) <= 4000,
              'ted-reopen-fields-invalid', 400)
    request_id = c.identifier(args['request_id'])
    fingerprint = c.digest(args)
    prior = Event.objects.filter(run=run, kind='ted-report-reopened',
                                 data__request_id=request_id).first()
    if prior:
        c.require(prior.data['fingerprint'] == fingerprint, 'ted-reopen-request-conflict')
        return prior.data['receipt']
    c.working(run)
    c.require(record.get('state') == 'REPORTED' and record.get('profile') == ted_web.PROFILE
              and live_contract(run) and run.stage == 6 and not run.review and not run.suspension
              and not run.mandate.get('native_frozen_at') and not frozen(run)
              and not GitDelivery.objects.filter(run=run).exists()
              and not GitSessionEffect.objects.filter(run=run).exists(), 'ted-reopen-protected')
    scoped_ted_authority(run, privileged='stateful_baseline' in record)
    c.require(args['digest'] == deployment_digest(record), 'ted-reopen-stale')
    c.require(record.get('live_proof')
              and Event.objects.filter(run=run, kind='ted-report',
                                       data__digest=c.digest(record)).exists(),
              'ted-reopen-report-unverified')
    guard(run, allow_measurement=True, allow_held_resources=True)
    require_uses(run, resources=deployment_keys(record))
    c.require(not os.path.lexists(web_slot(run, record)), 'ted-reopen-slot-protected')
    adapter = resolve_web_adapter(run, record)
    c.require(adapter == record['web_adapter'], 'ted-web-adapter-changed')
    version, marker = ted_web.version(adapter)
    upgraded = version != record['version']
    c.require(version == source_version(run)
              and (delivery_version_order(version) > delivery_version_order(record['version'])
                   if upgraded else marker == record['marker_digest']), 'ted-reopen-version-divergent')

    if not upgraded:
        inspect_reported_web_files(run, record)
    source = deployment_source_root(run)
    reference = run.project.root if upgraded else source
    deployment = {'profile': ted_web.PROFILE, 'files': sorted(record['files'])}
    if 'stateful_baseline' in record:
        deployment['stateful'] = True
    updated = qualify_web(run, deployment, candidate_path=renewed_web_candidate(run),
                          reference_root=reference)
    if upgraded:
        c.require('template_assets' not in record, 'ted-reopen-template-assets-protected')
    else:
        c.require(updated['web_baseline'] == record['web_active']
                  and updated.get('stateful_baseline') == record.get('stateful_current'),
                  'ted-reopen-baseline-divergent')
    if deployment.get('stateful'):
        c.require(updated['stateful_baseline']['schema'] == record['stateful_current']['schema'],
                  'ted-reopen-schema-divergent')

    sources = {}
    known = None
    for path, item in record['files'].items():
        retained = file(run, source, path, catalogue_source=True)
        packaged = updated['files'][path]['baseline']
        if retained['digest'] != item['current'] or upgraded and packaged not in (item['baseline'], item['current']):
            c.require(upgraded, 'ted-source-drift:' + path)
            if known is None:
                known = reported_web_ancestors(run, record)
            historical_base = retained['digest'] == item['current'] and (
                packaged in known[path] or packaged_report_base_matches(run, record, path, packaged)
            )
            c.require(historical_base or reconciled_report_source(run, path, item['current'],
                                                                  retained['digest'], packaged),
                      'ted-reopen-source-divergent:' + path)
        sources[path] = retained

    applied_migrations = {}
    for path, retained in sources.items():
        target = updated['files'][path]
        target['source_baseline'] = retained['digest']
        if target['current'] != retained['digest']:
            copied = deployment_file(run, updated, target['deployed'],
                                     expected=target['current'], content=retained['text'])
            c.require(copied['digest'] == retained['digest'], 'ted-deployment-drift:' + path)
            target['current'] = copied['digest']
        if path.startswith(MIGRATION_PATH):
            migration = path.removeprefix(MIGRATION_PATH).removesuffix('.py')
            c.require(deployment.get('stateful') and name(migration, MIGRATION_NAME),
                      'ted-reopen-migration-invalid')
            applied_migrations[path] = retained['digest']
    if applied_migrations:
        updated['applied_migrations'] = applied_migrations
    if 'template_assets' in record:
        updated['template_assets'] = record['template_assets']
    save(run, updated)
    receipt = {'state': 'REOPENED', 'request_id': request_id, 'run_id': run.run_id,
               'previous_deployment_digest': args['digest'], 'deployment_digest': deployment_digest(updated),
               'version': version, 'migration_files_preserved': sorted(applied_migrations)}
    c.event(run, 'ted-report-reopened', {'request_id': request_id, 'fingerprint': fingerprint,
            'authorization': args['authorization'], 'previous': record, 'receipt': receipt})
    return receipt


def web_identity(run, record):
    identity = {'project': run.project_id, 'run': run.run_id, 'generation': run.generation}
    if 'web_slot_epoch' in record:
        identity['epoch'] = record['web_slot_epoch']
    return identity


def web_slot(run, record):
    return ted_web.slot(Path(record['root']), c.digest(web_identity(run, record)))


def stateful_operation_id(run, record, source, web):
    return c.digest({'project': run.project_id, 'run': run.run_id, 'generation': run.generation,
                     'source': source, 'web': web})


def stateful_plan_resources(run, edited_paths, declaration, *, retained=()):
    from .ted_stateful_plan import MIGRATION_NAME, MIGRATION_PATH, name, validate_operations

    migrations = {source for source in edited_paths if source.startswith(MIGRATION_PATH)} - set(retained)
    if not migrations:
        c.require(not declaration, 'ted-stateful-plan-invalid', 400)
        return [], set()
    c.require(set(declaration) == {'migration', 'operations'}
              and name(declaration['migration'], MIGRATION_NAME)
              and migrations == {MIGRATION_PATH + declaration['migration'] + '.py'},
              'ted-stateful-plan-invalid', 400)
    operations = validate_operations(declaration['operations'])
    resources = {'postgresql:ted:' + entry['table'] for entry in operations}
    return operations, resources - set(run.mandate.get('resources') or ())


def require_stateful_plan_resources(missing):
    c.require(not missing, 'ted-stateful-plan-outside-framing', 403, details={
        'missing_resources': sorted(missing),
        'action': 'amend_postgresql_resources',
    })


def managed_stateful_plan(run, identity, edited, declaration, *, retained=None):
    scoped_ted_authority(run, privileged=True)
    retained = retained or {}
    migrations = {path: digest for path, digest in retained.items() if path in edited}
    c.require(all(edited[path]['sha256'] == digest for path, digest in migrations.items()),
              'ted-reopen-migration-divergent')
    operations, missing = stateful_plan_resources(run, edited, declaration, retained=migrations)
    require_stateful_plan_resources(missing)
    plan = {'identity': identity, 'files': {source: item['sha256'] for source, item in edited.items()},
            'migration': declaration.get('migration'), 'operations': operations}
    if migrations:
        c.require(not declaration, 'ted-reopen-migration-protected')
        plan['applied_migrations'] = sorted(migrations)
    return plan


def amend_postgresql_resources(run, record, args):
    from .core.models import GitDelivery, GitSessionEffect
    from .core.run_lifecycle import guard
    from .publication_boundary import frozen

    c.require(set(args) == {'request_id', 'digest', 'plan', 'authorization'}
              and isinstance(args['plan'], dict)
              and isinstance(args['authorization'], str)
              and 20 <= len(args['authorization'].strip()) <= 4000,
              'ted-resource-amend-fields-invalid', 400)
    request_id = c.identifier(args['request_id'])
    fingerprint = c.digest(args)
    prior = Event.objects.filter(run=run, kind='ted-postgresql-resources-amended',
                                 data__request_id=request_id).first()
    if prior is not None:
        c.require(prior.data['fingerprint'] == fingerprint, 'ted-resource-amend-request-conflict')
        return prior.data['receipt']
    c.working(run)
    scoped_ted_authority(run, privileged=True)
    c.require(args['digest'] == deployment_digest(record), 'ted-resource-amend-stale')
    c.require(live_contract(run) and record.get('state') == 'ACTIVE'
              and record.get('profile') == ted_web.PROFILE
              and record.get('web_adapter', {}).get('stateful', {}).get('adapter') == 'cab-postgresql'
              and 'stateful_baseline' in record
              and record['stateful_current'] == record['stateful_baseline']
              and record['web_active'] == record['web_baseline']
              and not record.get('web_built') and not record.get('live_proof')
              and 1 <= run.stage < 7 and not work_started(run)
              and not run.finalization_evidence.exists() and not run.review and not run.suspension
              and not run.mandate.get('native_frozen_at') and not frozen(run)
              and not GitDelivery.objects.filter(run=run).exists()
              and not GitSessionEffect.objects.filter(run=run).exists(),
              'ted-resource-amend-protected')
    guard(run, allow_measurement=True, allow_held_resources=True)
    slot = web_slot(run, record)
    if os.path.lexists(slot):
        unissued_web_preparation(record, slot)
    inspect_deployment(run, record)
    edited = {path for path, file in record['files'].items() if file['baseline'] != file['current']}
    _, missing = stateful_plan_resources(run, edited, args['plan'])
    c.require(missing, 'ted-resource-amend-no-extension')
    before = run.mandate['framing_digest']
    resources = sorted(missing)
    run.mandate = {**run.mandate, 'resources': [*(run.mandate.get('resources') or ()), *resources]}
    run.mandate['framing_digest'] = c.digest({'previous': before, 'resources': resources,
                                             'intent': fingerprint})
    run.save(update_fields=['mandate', 'updated'])
    receipt = {'state': 'AMENDED', 'request_id': request_id, 'run_id': run.run_id,
               'resources_added': resources, 'previous_framing_digest': before,
               'framing_digest': run.mandate['framing_digest'], 'deployment_digest': args['digest']}
    c.event(run, 'ted-postgresql-resources-amended', {
        'request_id': request_id, 'fingerprint': fingerprint,
        'authorization': args['authorization'], 'receipt': receipt,
    })
    return receipt

def build_web_active(run, record, declaration):
    from .execution import build_active_web

    root = Path(record['root'])
    slot = web_slot(run, record)
    source = Path(record['web_source'])
    source_revision = web_build_revision(record)
    require_matching_versions(run, record)
    if record.get('concurrent'):
        from .ted_concurrent import prepared_revision, require_stable_schema

        c.require(not record.get('candidate_only') and not declaration, 'ted-candidate-activation-required')
        require_stable_schema(path for path, item in record['files'].items() if item['baseline'] != item['current'])
        prepared_revision(run, record)
    if 'stateful_baseline' in record and record['web_active'] == record['web_baseline']:
        edited = {path for path, file in record['files'].items() if file['baseline'] != file['current']}
        _, missing = stateful_plan_resources(run, edited, declaration,
                                             retained=record.get('applied_migrations', ()))
        require_stateful_plan_resources(missing)
    if slot.exists():
        inspect_files(run, record)
        ted_web.trusted(slot)
        journal = read_json(slot / 'intent.json')
        c.require(isinstance(journal, dict) and journal.get('source_revision') == source_revision
                  and journal.get('root') == str(root) and journal.get('baseline') == record['web_baseline']
                  and not journal.get('restore_requested'),
                  'ted-web-switch-uncertain')
    else:
        inspect_deployment(run, record)
        output = source.parent / ('.ted-build-' + uuid.uuid4().hex)
        build_active_web(run, source.parent, source, output, record['web_adapter']['argv'])
        if record.get('concurrent'):
            files = ted_web.inventory(output, owner=run.actor.uid)
            c.require(ted_package.payload_digest(files) == record['candidate_build']['web'],
                      'ted-candidate-build-stale')
        inspect_deployment(run, record)
        options = dict(owner=run.actor.uid, expected=record['web_baseline'],
                       definition=record['web_adapter'], source_revision=source_revision)
        if 'template_assets' in record:
            with template_asset_snapshot(run, record, record['template_assets']) as (assets_root, manifest):
                c.require(manifest == record['template_assets'], 'ted-template-assets-divergent')
                journal = ted_web.prepare(root, output, slot, template_assets=(assets_root, manifest), **options)
        else:
            journal = ted_web.prepare(root, output, slot, **options)
    preserve_web_candidate_sources(run, record, slot, journal)
    if 'stateful_baseline' in record:
        controller = record['web_adapter']['stateful']
        if 'stateful_operation' not in journal:
            journal['stateful_operation'] = stateful_operation_id(
                run, record, source_revision, journal['candidate'],
            )
            atomic_json(slot / 'intent.json', journal)
        if 'stateful_candidate' not in journal:
            edited = {}
            for path, item in record['files'].items():
                if item['baseline'] == item['current']:
                    continue
                actual = deployment_file(run, record, item['deployed'])
                c.require(actual['digest'] == item['current'], 'ted-deployment-drift:' + path)
                edited[path] = {'sha256': actual['digest'], 'content': actual['text']}
            request = {}
            if controller.get('adapter') == 'cab-postgresql':
                identity = {'project': run.project_id, 'run': run.run_id, 'generation': run.generation}
                scope = managed_stateful_plan(run, identity, edited, declaration,
                                              retained=record.get('applied_migrations'))
                request = {'identity': identity, 'plan': scope}
                if 'stateful_plan' in journal:
                    c.require(journal['stateful_plan'] == c.digest(scope), 'ted-stateful-plan-divergent')
                else:
                    journal['stateful_plan'] = c.digest(scope)
                    atomic_json(slot / 'intent.json', journal)
            else:
                c.require(not declaration, 'ted-stateful-adapter-invalid', 400)
            plan = ted_web.stateful_request(
                controller, 'prepare', operation=journal['stateful_operation'],
                baseline=record['stateful_baseline'], web=journal['candidate'],
                source=source_revision, files=edited, **request,
            )
            journal['stateful_candidate'] = ted_web.stateful_revision(plan)
            c.require(journal['stateful_candidate'] != record['stateful_baseline'],
                      'ted-stateful-revision-not-observed')
            atomic_json(slot / 'intent.json', journal)
        ted_web.stateful_transition(controller, slot, journal, 'apply', 'APPLIED',
                                    journal['stateful_candidate'])
    ted_web.activate(root, slot, journal)
    updated = {**record, 'web_active': journal['candidate'],
               'live_checks': journal['checks'], 'web_built': source_revision}
    if 'stateful_baseline' in record:
        updated['stateful_current'] = journal['stateful_candidate']
    updated.pop('live_proof', None)
    return updated


def qualify(run, deployment, *, retry=False):
    if live_contract(run) and isinstance(deployment, dict) and deployment.get('profile') == ted_web.PROFILE:
        return qualify_web(run, deployment, retry=retry)
    if live_contract(run):
        catalogue = isinstance(deployment, dict) and deployment.get('profile') == CATALOGUE
        fields = {'profile', 'files'} if catalogue else {'root', 'version_file', 'files'}
        c.require(isinstance(deployment, dict)
                  and set(deployment) == fields | {'consumer', 'checks'},
                  'ted-active-consumer-required')
        profile = deployment['consumer']
        checks = deployment['checks']
        c.require(isinstance(profile, dict) and set(profile) == {'origin', 'witness_path', 'name'}
                  and all(isinstance(item, str) for item in profile.values()),
                  'ted-active-consumer-invalid', 400)
        c.require(isinstance(checks, dict) and 1 <= len(checks) <= 16,
                  'ted-live-checks-required', 400)
        try:
            ted_live_evidence.local_origin(profile['origin'])
            ted_live_evidence.absolute_route(profile['witness_path'])
            for path, digest in checks.items():
                ted_live_evidence.absolute_route(path)
                c.require(path != profile['witness_path'] and isinstance(digest, str)
                          and ted_live_evidence.DIGEST.fullmatch(digest),
                          'ted-live-check-invalid', 400)
        except ted_live_evidence.LiveEvidenceError as error:
            raise c.Refused(str(error), 400) from error
        descriptor = {k: deployment[k] for k in fields}
        if catalogue:
            record, mappings = catalogue_profile(run, descriptor)
            record = qualify_files(run, record, mappings)
        elif descriptor['root'] == str(ted_package.ROOT):
            record = qualify_active_package(run, descriptor)
        else:
            record = qualify_local(run, descriptor)
        if record.get('active_package'):
            c.require(profile['name'] == 'cab' and
                      profile['witness_path'] == '/ted-actif/empreinte/' + run.project_id + '/' + run.run_id + '/',
                      'ted-active-package-consumer-divergent', 403)
        record.update(consumer={**profile, 'deployment_root': record['root']}, live_checks=checks)
        c.require(current_consumer(record).digest == live_revision(record),
                  'ted-live-baseline-divergent')
        return record
    if isinstance(deployment, dict) and deployment.get('profile') == PROJECT_WORKTREE:
        c.require(deployment == {'profile': PROJECT_WORKTREE}, 'ted-project-worktree-fields-invalid', 400)
        project, worktree = worktree_project(run)
        c.require(c.writable(run.actor, Path(project.root)), 'ted-rights-unavailable', 403)
        record = {'state': 'ACTIVE', 'profile': PROJECT_WORKTREE, 'root': project.root,
                  'identity': worktree['identity'], 'version': source_version(run)}
        worktree_snapshot(run, record)
        return record
    if isinstance(deployment, dict) and deployment.get('profile') == CATALOGUE:
        record, mappings = catalogue_profile(run, deployment)
        return qualify_files(run, record, mappings)
    if (isinstance(deployment, dict) and deployment.get('root') == str(ted_package.ROOT)
            and deployment.get('version_file') == ted_package.MARKER):
        return package_profile(run, deployment)
    return qualify_local(run, deployment)


def qualify_local(run, deployment):
    c.require(isinstance(deployment, dict) and set(deployment) == {'root', 'version_file', 'files'},
              'ted-deployment-invalid', 400)
    root = deployment['root']
    c.require(isinstance(root, str) and Path(root).is_absolute(), 'ted-deployment-invalid', 400)
    target, source = Path(root), Path(run.project.root)
    c.require(target.resolve() == target and target.is_dir() and str(target) == root
              and target != Path('/') and not source.is_relative_to(target)
              and not target.is_relative_to(source), 'ted-deployment-unavailable')
    marker = deployment['version_file']
    c.require(isinstance(marker, str) and str(Path(marker)) == marker, 'ted-version-file-invalid', 400)
    current_version = version(run, root, marker)
    mappings = deployment['files']
    c.require(isinstance(mappings, dict) and 0 < len(mappings) <= 64
              and all(isinstance(name, str) and str(Path(name)) == name
                      for name in (*mappings.keys(), *mappings.values()))
              and len(set(mappings.values())) == len(mappings) and marker not in mappings.values(),
              'ted-files-invalid', 400)
    return qualify_files(run, {'root':root, 'version_file':marker, 'version':current_version}, mappings)


def qualify_files(run, record, mappings):
    from .core.models import Lease
    from .stage_reservations import deployment_conflict, deployment_key
    from .resource_reservations import overlaps

    package = record.get('profile') == ted_package.PROFILE
    root = deployment_source_root(run)
    shared_source = (root != run.project.root or record.get('active_package') is True
                     or record.get('profile') in (CATALOGUE, ted_package.PROFILE))
    key = deployment_key(record)
    held = Lease.objects.filter(state='HELD', resource__key__startswith='deployment:').exclude(run=run)
    c.require(not deployment_conflict(run, key) and not any(
        overlaps(key, other) for other in held.values_list('resource_id', flat=True)
    ), 'ted-deployment-reserved')

    files, backups = {}, {}
    for item, name in sorted(mappings.items()):
        c.require(framed(run, item), 'ted-source-outside-framing', 403)
        original = file(run, root, item, catalogue_source=shared_source)
        installed = deployment_file(run, record, name)
        c.require(original['editable'] and (package or installed['editable']), 'ted-rights-unavailable', 403)
        c.require(original['digest'] == installed['digest'], 'ted-baseline-divergent')
        files[item] = {'deployed': name, 'baseline': installed['digest'], 'current': installed['digest']}
        backups[item] = installed['text']
    for item, text in backups.items():
        path = backup_path(run, item)
        atomic_json(path, {'text': text})
        c.require(read_json(path) == {'text': text}, 'ted-restore-point-unavailable')
    return {**record, 'state':'ACTIVE', 'files':files, 'effective_versioning':True}


def check_deployment_version(run, record):
    if record.get('active_package'):
        c.require(ted_package.digest(ted_package.ROOT / ted_package.MARKER, trusted=True)
                  == record['marker_digest'], 'ted-active-package-preimage-divergent')
        return
    profile = record.get('profile')
    root = record.get('version_root', record['root'])
    observed, marker_digest = version_marker(run, root, record['version_file'], profile)
    c.require(observed == record['version'] and (profile != CATALOGUE or marker_digest == record['marker_digest']),
              'ted-version-mismatch')


def inspect_reported_web_files(run, record):
    root = deployment_source_root(run)
    for source, item in record['files'].items():
        present = file(run, root, source, catalogue_source=True)
        c.require(present['digest'] == item['current'], 'ted-source-drift:' + source)


def prepare_reported_web(run, record):
    from .session_delivery import delivery_version_order
    from .stage_reservations import deployment_key, require_uses

    c.require(record.get('state') == 'REPORTED' and record.get('profile') == ted_web.PROFILE,
              'ted-report-required')
    require_uses(run, resources=[deployment_key(record)])
    descriptor = resolve_web_adapter(run, record)
    c.require(descriptor == record['web_adapter'], 'ted-web-adapter-changed')
    version, marker = ted_web.version(descriptor)
    c.require(version == source_version(run)
              and delivery_version_order(version) >= delivery_version_order(record['version']),
              'ted-version-mismatch')
    if version == record['version']:
        c.require(marker == record['marker_digest'], 'ted-version-mismatch')
    inspect_reported_web_files(run, record)
    active_root = Path(record['root'])
    live_digest = ted_web.revision(active_root)
    checks = record['live_checks']
    if live_digest != record['web_active']:
        from .shared_delivery_recovery import KEY
        from .workshops import workshop

        shared = run.configuration.get(KEY, {})
        c.require(shared.get('version') == version and version != record['version']
                  and shared.get('delivery_id'), 'ted-web-deployment-drift')
        source_root = Path(deployment_source_root(run))
        base = c.safe_path(source_root, descriptor['source_dir'])
        candidate = workshop(run, testing=True) / ted_package.CANDIDATE
        if os.path.lexists(candidate):
            info = candidate.lstat()
            c.require(stat.S_ISDIR(info.st_mode) and info.st_uid == run.actor.uid,
                      'ted-web-retry-candidate-untrusted')
            candidate.rename(candidate.with_name('.ted-before-rebuild-' + uuid.uuid4().hex))
        built = build_web_reference(run, descriptor, base, candidate)
        c.require(ted_package.payload_digest(built) == live_digest, 'ted-web-baseline-build-divergent')
        inspect_reported_web_files(run, record)
        checks = ted_web.routes(descriptor, built)
    try:
        proof = ted_live_evidence.verify(live_consumer(record), live_digest, checks)
    except ted_live_evidence.LiveEvidenceError as error:
        raise c.Refused(str(error)) from error
    updated = {**record, 'version': version, 'marker_digest': marker, 'live_proof': proof,
               'web_active': live_digest, 'live_checks': checks}
    save(run, updated)
    c.event(run, 'ted-reported-web-requalified', {
        'previous_version': record['version'], 'version': version,
        'deployment_digest': deployment_digest(updated), 'live_digest': proof['digest'],
    })


def inspect_files(run, record):
    if record.get('profile') == ted_web.PROFILE and record['state'] == 'REPORTED':
        inspect_reported_web_files(run, record)
        return
    for source, item in record['files'].items():
        present = deployment_file(run, record, item['deployed'])
        if 'stateful_baseline' in record and item['baseline'] is None:
            c.require(present['digest'] == item['current'], 'ted-deployment-drift:' + source)
            continue
        c.require(present['digest'] == item['current'], 'ted-deployment-drift:' + source)


def resolve_web_adapter(run, record):
    if 'stateful_baseline' in record:
        return ted_web.resolve_adapter(run.project_id, stateful=True)
    return ted_web.resolve_adapter(run.project_id)


def require_matching_versions(run, record):
    admitted = record['version']
    if record.get('profile') == ted_web.PROFILE:
        current = resolve_web_adapter(run, record)
        c.require(current == record['web_adapter'], 'ted-web-adapter-changed')
        deployed, marker = ted_web.version(current)
        c.require(marker == record['marker_digest'], 'ted-version-mismatch')
    elif record.get('active_package') or record.get('profile') == ted_package.PROFILE:
        marker = ted_package.ROOT / ted_package.MARKER
        c.require(ted_package.digest(marker, trusted=True) == record['marker_digest'],
                  'ted-version-mismatch')
        deployed = admitted
    else:
        deployed, marker_digest = effective_host_version(run, record)
        if record.get('profile') == CATALOGUE:
            c.require(marker_digest == record['marker_digest'], 'ted-version-mismatch')
    c.require(admitted and admitted == deployed == source_version(run), 'ted-version-mismatch')


def package_candidate(record):
    files = {item['deployed'].removeprefix('python/'): item for item in record['files'].values()
             if item['deployed'].startswith('python/')}
    options = {
        'marker_digest': record['marker_digest'],
        'payload_digest': record['payload_digest'],
        'baselines': {path: item['baseline'] for path, item in files.items()},
        'overrides': {path: item['current'] for path, item in files.items()},
    }
    if 'frontend_files' in record:
        options.update(frontend=True, frontend_files={**record['frontend_files'], **{
            item['deployed'].removeprefix('frontend/'):item['current']
            for item in files if item['deployed'].startswith('frontend/')}})
    return options


def rebuild_web(run, record, *, baseline=False):
    from .execution import build_ted_web

    identifier = uuid.uuid4().hex
    build_ted_web(run, record['root'], identifier)
    built = package_worker(run, 'adopt-web', directory=record['root'], build_id=identifier,
                           baseline=baseline, installed_web_digest=record['installed_web_digest'],
                           **package_candidate(record))
    return {**record, 'build_digest': built['web_digest'], 'build_revision': deployment_digest(record),
            'preview': None}


def require_current_web(record, deployment):
    if record.get('profile') == ted_web.PROFILE:
        c.require(record.get('web_built') == web_build_revision(record), 'ted-web-build-required')
    if 'frontend_files' in record:
        c.require(record.get('build_revision') == deployment, 'ted-package-web-rebuild-required')


def inspect_deployment(run, record):
    from .version_skill import publication_only

    if record.get('profile') == PROJECT_WORKTREE:
        return worktree_snapshot(run, record)
    if publication_only(run):
        require_matching_versions(run, record)
    if record.get('profile') == ted_package.PROFILE:
        from .core.models import Workshop

        workshop = Workshop.objects.filter(run=run).first()
        parent = Path(record['root']).parent
        c.require(workshop is not None and workshop.path == str(parent), 'ted-package-workshop-invalid')
        try:
            info = parent.lstat()
        except OSError as error:
            raise c.Refused('ted-package-workshop-invalid', 409) from error
        c.require((info.st_dev, info.st_ino, info.st_uid) ==
                  (workshop.device, workshop.inode, run.actor.uid), 'ted-package-workshop-invalid')
        package_worker(run, 'verify', directory=record['root'],
                       build_digest=record.get('build_digest'),
                       **package_candidate(record))
        return deployment_digest(record)
    if record.get('profile') == ted_web.PROFILE:
        c.require(ted_web.revision(Path(record['root'])) == record['web_active'],
                  'ted-web-deployment-drift')
    elif not publication_only(run) and not record.get('effective_versioning'):
        check_deployment_version(run, record)
    inspect_files(run, record)
    return deployment_digest(record)


def deployment_digest(record):
    keys = ('root', 'version', 'files')
    if record.get('profile') == CATALOGUE:
        keys += ('profile', 'marker_digest')
    if record.get('profile') == ted_package.PROFILE:
        keys += ('profile', 'marker_digest', 'payload_digest')
    if record.get('profile') == ted_web.PROFILE:
        keys += ('profile', 'marker_digest', 'web_active', 'web_adapter')
    if 'web_slot_epoch' in record:
        keys += ('web_slot_epoch',)
    if 'shared_batch' in record:
        keys += ('shared_batch',)
    if 'stateful_current' in record:
        keys += ('stateful_current',)
    if 'template_assets' in record:
        keys += ('template_assets',)
    if 'frontend_files' in record:
        keys += ('installed_web_digest', 'frontend_files')
    evidence = {key: record[key] for key in keys}
    if record.get('profile') == ted_package.PROFILE:
        from . import __version__

        if __version__ != record['version']:
            evidence['engine_version'] = __version__
    return c.digest(evidence)


def reported_git_source_verification(run, record, data):
    """Sépare la requalification d'une base Git du déploiement déjà reporté."""
    if (record.get('profile') != ted_web.PROFILE or record.get('state') != 'REPORTED'
            or data['kind'] != 'local' or data.get('phase') != 'verification'
            or data.get('write_paths') or data.get('resources') or data.get('host_authorization')):
        return False

    from .core.run_evidence import reported_ted_events, ted_report_rule
    from .git_workspaces import view
    from .session_delivery import git_only_scope

    if not git_only_scope(run):
        return False
    plan = FinalizationPlan.objects.filter(run=run).first()
    if not plan:
        return False
    policy = plan.policy
    if (not any(ted_report_rule(rule) for rule in policy.get('requirements', ()))
            or not any(rule['executor'] == 'local' and rule['argv'] == data.get('argv')
                       for rule in policy.get('checks', ()))):
        return False
    workspace = view(run)
    if workspace['state'] != 'PREPARED' or not Event.objects.filter(
        run=run, kind='git-worktree-open-index-reconciled',
        data__receipt__state='RECONCILED', data__receipt__target=workspace['base'],
    ).exists():
        return False
    reported_ted_events(run, record)
    return True


def route_operation(run, data):
    from . import ted_concurrent

    c.require(not {'ted_environment', 'ted_candidate'} & data.keys(), 'ted-environment-server-only', 403)
    if not selected(run) or data['kind'] == 'native':
        return data
    record = state(run)
    if record.get('state') in ('FALLBACK', 'RESTORED'):
        return data
    c.require(record.get('state') in OPEN, 'ted-preflight-required')
    if record.get('profile') == PROJECT_WORKTREE and data.get('phase') == 'write':
        c.require(data['kind'] == 'local' and data.get('write_paths'), 'ted-write-protected')
        worktree_project(run, record)
        return data
    c.require(data['kind'] == 'local' and data.get('phase') in ('test', 'verification')
              and not data.get('write_paths') and not data.get('host_authorization'),
              'ted-host-test-required')
    if reported_git_source_verification(run, record, data):
        return data
    if ted_concurrent.private(record):
        return {**data, 'ted_environment': ted_concurrent.prepared_revision(run, record), 'ted_candidate': True}
    ted_concurrent.require_shared_target(run, record)
    deployment = inspect_deployment(run, record)
    require_current_web(record, deployment)
    return {**data, 'ted_environment': deployment}


def operation_deployment_resource(run, request):
    from .stage_reservations import deployment_key

    record = state(run)
    if ('ted_environment' in request and request.get('ted_candidate') is not True
            and not record.get('shared_batch')):
        return deployment_key(record)
    return None


def execution_target(run, expected, *, candidate=False):
    from . import ted_concurrent

    record = state(run)
    c.require(candidate == ted_concurrent.private(record), 'ted-test-deployment-changed')
    if candidate:
        c.require(ted_concurrent.prepared_revision(run, record) == expected, 'ted-test-deployment-changed')
        return record['web_source']
    ted_concurrent.require_shared_target(run, record)
    c.require(record.get('state') in ('ACTIVE', 'REVIEWED', 'REPORTED')
              and inspect_deployment(run, record) == expected, 'ted-test-deployment-changed')
    require_current_web(record, expected)
    return record.get('test_root', record['root'])


def passed(run, deployment):
    candidates = Operation.objects.filter(run=run, request__ted_environment=deployment).order_by('-pk')
    latest = {}
    for operation in candidates:
        latest.setdefault(tuple(operation.request['argv']), operation)
    plan = FinalizationPlan.objects.filter(run=run).first()
    required = {tuple(check['argv']) for check in plan.policy.get('checks', [])} if plan else set()
    checks = [latest[argv] for argv in required if argv in latest] if required else list(latest.values())
    return len(checks) >= max(len(required), 1) and all(
        op.state == 'COMPLETED' and op.receipt.get('exit_code') == 0
        and op.receipt.get('ted_environment') == deployment for op in checks)


def restore(run, record):
    if record.get('profile') == ted_package.PROFILE:
        inspect_deployment(run, record)
    if record.get('profile') == ted_web.PROFILE:
        require_matching_versions(run, record)
        root = Path(record['root'])
        slot = web_slot(run, record)
        journal = read_json(slot / 'intent.json')
        c.require(journal is not None and journal['candidate'] == record['web_active'],
                  'ted-web-switch-uncertain')
        inspect_files(run, record)
        journal['restore_requested'] = True
        atomic_json(slot / 'intent.json', journal)
        ted_web.restore(root, slot, journal)
        record = {**record, 'web_active': record['web_baseline'], 'live_checks': record['web_baseline_checks']}
        if 'stateful_baseline' in record:
            ted_web.stateful_transition(record['web_adapter']['stateful'], slot, journal, 'restore',
                                        'RESTORED', record['stateful_baseline'])
            record['stateful_current'] = record['stateful_baseline']
        # Le retour actif n’efface pas la copie privée du candidat, y compris les ajouts.
        inspect_deployment(run, record)
        return {**record, 'state': 'RESTORED'}
    elif not record.get('effective_versioning'):
        check_deployment_version(run, record)
    writes = {}
    for source, item in record['files'].items():
        present = deployment_file(run, record, item['deployed'])
        c.require(present['digest'] in (item['baseline'], item['current']),
                  'ted-deployment-drift:' + source)
        if item['baseline'] == present['digest']:
            continue
        path = backup_path(run, source)
        backup = read_json(path, {})
        text = backup.get('text')
        c.require(isinstance(text, str) and hashlib.sha256(text.encode()).hexdigest() == item['baseline'],
                  'ted-restore-point-unavailable')
        writes[source] = text
    for source, text in writes.items():
        item = record['files'][source]
        deployment_file(run, record, item['deployed'], expected=item['current'], content=text)
    for item in record['files'].values():
        item['current'] = item['baseline']
    inspect_deployment(run, record)
    return {**record, 'state': 'RESTORED', **({'preview': None} if 'frontend_files' in record else {})}


def write(run, root, name, before, content, *, deadline=None, catalogue_source=False, allow_create=False):
    c.require(isinstance(content, str), 'ted-content-invalid', 400)
    return file(run, root, name, catalogue_source=catalogue_source, allow_create=allow_create,
                digest=before, content=content,
                deadline=min(deadline if deadline is not None else float('inf'), time.time() + 5))


def report(run, record):
    deployment = inspect_deployment(run, record)
    require_current_web(record, deployment)
    c.require(record['review'] == deployment and passed(run, deployment), 'ted-report-unreviewed')
    if 'template_assets' in record:
        with template_asset_snapshot(run, record, record['template_assets']) as (_, manifest):
            c.require(manifest == record['template_assets'], 'ted-template-assets-divergent')
    from .core.models import GitFileReservation
    from .resource_reservations import live
    changed = {source: item for source, item in record['files'].items() if item['baseline'] != item['current']}
    targets = {}
    root = deployment_source_root(run)
    catalogue = (root != run.project.root or record.get('active_package') is True
                 or record.get('profile') in (CATALOGUE, ted_package.PROFILE, ted_web.PROFILE))
    for source, item in changed.items():
        reservation = GitFileReservation.objects.filter(git_index__session=run.coding_session,
                                                        project=run.project, path=source, active=True).first()
        lease = live('git', reservation.pk).filter(run=run).first() if reservation else None
        c.require(lease is not None, 'ted-source-reservation-required:' + source, 409)
        original = file(run, root, source, catalogue_source=catalogue, allow_create=item['baseline'] is None)
        c.require(original['digest'] in (item.get('source_baseline', item['baseline']), item['current'])
                  and original['editable'],
                  'ted-source-drift:' + source)
        targets[source] = (original['digest'], lease.expires.timestamp())
    from .version_skill import publication_only
    if publication_only(run):
        require_matching_versions(run, record)
    for source, (old, deadline) in targets.items():
        item = changed[source]
        installed = deployment_file(run, record, item['deployed'])
        c.require(installed['digest'] == item['current'], 'ted-deployment-drift:' + source)
        if old != item['current']:
            write(run, root, source, old, installed['text'], deadline=deadline, catalogue_source=catalogue,
                  allow_create=item['baseline'] is None)
    c.require(deployment_source_root(run) == root, 'ted-source-worktree-divergent')
    c.require(all(file(run, root, source, catalogue_source=catalogue)['digest'] == item['current']
                  for source, item in changed.items()), 'ted-report-unverified')
    return {**record, 'state': 'REPORTED'}


def capture_preview(run, record, request_id):
    c.require('frontend_files' in record, 'ted-preview-frontend-required', 400)
    deployment = inspect_deployment(run, record)
    require_current_web(record, deployment)
    operation = Operation.objects.filter(run=run, request_id=c.identifier(request_id),
        request__ted_environment=deployment, state='COMPLETED', receipt__exit_code=0).first()
    c.require(operation is not None and operation.receipt.get('ted_environment') == deployment,
              'ted-preview-test-unproven')
    artifact = package_worker(run, 'preview', directory=record['root'], marker_digest=record['marker_digest'],
                              request_id=operation.request_id)
    c.require(operation.created.timestamp() <= artifact['modified'] <= operation.updated.timestamp(),
              'ted-preview-test-unproven')
    return {**record, 'preview': {'sha256': artifact['sha256'], 'revision': deployment,
                                  'request_id': operation.request_id}}


def command(actor, run, action, args):
    try:
        deployment = args.get('deployment')
        if (action == 'preflight' and live_contract(run) and isinstance(deployment, dict)
                and deployment.get('root') == str(ted_package.ROOT)
                and active_package_grant(run) is None):
            prepare_active_package_authority(actor, run, deployment)
        with transaction.atomic():
            return _command(actor, run, action, args)
    except ted_web.WebDeploymentError as error:
        raise c.Refused(str(error)) from error


def _command(actor, run, action, args):
    from . import ted_concurrent
    from . import ted_recipe
    from .resource_reservations import git_guard, resource_guard
    from .stage_reservations import deployment_keys, require_uses
    from .stage_protocol import authority
    if action in ('report', 'reopen_reported', 'rebase_active_after_cabu', 'qualify_git_merge'):
        git_guard()
    run = c.run_scope(actor, run.run_id, run.project_id, lock=True, owner=False)
    c.require(selected(run) and actor.pk in (run.actor_id, run.mandate.get('orchestrator_id')),
              'ted-mandate-required', 403)
    record = state(run)
    if action == 'status':
        return view(record, run)
    if action == 'qualify_git_merge':
        c.require(run.mode == 'direct' and actor.pk == run.actor_id, 'ted-git-merge-owner-required', 403)
        resource_guard()
        return qualify_git_merge(run, record, args)
    if ted_recipe.enabled(run):
        c.require(action in ('preflight', 'edit', 'prepare_candidate') and not ted_recipe.sealed(run),
                  'ted-recipe-action-protected', 403)
        if action == 'preflight':
            proposed = args.get('deployment')
            c.require(isinstance(proposed, dict) and proposed.get('profile') == ted_web.PROFILE
                      and proposed.get('concurrent') is True, 'ted-recipe-private-profile-required', 400)
    if ted_concurrent.private(record):
        c.require(action in ('edit', 'prepare_candidate', 'queue_candidate', 'leave_queue', 'admit_candidate',
                            'prepare_shared', 'activate_shared', 'restore_shared'),
                  'ted-candidate-activation-required')
        c.require(action != 'admit_candidate' or not record.get('shared'), 'ted-shared-admission-required')
    if record.get('shared_batch'):
        c.require(action in ('activate_shared', 'restore_shared', 'live_check', 'review', 'report'),
                  'ted-shared-generation-protected')
    if action == 'amend_preflight':
        c.require(authority(actor, run), 'ted-preflight-protected', 403)
        return amend_web_preflight(run, record, args)
    if action == 'amend_postgresql_resources':
        c.require(authority(actor, run) and actor.pk == run.actor_id, 'ted-resource-amend-protected', 403)
        resource_guard()
        return amend_postgresql_resources(run, record, args)
    if action == 'rebase_active_after_cabu':
        from .ted_active_rebase import rebase

        resource_guard()
        return rebase(actor, run, record, args)
    if action == 'reopen_reported':
        c.require(authority(actor, run) and actor.pk == run.actor_id, 'ted-reopen-protected', 403)
        resource_guard()
        return reopen_reported_web(run, record, args)
    c.working(run)
    c.require(c.no_pending(run), 'ted-effects-protected')
    proposed = args.get('deployment')
    private_preflight = (action == 'preflight' and isinstance(proposed, dict)
                         and proposed.get('profile') == ted_web.PROFILE and proposed.get('concurrent') is True)
    private_edit = ted_concurrent.private(record) and action in ('edit', 'prepare_candidate')
    private_composition = action == 'prepare_shared' and ted_concurrent.private(record)
    if not (private_preflight or private_edit or private_composition):
        resource_guard()
    if (action in ('edit', 'review', 'restore', 'report', 'build', 'preview', 'rebase', 'template_assets', 'live_check')
            and not private_edit and not record.get('shared_batch')
            and (record.get('state') in OPEN or action == 'rebase' and args.get('after_restore') is True)):
        require_uses(run, resources=deployment_keys(record))
    worktree = record.get('profile') == PROJECT_WORKTREE
    if worktree:
        c.require(action not in ('edit', 'restore', 'rebase'), 'ted-project-worktree-use-reserved-writes')
    if action == 'preflight':
        deployment = args.get('deployment')
        active_web = (live_contract(run) and isinstance(deployment, dict)
                      and deployment.get('profile') == ted_web.PROFILE)
        intent = c.digest(deployment) if active_web else None
        web_retry = (active_web and record.get('state') == 'REFUSED' and not record.get('installed_version')
                     and record.get('web_preflight_intent') in (None, intent))
        package_retry = (live_contract(run) and isinstance(deployment, dict)
                         and deployment.get('root') == str(ted_package.ROOT)
                         and active_package_retry_grant(run, record) is not None)
        retry = web_retry or package_retry
        c.require(authority(actor, run) and (not record or retry) and run.stage == 1
                  and not work_started(run), 'ted-preflight-protected')
        if retry:
            require_clear_preflight_retry(run)
            c.event(run, 'ted-preflight-refusal-retained', {
                'reason': record['reason'], 'digest': c.digest(record),
            })
        try:
            record = qualify(run, deployment, retry=retry)
        except (c.Refused, OSError, RuntimeError, ted_web.WebDeploymentError, ted_live_evidence.LiveEvidenceError) as error:
            reason = str(error) if isinstance(error, (ted_web.WebDeploymentError, ted_live_evidence.LiveEvidenceError)) else None
            record = {'state': 'REFUSED' if live_contract(run) else 'FALLBACK',
                      'reason': reason or getattr(error, 'code', 'ted-restore-point-unavailable')}
            if record['reason'] == 'ted-package-reported-deployment-pending-package':
                record['reconciliation'] = error.details
            if active_web:
                record['web_preflight_intent'] = intent
            if isinstance(deployment, dict) and deployment.get('root') == str(ted_package.ROOT):
                from . import __version__

                record['installed_version'] = __version__
    elif action in ('prepare_shared', 'activate_shared', 'restore_shared'):
        c.require(record.get('shared') and actor.pk == run.actor_id,
                  'ted-shared-owner-required', 403)
        if action == 'prepare_shared':
            c.require(private_composition and run.stage == 6 and not web_slot(run, record).exists(),
                      'ted-shared-composition-protected')
            require_uses(run)
            record = ted_concurrent.prepare_shared(run, record, args)
        elif action == 'activate_shared':
            c.require(run.stage == 6 or record.get('shared_batch'), 'ted-shared-admission-required')
            record = ted_concurrent.activate_shared(run, record, args)
        else:
            record = ted_concurrent.restore_shared(run, record, args)
    elif action in ('prepare_candidate', 'queue_candidate', 'leave_queue', 'admit_candidate'):
        c.require(ted_concurrent.private(record) and not args and actor.pk == run.actor_id
                  and run.stage == 6, 'ted-candidate-action-protected', 403)
        if action != 'leave_queue':
            require_uses(run)
        if action == 'prepare_candidate':
            record = ted_concurrent.prepare(run, record)
        elif action == 'queue_candidate':
            record = ted_concurrent.enqueue(run, record)
        elif action == 'leave_queue':
            record.pop('queue_revision', None)
            record.pop('queue_ticket', None)
        else:
            record = ted_concurrent.admit(run, record)
    elif action == 'rebase':
        c.require(authority(actor, run) and run.stage < 7, 'ted-rebase-protected')
        record = (refresh_web_preflight(run, record, args) if record.get('profile') == ted_web.PROFILE
                  else rebase_version(run, record, args))
    elif action == 'template_assets':
        c.require(actor.pk == run.actor_id and record.get('state') == 'ACTIVE'
                  and record.get('profile') == ted_web.PROFILE and 'stateful_baseline' in record
                  and not os.path.lexists(web_slot(run, record)), 'ted-write-protected')
        c.require(set(args) == {'paths'}, 'ted-template-assets-invalid', 400)
        inspect_deployment(run, record)
        with template_asset_snapshot(run, record, args['paths']) as (_, manifest):
            record['template_assets'] = manifest
    elif action == 'edit':
        c.require(actor.pk == run.actor_id and record.get('state') == 'ACTIVE', 'ted-write-protected')
        if record.get('profile') == ted_web.PROFILE:
            c.require(not web_slot(run, record).exists(), 'ted-web-active-revision-protected')
        source = args.get('source')
        c.require(isinstance(source, str) and source in record['files'], 'ted-source-outside-framing', 403)
        if record.get('concurrent'):
            c.require(private_edit and run.stage == 6, 'ted-candidate-action-protected')
            require_uses(run)
            ted_concurrent.require_stable_schema([source])
            inspect_files(run, record)
            record.pop('candidate_build', None)
            record.pop('shared_build', None)
            record.pop('queue_revision', None)
            record.pop('queue_ticket', None)
        else:
            inspect_deployment(run, record)
        c.require(source not in record.get('applied_migrations', {}), 'ted-reopen-migration-protected')
        item = record['files'][source]
        c.require(args.get('expected_digest') == item['current'], 'ted-base-changed')
        result = deployment_file(run, record, item['deployed'], expected=item['current'], content=args.get('content'))
        item['current'] = result['digest']
        record.pop('live_proof', None)
        if 'frontend_files' in record:
            record['preview'] = None
    elif action == 'build':
        c.require(actor.pk == run.actor_id and record.get('state') == 'ACTIVE', 'ted-write-protected')
        if record.get('profile') == ted_web.PROFILE:
            c.require(not args or record.get('web_adapter', {}).get('stateful', {}).get('adapter')
                      == 'cab-postgresql', 'ted-stateful-plan-invalid', 400)
            record = build_web_active(run, record, args)
        else:
            c.require(not args and 'frontend_files' in record, 'ted-write-protected')
            inspect_deployment(run, record)
            record = rebuild_web(run, record)
    elif action == 'preview':
        c.require(actor.pk == run.actor_id and record.get('state') in OPEN, 'ted-preview-protected')
        record = capture_preview(run, record, args.get('request_id'))
    elif action == 'live_check':
        ted_concurrent.require_shared_target(run, record)
        c.require(live_contract(run) and record.get('state') == 'ACTIVE'
                  and authority(actor, run) and not args, 'ted-live-check-protected')
        deployment = inspect_deployment(run, record)
        require_current_web(record, deployment)
        if record.get('shared_batch'):
            c.require(not record.get('shared_rejected'), 'ted-shared-contribution-rejected')
            c.require(ted_concurrent.runtime_and_schema(run) == record['shared_batch']['components'],
                      'ted-shared-runtime-divergent')
        try:
            proof = ted_live_evidence.verify(
                live_consumer(record), live_revision(record), record['live_checks'], **live_options(record),
            )
        except ted_live_evidence.LiveEvidenceError as error:
            record['live_failure'] = str(error)
            record.pop('live_proof', None)
            if record.get('shared_batch'):
                record['shared_rejected'] = True
            else:
                record = restore(run, record)
                if live_contract(run):
                    record['state'] = 'RESTORE_PENDING'
        else:
            record['live_proof'] = proof
    elif action == 'confirm_live_restore':
        c.require(live_contract(run) and record.get('state') == 'RESTORE_PENDING'
                  and authority(actor, run) and not args, 'ted-live-restore-protected')
        require_uses(run, resources=deployment_keys(record))
        inspect_deployment(run, record)
        if record.get('profile') == ted_web.PROFILE:
            try:
                ted_live_evidence.verify(live_consumer(record), live_revision(record), record['live_checks'],
                                         **live_options(record))
            except ted_live_evidence.LiveEvidenceError as error:
                raise c.Refused('ted-live-restore-unverified') from error
        else:
            c.require(current_consumer(record).digest == live_revision(record), 'ted-live-restore-unverified')
        record['state'] = 'RESTORED'
    elif action == 'review':
        ted_concurrent.require_shared_target(run, record)
        states = OPEN if worktree else ('ACTIVE',)
        if record.get('profile') == ted_package.PROFILE and record.get('review') != deployment_digest(record):
            states += ('REVIEWED',)
        c.require(authority(actor, run) and record.get('state') in states, 'ted-review-protected')
        deployment = inspect_deployment(run, record) if worktree else deployment_digest(record)
        c.require(args.get('digest') == deployment and type(args.get('accept')) is bool, 'ted-review-stale')
        if args['accept']:
            if record.get('shared_batch'):
                c.require(not record.get('shared_rejected') and passed(run, deployment),
                          'ted-shared-review-unproven')
            inspect_deployment(run, record)
            require_current_web(record, deployment)
            if not live_contract(run):
                c.require(passed(run, deployment), 'ted-tests-unproven')
            require_live_proof(run, record)
            record = {**record, 'state': 'REVIEWED', 'review': deployment}
        elif record.get('shared_batch'):
            record = {**record, 'shared_rejected': True}
            record.pop('live_proof', None)
        elif worktree:
            record = {**record, 'state': 'ACTIVE', 'rejected_revision': deployment}
            record.pop('review', None)
            record.pop('reported_revision', None)
        else:
            record = restore(run, record)
            record.pop('live_proof', None)
            if live_contract(run):
                record['state'] = 'RESTORE_PENDING'
    elif action == 'restore':
        c.require(actor.pk == run.actor_id and record.get('state') == 'ACTIVE', 'ted-restore-protected')
        incomplete = False
        if 'stateful_baseline' in record:
            slot = web_slot(run, record)
            if slot.exists():
                ted_web.trusted(slot)
                journal = read_json(slot / 'intent.json', {})
                incomplete = journal.get('stateful_apply_issued') and (
                    record['web_active'] == journal.get('baseline') or journal.get('restore_requested')
                )
        c.require(incomplete or Operation.objects.filter(
            run=run, request__ted_environment=deployment_digest(record),
            state__in=('COMPLETED', 'FAILED_TO_START', 'TIMED_OUT'),
        ).exclude(receipt__exit_code=0).exists(), 'ted-restore-requires-failed-test')
        record = restore(run, record)
        record.pop('live_proof', None)
        if live_contract(run):
            record['state'] = 'RESTORE_PENDING'
    elif action == 'report':
        ted_concurrent.require_shared_target(run, record)
        c.require(actor.pk == run.actor_id and record.get('state') == 'REVIEWED', 'ted-report-protected')
        require_live_proof(run, record)
        if record.get('shared_batch'):
            ted_concurrent.shared_report_ready(run, record)
        if worktree:
            deployment = worktree_snapshot(run, record, verify_writes=True)
            c.require(record['review'] == deployment and passed(run, deployment), 'ted-report-unreviewed')
            record = {**record, 'state': 'REPORTED', 'reported_revision': deployment}
        else:
            require_uses(run, paths=[path for path, item in record['files'].items()
                                    if item['baseline'] != item['current']])
            record = report(run, record)
    else:
        raise c.Refused('ted-action-invalid', 400)
    if record.get('profile') == ted_web.PROFILE and record['state'] in {'REPORTED', 'RESTORED'}:
        controller = record['web_adapter'].get('stateful', {})
        if 'stateful_baseline' in record and controller.get('managed'):
            slot = web_slot(run, record)
            ted_web.trusted(slot)
            intent = read_json(slot / 'intent.json')
            result = ted_web.stateful_request(controller, 'complete', operation=intent['stateful_operation'])
            expected = 'APPLIED' if record['state'] == 'REPORTED' else 'RESTORED'
            c.require(result['state'] == expected
                      and ted_web.stateful_revision(result) == record['stateful_current'],
                      'ted-stateful-receipt-divergent')
    save(run, record)
    if action == 'report' and record.get('shared_batch'):
        members = ted_concurrent.shared_records(run, record)
        if all(candidate['state'] == 'REPORTED' for _, candidate in members):
            _, slot = ted_concurrent.shared_slot(run, record)
            root, revision = Path(record['root']), record['web_active']
            transaction.on_commit(lambda: prune_web_slot(root, slot, revision))
    elif record.get('profile') == ted_web.PROFILE and record['state'] in ('REPORTED', 'RESTORED'):
        root, slot, revision = Path(record['root']), web_slot(run, record), record['web_active']
        transaction.on_commit(lambda: prune_web_slot(root, slot, revision))
    details = {'state': record['state'], 'actor': actor.pk,
               'digest': c.digest(record), 'reason': record.get('reason')}
    if record.get('consumer'):
        details['test_target'] = 'candidate' if ted_concurrent.private(record) else 'active-host'
    c.event(run, 'ted-' + action, details)
    return view(record, run)


def prune_web_slot(root, slot, revision):
    try:
        ted_web.prune(root, slot, revision)
    except (OSError, ted_web.WebDeploymentError):
        log.warning('TED Web conserve le point de restauration', extra={'code': 'ted-web-prune-pending'})


def require_preflight(run):
    if selected(run):
        c.require(bool(state(run)) and state(run).get('state') != 'REFUSED',
                  'ted-preflight-required')


def require_report(run):
    from . import ted_concurrent, ted_recipe

    if ted_recipe.enabled(run):
        ted_recipe.verified_seal(run)
        return
    if selected(run):
        record = state(run)
        c.require(record.get('state') in ('FALLBACK', 'RESTORED', 'REPORTED'), 'ted-report-required')
        if record.get('shared_batch'):
            c.require(all(candidate.get('state') == 'REPORTED'
                          for _, candidate in ted_concurrent.shared_records(run, record)),
                      'ted-shared-report-pending')


GIT_MERGE_PROOF = 'ted-git-merge-qualified'


def git_merge_chain(receipts, base, historical, current, blob_digest):
    """Relie des octets Git par reçus successifs, jusqu'au blob reporté."""
    chain = []
    for event_id, receipt in receipts:
        if receipt['target'] != base or blob_digest(receipt['tree']) != current:
            break
        chain.append(event_id)
        previous = blob_digest(receipt['keep_oid'])
        if previous == historical:
            return chain
        if previous is None:
            break
        base, current = receipt['previous'], previous
    raise c.Refused('ted-git-merge-lineage-divergent')


def git_merge_proof(run, record, revision):
    """Relit seulement une preuve liée à la révision Git et au report demandés."""
    event = Event.objects.filter(
        run=run, kind=GIT_MERGE_PROOF, data__receipt__source_revision=revision,
        data__receipt__report_digest=c.digest(record),
    ).order_by('-pk').first()
    return {'event': event.pk, **event.data['receipt']} if event else None


def qualify_git_merge(run, record, args):
    from .core.run_evidence import qualified_operations, reported_ted_events, ted_report_rule
    from .core.run_lifecycle import guard
    from .git_commit_remove import OID, context
    from .git_workspaces import view as worktree_view
    from .preexisting_git import validate_paths
    from .publication_boundary import frozen
    from .publication_changelog import git_blob
    from .session_delivery import _git, git_only_scope

    c.require(set(args) == {'request_id', 'source_revision', 'paths', 'authorization'}
              and isinstance(args['authorization'], str)
              and 20 <= len(args['authorization'].strip()) <= 2000, 'ted-git-merge-fields-invalid', 400)
    key = c.identifier(args['request_id'])
    fingerprint = c.digest(args)
    prior = Event.objects.filter(run=run, kind=GIT_MERGE_PROOF, data__request_id=key).first()
    if prior:
        c.require(prior.data['fingerprint'] == fingerprint, 'ted-git-merge-request-conflict')
        return prior.data['receipt']

    c.working(run)
    guard(run, allow_measurement=True)
    stage = run.configuration.get('stage_protocol', {}).get('current', {})
    c.require(run.mode == 'direct' and git_only_scope(run) and not run.suspension and not run.review
              and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id')
              and stage.get('stage') == 10 and stage.get('validated') and not frozen(run)
              and record.get('profile') == ted_web.PROFILE and record.get('state') == 'REPORTED',
              'ted-git-merge-qualification-protected')
    paths = validate_paths(args['paths'])
    c.require(0 < len(paths) <= 32 and set(paths) <= set(record['files']) & set(run.mandate['paths']),
              'ted-git-merge-paths-outside-report', 403)
    revision = c.revision(run)
    c.require(revision == args['source_revision'], 'ted-git-merge-source-stale')
    plan = FinalizationPlan.objects.get(run=run)
    c.require(any(ted_report_rule(rule) for rule in plan.policy.get('requirements', ())),
              'ted-git-merge-contract-required')
    checks = qualified_operations(run, revision)
    c.require(checks and set(checks) == {rule['id'] for rule in plan.policy['checks']},
              'ted-git-merge-checks-required')
    operations = list(Operation.objects.filter(run=run, pk__in=checks.values(),
                                              source_revision=revision))
    c.require(len(operations) == len(set(checks.values())) and all(
        op.receipt.get('execution_environment') == 'sandbox' and not op.request.get('ted_environment')
        and op.receipt_digest == c.digest(op.receipt) for op in operations
    ), 'ted-git-merge-checks-not-source-only')

    witness = reported_ted_events(run, record)
    workspace = worktree_view(run)
    c.require(workspace['state'] == 'PREPARED', 'ted-git-merge-worktree-required')
    history = [(event.pk, event.data['receipt']) for event in Event.objects.filter(
        run=run, kind='git-worktree-open-index-reconciled', pk__gt=witness['report_event'],
        data__receipt__state='RECONCILED',
    ).order_by('-pk')[:128]]
    root = deployment_source_root(run)
    options, env = context(run.project)
    proofs = {}
    for name in paths:
        historical = record['files'][name]['current']
        current = file(run, root, name)['digest']
        c.require(historical and current and current != historical, 'ted-git-merge-path-not-divergent')

        def blob_digest(tree):
            c.require(OID.fullmatch(tree or ''), 'ted-git-merge-tree-invalid')
            blob = git_blob(_git, run.project, options, env, f'{tree}:{name}')
            return hashlib.sha256(blob).hexdigest() if blob is not None else None

        chain = git_merge_chain(history, workspace['base'], historical, current, blob_digest)
        proofs[name] = {'ted_sha256': historical, 'git_sha256': current, 'reconciliation_events': chain}
    c.require(c.revision(run) == revision, 'ted-git-merge-source-stale')
    receipt = {'request_id': key, 'source_revision': revision, 'paths': proofs,
               'report_digest': witness['report_digest'], 'report_event': witness['report_event'],
               'checks': checks, 'effects_issued': False}
    c.event(run, GIT_MERGE_PROOF, {'request_id': key, 'fingerprint': fingerprint,
                                 'authorization': args['authorization'], 'receipt': receipt})
    return receipt


def require_reported_sources(run, paths):
    record = state(run)
    if record.get('state') in ('FALLBACK', 'RESTORED'):
        return
    if record.get('profile') == PROJECT_WORKTREE:
        require_report(run)
        candidate = inspect_deployment(run, record)
        c.require(passed(run, candidate), 'ted-project-worktree-tests-stale')
        return
    relevant = set(paths) & record.get('files', {}).keys()
    if not relevant:
        return
    root = deployment_source_root(run)
    proof = None
    for source in relevant:
        require_report(run)
        current = file(run, root, source)['digest']
        historical = record['files'][source]['current']
        if current == historical:
            continue
        if proof is None:
            proof = git_merge_proof(run, record, c.revision(run)) or {}
        approved = proof.get('paths', {}).get(source, {})
        c.require(approved.get('ted_sha256') == historical and approved.get('git_sha256') == current,
                  'ted-source-drift:' + source)


def effective_host_version(run, record):
    if record.get('profile') == CATALOGUE:
        marker = Path(record['version_root']) / record['version_file']
        return catalogue_version(run, record['root'], marker)
    return version_marker(run, record['root'], record['version_file'])


def web_build_revision(record):
    source = record['files']
    if 'template_assets' in record:
        source = [source, record['template_assets']]
    if 'web_slot_epoch' in record:
        source = [source, record['web_slot_epoch']]
    return c.digest(source)


def template_asset_snapshot(run, record, paths):
    paths = ted_template_assets.asset_paths(sorted(paths) if isinstance(paths, dict) else paths)
    c.require(all(framed(run, path) for path in paths), 'ted-source-outside-framing', 403)
    return ted_template_assets.snapshot(
        run, deployment_source_root(run), paths, Path(record['web_source']).parent,
    )


def restored_web_preflight(run, record):
    """Rapproche un retour déjà attesté, sans demander un nouvel effet de restauration."""
    from .core.models import GitDelivery

    c.require(not GitDelivery.objects.filter(run=run).exists(), 'ted-rebase-protected')
    slot = web_slot(run, record)
    if record.get('state') == 'RESTORED':
        c.require(not os.path.lexists(slot) and record['web_active'] == record['web_baseline']
                  and record.get('stateful_current') == record.get('stateful_baseline')
                  and Event.objects.filter(run=run, kind='ted-confirm_live_restore',
                                           data__digest=c.digest(record)).exists(),
                  'ted-live-restore-unverified')
        return None

    controller = record['web_adapter'].get('stateful', {})
    c.require(record.get('state') == 'ACTIVE' and controller.get('managed') is True
              and 'stateful_baseline' in record and slot.is_dir(),
              'ted-live-restore-unverified')
    ted_web.trusted(slot)
    intent = read_json(slot / 'intent.json', {})
    c.require(intent.get('root') == record['root']
              and intent.get('source_revision') == web_build_revision(record)
              and intent.get('baseline') == record['web_baseline']
              and intent.get('candidate') == record['web_active']
              and intent.get('restore_requested') is True
              and intent.get('stateful_restore_issued') is True,
              'ted-live-restore-unverified')
    operation = stateful_operation_id(run, record, intent['source_revision'], intent['candidate'])
    c.require(intent.get('stateful_operation') == operation
              and ted_web.revision(slot / 'resources') == record['web_active'],
              'ted-live-restore-unverified')
    ledger = STATE / 'ted-stateful' / (controller['target'] + '.json')
    ted_web.trusted(ledger.parent)
    ted_web.trusted(ledger, directory=False)
    observed = read_json(ledger, {})
    receipt = observed.get('receipt', {})
    c.require(observed.get('operation') == operation and receipt.get('state') == 'RESTORED'
              and ted_web.stateful_revision(receipt) == record['stateful_baseline'],
              'ted-live-restore-unverified')
    return slot, controller, operation


def unissued_web_preparation(record, slot):
    c.require(record.get('web_adapter', {}).get('stateful', {}).get('managed') is True,
              'ted-rebase-protected')
    ted_web.trusted(slot)
    intent = read_json(slot / 'intent.json', {})
    c.require(intent.get('root') == record['root']
              and intent.get('baseline') == record['web_baseline']
              and intent.get('source_revision') == web_build_revision(record)
              and not any(intent.get(key) for key in ('stateful_candidate', 'stateful_apply_issued',
                                                     'stateful_restore_issued', 'restore_requested'))
              and ted_web.revision(slot / 'resources') == intent.get('candidate'),
              'ted-rebase-protected')
    return slot, c.digest(intent)


def renewed_web_candidate(run):
    from .workshops import workshop

    return workshop(run, testing=True) / (ted_package.CANDIDATE + '-refresh-' + uuid.uuid4().hex)


def amend_web_preflight(run, record, args):
    from .resource_reservations import resource_guard
    from .stage_reservations import deployment_keys, require_uses

    c.require(set(args) <= {'request_id', 'digest', 'files', 'stateful'}
              and {'request_id', 'digest', 'files'} <= set(args)
              and type(args.get('stateful', False)) is bool, 'ted-web-amend-invalid', 400)
    request_id = c.identifier(args['request_id'])
    intent = c.digest(args)
    receipt = Event.objects.filter(run=run, kind='ted-web-preflight-amended',
                                   data__request_id=request_id).first()
    if receipt is not None:
        c.require(receipt.data['intent'] == intent, 'ted-web-amend-request-conflict')
        return receipt.data['receipt']

    c.working(run)
    c.require(live_contract(run) and record.get('profile') == ted_web.PROFILE
              and record.get('state') == 'ACTIVE' and run.stage == 1
              and c.no_pending(run) and not work_started(run), 'ted-web-amend-protected')
    previous_digest = deployment_digest(record)
    c.require(args['digest'] == previous_digest, 'ted-web-amend-stale')
    files = args['files']
    c.require(isinstance(files, list) and len(files) <= 64
              and all(isinstance(item, str) and framed(run, item) for item in files)
              and len(files) == len(set(files)), 'ted-source-outside-framing', 403)
    had_controller = 'stateful_baseline' in record
    stateful = args.get('stateful', had_controller)
    c.require((not had_controller or stateful)
              and (set(files) - record['files'].keys() or stateful != had_controller),
              'ted-web-amend-no-extension', 400)

    resource_guard()
    require_uses(run, resources=deployment_keys(record))
    c.require(record['web_active'] == record['web_baseline']
              and record.get('stateful_current') == record.get('stateful_baseline')
              and not record.get('live_proof') and not record.get('template_assets')
              and all(item['current'] == item['baseline'] for item in record['files'].values())
              and not os.path.lexists(web_slot(run, record)), 'ted-web-amend-protected')

    inspect_deployment(run, record)
    deployment = {'profile': ted_web.PROFILE, 'files': sorted(set(record['files']) | set(files))}
    if stateful:
        deployment['stateful'] = True
    candidate = renewed_web_candidate(run)
    updated = qualify_web(run, deployment, candidate_path=candidate, previous_files=record['files'])
    c.require(all(updated[key] == record[key] for key in
                  ('root', 'version', 'marker_digest', 'web_baseline', 'web_baseline_checks'))
              and all(updated['consumer'][key] == record['consumer'][key] for key in ('name', 'origin'))
              and (not had_controller or updated['stateful_baseline'] == record['stateful_baseline']),
              'ted-web-amend-baseline-divergent')

    result = view(updated, run)
    save(run, updated)
    c.event(run, 'ted-web-preflight-amended', {
        'request_id': request_id, 'intent': intent, 'previous_digest': previous_digest,
        'previous': record, 'receipt': result,
    })
    return result


def refresh_web_preflight(run, record, args):
    from .session_delivery import delivery_version_order
    from .version_skill import publication_only

    c.require(live_contract(run) and publication_only(run), 'ted-rebase-protected')
    previous = deployment_digest(record)
    c.require(set(args) <= {'digest', 'files', 'after_restore'} and args.get('digest') == previous
              and type(args.get('after_restore', False)) is bool, 'ted-rebase-stale')
    after_restore = args.get('after_restore', False)
    restored = None
    unissued = None
    if after_restore:
        restored = restored_web_preflight(run, record)
    else:
        c.require(record.get('state') == 'ACTIVE' and not work_started(run)
                  and record.get('web_active') == record.get('web_baseline')
                  and record.get('stateful_baseline') == record.get('stateful_current'),
                  'ted-rebase-protected')
        slot = web_slot(run, record)
        if os.path.lexists(slot):
            unissued = unissued_web_preparation(record, slot)
    extra = args.get('files', [])
    c.require(isinstance(extra, list) and all(isinstance(item, str) for item in extra),
              'ted-web-preflight-invalid', 400)
    edited = {path: item for path, item in record['files'].items()
              if item['baseline'] != item['current']}
    c.require(not edited or 'files' in args, 'ted-rebase-protected')
    contents = {}
    for path, item in edited.items():
        current = deployment_file(run, record, item['deployed'])
        c.require(current['digest'] == item['current'], 'ted-deployment-drift:' + path)
        contents[path] = current['text']
    adapter = resolve_web_adapter(run, record)
    c.require(adapter == record['web_adapter'], 'ted-web-adapter-changed')
    version, marker = ted_web.version(adapter)
    same_marker = version == record['version'] and marker == record['marker_digest']
    same_restored_version = (after_restore and record['state'] == 'RESTORED'
                             and same_marker)
    same_version_generation = not after_restore and same_marker
    newer_version = (marker != record['marker_digest']
                     and delivery_version_order(version) > delivery_version_order(record['version']))
    c.require(version == source_version(run)
              and (same_restored_version or same_version_generation or newer_version),
              'ted-rebase-version-divergent')
    if same_version_generation:
        c.require(not edited and not extra and unissued is None and not record.get('live_proof')
                  and not record.get('template_assets'), 'ted-rebase-protected')

    if restored:
        _slot, controller, operation = restored
        receipt = ted_web.stateful_request(controller, 'complete', operation=operation)
        c.require(receipt.get('state') == 'RESTORED'
                  and ted_web.stateful_revision(receipt) == record['stateful_baseline'],
                  'ted-stateful-receipt-divergent')
    deployment = {'profile': ted_web.PROFILE, 'files': sorted(set(record['files']) | set(extra))}
    if 'stateful_baseline' in record:
        deployment['stateful'] = True
    candidate = renewed_web_candidate(run)
    try:
        updated = qualify_web(run, deployment, candidate_path=candidate,
                              previous_files=record['files'] if same_version_generation else None)
    except OSError as error:
        raise c.Refused('ted-restore-point-unavailable') from error
    c.require(updated['version'] == version and updated['marker_digest'] == marker
              and updated['web_adapter'] == adapter, 'ted-rebase-version-divergent')
    if same_restored_version:
        c.require(updated['web_baseline'] == record['web_baseline']
                  and updated.get('stateful_baseline') == record.get('stateful_baseline'),
                  'ted-rebase-restored-baseline-divergent')
    if same_version_generation:
        c.require(updated['web_baseline'] != record['web_baseline'],
                  'ted-rebase-web-generation-unchanged')
        c.require(updated.get('stateful_baseline') == record.get('stateful_baseline'),
                  'ted-rebase-stateful-baseline-divergent')
    if after_restore or same_version_generation:
        updated['web_slot_epoch'] = candidate.name
    for path, item in edited.items():
        target = updated['files'][path]
        c.require(target['baseline'] == item['baseline'], 'ted-source-drift:' + path)
        copied = deployment_file(run, updated, target['deployed'],
                                 expected=target['baseline'], content=contents[path])
        c.require(copied['digest'] == item['current'], 'ted-deployment-drift:' + path)
        target['current'] = copied['digest']
    if not after_restore and 'template_assets' in record:
        updated['template_assets'] = record['template_assets']
    if restored or unissued:
        old_slot = restored[0] if restored else unissued[0]
        root = Path(updated['root'])
        transaction.on_commit(lambda: prune_web_slot(root, old_slot, updated['web_baseline']))
    c.event(run, 'ted-web-preflight-superseded', {
        'previous': record, 'previous_digest': previous, 'version': version,
        'deployment_digest': deployment_digest(updated), 'after_restore': after_restore,
        **({'restored_operation': operation} if restored else {}),
        **({'unissued_intent_digest': unissued[1]} if unissued else {}),
    })
    return updated


def rebase_version(run, record, args):
    from .session_delivery import delivery_version_order
    from .version_skill import preserved_version, rule

    c.require(record.get('state') == 'ACTIVE' and record.get('effective_versioning')
              and record.get('profile') != ted_package.PROFILE
              and rule(run)['mode'] == 'preserve', 'ted-rebase-protected')
    previous_digest = inspect_deployment(run, record)
    c.require(set(args) == {'digest'} and args['digest'] == previous_digest,
              'ted-rebase-stale')
    target = preserved_version(run)
    host, marker = effective_host_version(run, record)
    c.require(target and target == host == source_version(run)
              and delivery_version_order(target) > delivery_version_order(record['version']),
              'ted-rebase-version-divergent')
    updated = {**record, 'version': target, 'marker_digest': marker}
    c.event(run, 'ted-version-rebased', {
        'previous_version': record['version'], 'version': target,
        'previous_digest': previous_digest, 'deployment_digest': deployment_digest(updated),
    })
    return updated


def align_version(run, record, target, *, allow_source_write):
    from .forge_settings import file_operation
    from .session_delivery import delivery_version_order, update_version, version_tuple

    version_tuple(target)
    initial = record['version']
    c.require(target == initial or delivery_version_order(target) > delivery_version_order(initial),
              'ted-version-target-invalid')
    source = source_version(run)
    host, host_digest = effective_host_version(run, record)
    c.require(host in (initial, target) and source in (initial, target),
              'ted-final-version-divergent')
    if source != target:
        c.require(allow_source_write, 'ted-final-source-version-not-ready')
        before = file_operation(run.project, {'op': 'env-read'})
        c.require(source_version(run) == initial, 'ted-final-version-divergent')
        update_version(run.project, target, before['digest'])
    if host != target:
        if record.get('profile') == CATALOGUE:
            atomic_json(catalogue_version_path(record['root']), {'artifact':host_digest, 'version':target})
        else:
            write(run, record['root'], record['version_file'], host_digest, target + '\n')
    host, _ = effective_host_version(run, record)
    source = source_version(run)
    c.require(host == source == target, 'ted-final-version-divergent')
    return {'initial':initial, 'target':target, 'host':host, 'source':source}


def close_version(run, *, delivered):
    from .version_skill import publication_only

    if publication_only(run) or not state(run).get('effective_versioning'):
        return
    from .preexisting_git import git_guard
    from .resource_reservations import resource_guard
    from .stage_reservations import deployment_key, require_uses
    from .version_skill import preserved_version, rule

    with git_guard(), transaction.atomic():
        run = Run.objects.select_for_update().get(pk=run.pk)
        resource_guard()
        record = state(run)
        require_report(run)
        if record['state'] != 'REPORTED':
            return
        package = record.get('profile') == ted_package.PROFILE
        if not package:
            require_uses(run, resources=[deployment_key(record)], allow_validated=True)
            inspect_deployment(run, record)
        require_reported_sources(run, record['files'])
        active = rule(run)
        if active['mode'] == 'preserve':
            target = preserved_version(run)
            c.require(package or target == record['version'], 'ted-final-version-divergent')
        else:
            kind = 'delivery-version-selected' if delivered else 'version-proposed'
            selection = Event.objects.filter(run=run, kind=kind).order_by('-pk').first()
            c.require(selection is not None, 'ted-final-version-selection-required')
            target = selection.data['version']
        if package:
            observed = package_worker(run, 'installed')
            same_base = observed['marker_digest'] == record['marker_digest']
            root = deployment_source_root(run)
            source = source_version(run, root)
            if not same_base:
                from .core.models import GitDelivery

                published_worktree = (root != run.project.root and active['mode'] == 'preserve'
                    and GitDelivery.objects.filter(run=run, state='COMPLETED', version=target,
                                                   plan__git_only=True, plan__preserve_version=True).exists())
                c.require(observed['version'] == target and record.get('review')
                          and passed(run, record['review'])
                          and (published_worktree or record['review'] == deployment_digest(record)),
                          'ted-package-base-changed')
                if published_worktree:
                    source = source_version(run)
            c.require(source == target and (delivered or not same_base or target == record['version']),
                      'ted-final-source-version-not-ready')
            receipt = {'initial':record['version'], 'target':target, 'host':observed['version'],
                       'source':source, 'activation_required':observed['version'] != target}
        else:
            receipt = align_version(run, record, target, allow_source_write=not delivered)
        if record.get('version_alignment') != receipt:
            save(run, {**record, 'version_alignment':receipt})
            c.event(run, 'ted-version-aligned', receipt)
