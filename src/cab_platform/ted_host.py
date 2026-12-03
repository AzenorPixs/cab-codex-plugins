"""Qualification et report d'un changement sur un déploiement local."""
import hashlib
import re
import subprocess
import time
from pathlib import Path

from django.db import transaction

from .core import commands as c
from .core.models import FinalizationPlan, Operation, Run
from .paths import STATE, atomic_json, read_json


OPEN = ('ACTIVE', 'REVIEWED')


def selected(run):
    from .stage_actions import mandates_for
    return 'TED' in mandates_for(run)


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


def view(record):
    return {**record, 'deployment_digest': deployment_digest(record)
            if record.get('files') else None}


def file(run, root, name, **update):
    from .execution import BeforeEffect, child
    c.safe_path(Path(root), name)
    try:
        return child({'action': 'reservation-file', 'directory': root, 'path': name,
                      **update}, run.actor.uid, timeout=5)
    except (BeforeEffect, subprocess.TimeoutExpired) as error:
        raise c.Refused('ted-file-unavailable', 409) from error


def deployment_version(run, root, marker):
    value = file(run, root, marker)['text'].strip()
    c.require(bool(re.fullmatch(r'[0-9]+(?:\.[0-9]+){0,6}', value)), 'ted-version-invalid')
    return value


def version(run, root, marker):
    from .project_metadata import read_metadata
    source = read_metadata(run.project.root, keys=('PROJECT_VERSION',)).get('values', {}).get('PROJECT_VERSION')
    deployed = deployment_version(run, root, marker)
    c.require(source == deployed, 'ted-version-mismatch')
    return deployed


def backup_path(run, source):
    return STATE / 'ted' / str(run.pk) / (hashlib.sha256(source.encode()).hexdigest() + '.json')


def framed(run, source):
    return any(source == scope or source.startswith(scope + '/') for scope in run.mandate['paths'])


def qualify(run, deployment):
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
    for other in Run.objects.filter(configuration__ted__state__in=OPEN).exclude(pk=run.pk):
        occupied = Path(state(other)['root'])
        c.require(not target.is_relative_to(occupied) and not occupied.is_relative_to(target),
                  'ted-deployment-reserved')

    files, backups = {}, {}
    for item, name in sorted(mappings.items()):
        c.require(framed(run, item), 'ted-source-outside-framing', 403)
        original = file(run, run.project.root, item)
        installed = file(run, root, name)
        c.require(original['editable'] and installed['editable'], 'ted-rights-unavailable', 403)
        c.require(original['digest'] == installed['digest'], 'ted-baseline-divergent')
        files[item] = {'deployed': name, 'baseline': installed['digest'], 'current': installed['digest']}
        backups[item] = installed['text']
    for item, text in backups.items():
        path = backup_path(run, item)
        atomic_json(path, {'text': text})
        c.require(read_json(path) == {'text': text}, 'ted-restore-point-unavailable')
    return {'state': 'ACTIVE', 'root': root, 'version_file': marker,
            'version': current_version, 'files': files}


def inspect_deployment(run, record):
    c.require(deployment_version(run, record['root'], record['version_file']) == record['version'],
              'ted-version-mismatch')
    for source, item in record['files'].items():
        present = file(run, record['root'], item['deployed'])
        c.require(present['digest'] == item['current'], 'ted-deployment-drift:' + source)
    return deployment_digest(record)


def deployment_digest(record):
    return c.digest({key: record[key] for key in ('root', 'version', 'files')})


def route_operation(run, data):
    c.require('ted_environment' not in data, 'ted-environment-server-only', 403)
    if not selected(run) or data['kind'] == 'native':
        return data
    record = state(run)
    if record.get('state') in ('FALLBACK', 'RESTORED'):
        return data
    c.require(record.get('state') in ('ACTIVE', 'REVIEWED', 'REPORTED'), 'ted-preflight-required')
    c.require(data['kind'] == 'local' and data.get('phase') in ('test', 'verification')
              and not data.get('write_paths') and not data.get('host_authorization'),
              'ted-host-test-required')
    return {**data, 'ted_environment': inspect_deployment(run, record)}


def execution_target(run, expected):
    record = state(run)
    c.require(record.get('state') in ('ACTIVE', 'REVIEWED', 'REPORTED')
              and inspect_deployment(run, record) == expected, 'ted-test-deployment-changed')
    return record['root']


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
    c.require(deployment_version(run, record['root'], record['version_file']) == record['version'],
              'ted-version-mismatch')
    writes = {}
    for source, item in record['files'].items():
        present = file(run, record['root'], item['deployed'])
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
        write(run, record['root'], item['deployed'], item['current'], text)
    for item in record['files'].values():
        item['current'] = item['baseline']
    inspect_deployment(run, record)
    return {**record, 'state': 'RESTORED'}


def write(run, root, name, before, content, *, deadline=None):
    c.require(isinstance(content, str), 'ted-content-invalid', 400)
    return file(run, root, name, digest=before, content=content, deadline=min(
        deadline if deadline is not None else float('inf'), time.time() + 5))


def report(run, record):
    deployment = inspect_deployment(run, record)
    c.require(record['review'] == deployment and passed(run, deployment), 'ted-report-unreviewed')
    from .core.models import GitFileReservation
    from .resource_reservations import live
    changed = {source: item for source, item in record['files'].items() if item['baseline'] != item['current']}
    targets = {}
    for source, item in changed.items():
        reservation = GitFileReservation.objects.filter(git_index__session=run.coding_session,
                                                        project=run.project, path=source, active=True).first()
        lease = live('git', reservation.pk).filter(run=run).first() if reservation else None
        c.require(lease is not None, 'ted-source-reservation-required:' + source, 409)
        original = file(run, run.project.root, source)
        c.require(original['digest'] in (item['baseline'], item['current']) and original['editable'],
                  'ted-source-drift:' + source)
        targets[source] = (original['digest'], lease.expires.timestamp())
    for source, (old, deadline) in targets.items():
        item = changed[source]
        installed = file(run, record['root'], item['deployed'])
        c.require(installed['digest'] == item['current'], 'ted-deployment-drift:' + source)
        if old != item['current']:
            write(run, run.project.root, source, old, installed['text'], deadline=deadline)
    c.require(all(file(run, run.project.root, source)['digest'] == item['current']
                  for source, item in changed.items()), 'ted-report-unverified')
    return {**record, 'state': 'REPORTED'}


@transaction.atomic
def command(actor, run, action, args):
    from .resource_reservations import git_guard, resource_guard
    from .stage_protocol import authority
    if action == 'report':
        git_guard()
    run = c.run_scope(actor, run.run_id, run.project_id, lock=True, owner=False)
    c.require(selected(run) and actor.pk in (run.actor_id, run.mandate.get('orchestrator_id')),
              'ted-mandate-required', 403)
    record = state(run)
    if action == 'status':
        return view(record)
    c.working(run)
    c.require(c.no_pending(run), 'ted-effects-protected')
    resource_guard()
    if action == 'preflight':
        c.require(authority(actor, run) and not record and run.stage == 1
                  and not work_started(run), 'ted-preflight-protected')
        try:
            record = qualify(run, args.get('deployment'))
        except (c.Refused, OSError, RuntimeError) as error:
            record = {'state': 'FALLBACK', 'reason': getattr(error, 'code', 'ted-restore-point-unavailable')}
    elif action == 'edit':
        c.require(actor.pk == run.actor_id and record.get('state') == 'ACTIVE', 'ted-write-protected')
        inspect_deployment(run, record)
        source = args.get('source')
        c.require(isinstance(source, str) and source in record['files'], 'ted-source-outside-framing', 403)
        item = record['files'][source]
        c.require(args.get('expected_digest') == item['current'], 'ted-base-changed')
        result = write(run, record['root'], item['deployed'], item['current'], args.get('content'))
        item['current'] = result['digest']
    elif action == 'review':
        c.require(authority(actor, run) and record.get('state') == 'ACTIVE', 'ted-review-protected')
        deployment = deployment_digest(record)
        c.require(args.get('digest') == deployment and type(args.get('accept')) is bool, 'ted-review-stale')
        if args['accept']:
            inspect_deployment(run, record)
            c.require(passed(run, deployment), 'ted-tests-unproven')
            record = {**record, 'state': 'REVIEWED', 'review': deployment}
        else:
            record = restore(run, record)
    elif action == 'restore':
        c.require(actor.pk == run.actor_id and record.get('state') == 'ACTIVE', 'ted-restore-protected')
        c.require(Operation.objects.filter(run=run, request__ted_environment=deployment_digest(record),
                                          state__in=('COMPLETED', 'FAILED_TO_START', 'TIMED_OUT'))
                  .exclude(receipt__exit_code=0).exists(),
                  'ted-restore-requires-failed-test')
        record = restore(run, record)
    elif action == 'report':
        c.require(actor.pk == run.actor_id and record.get('state') == 'REVIEWED', 'ted-report-protected')
        record = report(run, record)
    else:
        raise c.Refused('ted-action-invalid', 400)
    save(run, record)
    c.event(run, 'ted-' + action, {'state': record['state'], 'actor': actor.pk,
                                 'digest': c.digest(record), 'reason': record.get('reason')})
    return view(record)


def require_preflight(run):
    if selected(run):
        c.require(bool(state(run)), 'ted-preflight-required')


def require_report(run):
    if selected(run):
        c.require(state(run).get('state') in ('FALLBACK', 'RESTORED', 'REPORTED'), 'ted-report-required')


def require_reported_sources(run, paths):
    record = state(run)
    if record.get('state') in ('FALLBACK', 'RESTORED'):
        return
    for source in set(paths) & record.get('files', {}).keys():
        require_report(run)
        c.require(file(run, run.project.root, source)['digest'] == record['files'][source]['current'],
                  'ted-source-drift:' + source)
