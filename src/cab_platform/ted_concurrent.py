"""Préparation indépendante et admission d'une bascule TED sur une cible partagée."""

import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid

from . import ted_host as host
from .core import commands as c
from django.db import OperationalError

from .core.models import Event, Run
from .paths import atomic_json, read_json


QUEUED = 'ted-candidate-queued'


def private(record):
    return record.get('concurrent') is True and record.get('candidate_only') is True


def request(record):
    return {'profile': host.ted_web.PROFILE, 'files': sorted(record['files']),
            'stateful': record['concurrent_stateful'], 'concurrent': True,
            **({'shared': True} if record.get('shared') else {})}


def source_digest(record):
    source = Path(record['web_source'])
    try:
        with tempfile.TemporaryFile(dir=source.parent) as archive:
            host.ted_web.pack_inputs(source, record['web_adapter']['inputs'], archive)
            archive.seek(0)
            return hashlib.file_digest(archive, 'sha256').hexdigest()
    except (OSError, host.ted_web.WebDeploymentError) as error:
        raise c.Refused('ted-candidate-source-unverifiable') from error


def prepared_revision(run, record):
    prepared = record.get('candidate_build')
    c.require(prepared, 'ted-candidate-build-required')
    host.inspect_files(run, record)
    actual = host.ted_web.inventory(Path(prepared['root']), owner=run.actor.uid)
    c.require(source_digest(record) == prepared['source']
              and host.ted_package.payload_digest(actual) == prepared['web'], 'ted-candidate-build-stale')
    return c.digest(['ted-candidate', host.deployment_digest(record), prepared['source'], prepared['web']])


def prepare(run, record):
    from .execution import build_active_web

    source = Path(record['web_source'])
    output = source.parent / ('.ted-build-' + uuid.uuid4().hex)
    host.inspect_files(run, record)
    revision = source_digest(record)
    build_active_web(run, source.parent, source, output, record['web_adapter']['argv'])
    c.require(source_digest(record) == revision, 'ted-candidate-build-stale')
    files = host.ted_web.inventory(output, owner=run.actor.uid)
    updated = {**record, 'candidate_build': {
        'root': str(output), 'source': revision, 'web': host.ted_package.payload_digest(files),
    }}
    updated.pop('queue_revision', None)
    updated.pop('queue_ticket', None)
    updated.pop('candidate_requalification_required', None)
    updated.pop('shared_build', None)
    return updated


def enqueue(run, record):
    revision = prepared_revision(run, record)
    c.require(host.passed(run, revision), 'ted-candidate-tests-unproven')
    if record.get('queue_revision') == revision:
        return record
    ticket = uuid.uuid4().hex
    c.event(run, QUEUED, {'root': record['root'], 'ticket': ticket})
    return {**record, 'queue_revision': revision, 'queue_ticket': ticket}


def first_in_queue(run, record):
    c.require(record.get('queue_ticket'), 'ted-candidate-queue-required')
    events = Event.objects.filter(kind=QUEUED, data__root=record['root'],
                                  run__stage=6, run__suspension='',
                                  run__state__in=('WORKING', 'FINALIZATION_PENDING'),
                                  run__configuration__ted__candidate_only=True).select_related('run')
    for event in events.order_by('pk'):
        candidate = host.state(event.run)
        if candidate.get('queue_ticket') == event.data['ticket']:
            return event.run_id == run.pk
    return False


def edited_files(run, record):
    return {path: host.deployment_file(run, record, item['deployed'])
            for path, item in record['files'].items() if item['baseline'] != item['current']}


def require_stable_schema(paths):
    from .ted_stateful_plan import MIGRATION_PATH

    c.require(not any(path.startswith(MIGRATION_PATH) for path in paths),
              'ted-concurrent-migration-unsupported', 400)


def verify_runtime_base(record):
    from .ted_stateful_cab import CabAdapter

    if 'stateful_baseline' not in record:
        return
    candidate = Path(record['web_source']) / 'src'
    try:
        for path, expected in CabAdapter.runtime_files().items():
            relative = host.ted_web.public_input(path.removeprefix('python/'))
            if (re.fullmatch(r'cab_platform/core/tests_[a-z0-9_]+\.py', relative.as_posix())
                    and 'src/' + relative.as_posix() not in record['files']):
                continue
            source = candidate / relative
            c.require(source.is_file() and host.ted_package.digest(source, trusted=False) == expected,
                      'ted-concurrent-runtime-baseline-divergent')
    except (OSError, host.ted_package.FileRefused) as error:
        raise c.Refused('ted-concurrent-runtime-baseline-divergent') from error


def baseline_copy(run, path, digest):
    c.require(isinstance(digest, str) and re.fullmatch(r'[0-9a-f]{64}', digest),
              'ted-source-drift:' + path)
    original = host.backup_path(run, path)
    return original.with_name(original.stem + '-' + digest + original.suffix)


def merge_candidate_text(ours, base, current, directory, path):
    with tempfile.TemporaryDirectory(prefix='.ted-merge-', dir=directory) as scratch:
        inputs = [Path(scratch) / name for name in ('candidate', 'previous', 'current')]
        for file, content in zip(inputs, (ours, base, current), strict=True):
            file.write_text(content, encoding='utf-8')
        try:
            merged = subprocess.run(['/usr/bin/diff3', '-m', *inputs], capture_output=True,
                                    encoding='utf-8', timeout=15, check=False,
                                    env={'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})
        except (OSError, UnicodeError, subprocess.SubprocessError) as error:
            raise c.Refused('ted-source-drift:' + path) from error
        c.require(merged.returncode == 0, 'ted-source-drift:' + path)
        return merged.stdout


def merge_candidate_file(run, path, before, fresh, ours, directory):
    saved = baseline_copy(run, path, before)
    if not saved.exists():
        saved = host.backup_path(run, path)
    try:
        host.ted_web.trusted(saved, directory=False)
        original = read_json(saved).get('text')
    except (OSError, ValueError, AttributeError, host.ted_web.WebDeploymentError) as error:
        raise c.Refused('ted-source-drift:' + path) from error
    c.require(isinstance(original, str) and hashlib.sha256(original.encode()).hexdigest() == before,
              'ted-source-drift:' + path)
    merged = merge_candidate_text(ours, original, fresh['text'], directory, path)
    return merged


def admit(run, record):
    """Requalifie les éditions préservées ou fusionnées avec leurs nouvelles préimages."""
    from .stage_reservations import deployment_keys, require_uses

    require_uses(run, resources=deployment_keys(record))
    c.require(first_in_queue(run, record), 'stage-ted-activation-queued')
    c.require(prepared_revision(run, record) == record.get('queue_revision'), 'ted-candidate-build-stale')
    edits = edited_files(run, record)
    c.require(edits, 'ted-candidate-no-changes')
    require_stable_schema(edits)
    c.require(not os.path.lexists(host.web_slot(run, record)), 'ted-web-active-revision-protected')
    candidate = host.renewed_web_candidate(run)
    updated = host.qualify_web(run, request(record), candidate_path=candidate, activation=True)
    c.require(updated['web_adapter'] == record['web_adapter'], 'ted-web-adapter-changed')
    verify_runtime_base(updated)
    merged_bases = {}
    for path, edit in edits.items():
        item = updated['files'][path]
        previous = record['files'][path]
        content, expected = edit['text'], previous['current']
        if item['baseline'] != previous['baseline']:
            fresh = host.deployment_file(run, updated, item['deployed'])
            c.require(fresh['digest'] == item['baseline'], 'ted-source-drift:' + path)
            content = merge_candidate_file(run, path, previous['baseline'], fresh, content, candidate.parent)
            expected = hashlib.sha256(content.encode()).hexdigest()
            atomic_json(baseline_copy(run, path, item['baseline']), {'text': fresh['text']})
            merged_bases[path] = {'previous': previous['baseline'], 'baseline': item['baseline'],
                                  'candidate': previous['current'], 'merged': expected}
        copied = host.deployment_file(run, updated, item['deployed'], expected=item['baseline'], content=content)
        c.require(copied['digest'] == expected, 'ted-deployment-drift:' + path)
        item['current'] = copied['digest']

    same = (not merged_bases and source_digest(updated) == record['candidate_build']['source']
            and updated['version'] == record['version'] and updated['marker_digest'] == record['marker_digest']
            and updated['web_baseline'] == record['web_baseline'])
    if same:
        updated['candidate_build'] = record['candidate_build']
    else:
        updated['candidate_only'] = True
        updated.pop('stateful_baseline', None)
        updated.pop('stateful_current', None)
        updated['candidate_requalification_required'] = True
    c.event(run, 'ted-candidate-admission', {'previous': record['queue_revision'], 'requalify': not same,
                                            'baseline': updated['web_baseline'], 'merged_bases': merged_bases})
    return updated


def shared_web_paths(paths):
    c.require(all(Path(path).is_relative_to('frontend/src') for path in paths),
              'ted-shared-web-files-required', 400)


def shared_snapshot(run, record):
    c.require(record.get('shared') and private(record) and run.stage == 6 and not run.suspension
              and run.state in ('WORKING', 'FINALIZATION_PENDING') and host.selected(run),
              'ted-shared-candidate-unavailable')
    revision = prepared_revision(run, record)
    c.require(record.get('queue_ticket') and record.get('queue_revision') == revision
              and host.passed(run, revision), 'ted-shared-candidate-unqualified')
    return {'run': run.run_id, 'session': run.session_id, 'generation': run.generation,
            'revision': revision, 'ticket': record['queue_ticket']}


def shared_members(run, identifiers, *, lock=False):
    peers = Run.objects.filter(project_id=run.project_id, run_id__in=identifiers).exclude(pk=run.pk)
    if lock:
        peers = peers.select_for_update(nowait=True)
    try:
        by_id = {peer.run_id: peer for peer in peers.order_by('pk')}
    except OperationalError as error:
        if getattr(error.__cause__, 'sqlstate', None) != '55P03':
            raise
        raise c.Refused('ted-shared-members-busy') from error
    by_id[run.run_id] = run
    c.require(set(by_id) == set(identifiers), 'ted-shared-members-divergent')
    return [by_id[identifier] for identifier in identifiers]


def shared_files(record, candidates):
    edits = {}
    for peer, candidate in candidates:
        c.require(all(candidate.get(key) == record.get(key) for key in
                      ('root', 'version', 'marker_digest', 'web_baseline', 'web_adapter')),
                  'ted-shared-base-divergent')
        changed = edited_files(peer, candidate)
        c.require(changed, 'ted-candidate-no-changes')
        shared_web_paths(changed)
        for path, edit in changed.items():
            entry = candidate['files'][path]
            c.require(path not in edits, 'ted-shared-overlapping-path:' + path)
            c.require(edit['digest'] == entry['current'], 'ted-shared-candidate-divergent')
            edits[path] = (entry, edit['text'])
    deployed = [entry['deployed'] for entry, _ in edits.values()]
    c.require(len(set(deployed)) == len(deployed), 'ted-shared-overlapping-path')
    return edits


def runtime_and_schema(run):
    definition = host.ted_web.resolve_adapter(run.project_id, stateful=True)
    controller = definition.get('stateful', {})
    c.require(controller.get('adapter') == 'cab-postgresql', 'ted-shared-runtime-witness-required')
    return host.ted_web.stateful_revision(host.ted_web.stateful_request(controller, 'preflight'))


def prepare_shared(run, record, args):
    from .execution import build_active_web

    identifiers = args.get('runs')
    c.require(set(args) == {'runs'} and isinstance(identifiers, list)
              and 1 <= len(identifiers) <= 64
              and all(isinstance(item, str) and c.identifier(item) == item for item in identifiers)
              and len(set(identifiers)) == len(identifiers) and identifiers[0] == run.run_id,
              'ted-shared-members-invalid', 400)
    c.require(first_in_queue(run, record), 'stage-ted-activation-queued')
    members = [(peer, host.state(peer)) for peer in shared_members(run, identifiers)]
    snapshots = [shared_snapshot(peer, candidate) for peer, candidate in members]
    edits = shared_files(record, members)

    source = host.renewed_web_candidate(run)
    base = c.safe_path(Path(host.deployment_source_root(run)), record['web_adapter']['source_dir'])
    files = host.build_web_reference(run, record['web_adapter'], base, source)
    c.require(host.ted_package.payload_digest(files) == record['web_baseline'], 'ted-shared-base-divergent')
    composite = {'web_source': str(source), 'web_adapter': record['web_adapter']}
    for entry, content in edits.values():
        result = host.write(run, str(source), entry['deployed'], entry['baseline'], content)
        c.require(result['digest'] == entry['current'], 'ted-shared-candidate-divergent')
    inputs = source_digest(composite)
    output = source.parent / ('.ted-build-' + uuid.uuid4().hex)
    build_active_web(run, source.parent, source, output, record['web_adapter']['argv'])
    c.require(source_digest(composite) == inputs, 'ted-shared-build-stale')
    files = host.ted_web.inventory(output, owner=run.actor.uid)
    web = host.ted_package.payload_digest(files)
    host.ted_web.routes(record['web_adapter'], files)
    build = {'members': snapshots, 'base': record['web_baseline'], 'web': web, 'source': str(source),
             'inputs': inputs, 'output': str(output), 'components': runtime_and_schema(run)}
    build['id'] = c.digest({'leader': run.run_id, 'build': build})
    return {**record, 'shared_build': build}


def shared_slot(run, record):
    shared = record['shared_batch']
    leader = run if shared['leader'] == run.run_id else Run.objects.get(
        project_id=run.project_id, run_id=shared['leader'])
    leader_record = host.state(leader)
    c.require(leader_record.get('shared_batch') == shared and
              any(member['run'] == run.run_id and member['session'] == run.session_id
                  and member['generation'] == run.generation for member in shared['members']),
              'ted-shared-batch-divergent')
    return leader, host.web_slot(leader, leader_record)


def activate_shared(run, record, args):
    from .stage_reservations import deployment_keys, require_uses

    build = record.get('shared_build', {})
    c.require(set(args) == {'batch'} and build and args['batch'] == build['id'],
              'ted-shared-build-stale')
    if record.get('shared_batch'):
        c.require(record['shared_batch']['id'] == build['id']
                  and record['shared_batch']['leader'] == run.run_id, 'ted-shared-batch-divergent')
        return record
    require_uses(run, resources=deployment_keys(record))
    c.require(first_in_queue(run, record), 'stage-ted-activation-queued')
    members = [(peer, host.state(peer)) for peer in shared_members(
        run, [entry['run'] for entry in build['members']], lock=True)]
    c.require([shared_snapshot(peer, candidate) for peer, candidate in members] == build['members']
              and all(c.no_pending(peer) for peer, _ in members), 'ted-shared-build-stale')
    for peer, candidate in members:
        host.require_matching_versions(peer, candidate)
    files = host.ted_web.inventory(Path(build['output']), owner=run.actor.uid)
    c.require(host.ted_package.payload_digest(files) == build['web'] and
              source_digest({'web_source': build['source'], 'web_adapter': record['web_adapter']})
              == build['inputs'], 'ted-shared-build-stale')
    c.require(runtime_and_schema(run) == build['components'], 'ted-shared-runtime-divergent')

    root, slot = Path(record['root']), host.web_slot(run, record)
    if slot.exists():
        host.ted_web.trusted(slot)
        journal = read_json(slot / 'intent.json', {})
        c.require(journal.get('source_revision') == build['id'] and
                  journal.get('baseline') == build['base'] and journal.get('candidate') == build['web']
                  and not journal.get('restore_requested'), 'ted-web-switch-uncertain')
    else:
        journal = host.ted_web.prepare(root, Path(build['output']), slot, owner=run.actor.uid,
                                      expected=build['base'], definition=record['web_adapter'],
                                      source_revision=build['id'])
    if not journal.get('baseline_proof'):
        baseline = host.ted_web.inventory(root, owner=os.geteuid(), protected=True)
        checks = host.ted_web.routes(record['web_adapter'], baseline)
        journal['baseline_proof'] = verify_shared_web(record, journal['baseline'], checks)
        atomic_json(slot / 'intent.json', journal)
    host.ted_web.activate(root, slot, journal)
    shared = {'id': build['id'], 'leader': run.run_id, 'members': build['members'],
              'components': build['components']}
    for peer, candidate in members:
        current = {**candidate, 'candidate_only': False, 'shared_batch': shared,
                   'web_active': journal['candidate'], 'live_checks': journal['checks'],
                   'web_built': host.web_build_revision(candidate)}
        current.pop('live_proof', None)
        current.pop('shared_rejected', None)
        c.event(peer, 'ted-shared-generation-activated', {'batch': build['id'],
                'web': journal['candidate'], 'baseline': build['base'], 'members': build['members']})
        if peer.pk == run.pk:
            record = current
        else:
            host.save(peer, current)
    return record


def shared_records(run, record, *, lock=False):
    shared = record['shared_batch']
    members = shared_members(run, [entry['run'] for entry in shared['members']], lock=lock)
    records = [(peer, record if peer.pk == run.pk else host.state(peer)) for peer in members]
    c.require(all(candidate.get('shared_batch') == shared for _, candidate in records),
              'ted-shared-batch-divergent')
    return records



def verify_shared_web(record, revision, checks):
    try:
        return host.ted_live_evidence.verify(host.live_consumer(record), revision, checks)
    except host.ted_live_evidence.LiveEvidenceError as error:
        raise c.Refused(str(error)) from error


def require_shared_target(run, record):
    if not record.get('shared_batch') or record['state'] == 'REPORTED':
        return
    _, slot = shared_slot(run, record)
    host.ted_web.trusted(slot)
    journal = read_json(slot / 'intent.json', {})
    c.require(journal.get('source_revision') == record['shared_batch']['id']
              and journal.get('candidate') == record['web_active']
              and not journal.get('restore_requested'), 'ted-shared-effect-unconfirmed')


def shared_report_ready(run, record):
    members = shared_records(run, record)
    c.require(all(candidate.get('state') in ('REVIEWED', 'REPORTED')
                  and not candidate.get('shared_rejected') for _, candidate in members),
              'ted-shared-review-pending')
    c.require(runtime_and_schema(run) == record['shared_batch']['components'],
              'ted-shared-runtime-divergent')


def restore_shared(run, record, args):
    c.require(set(args) == {'batch'} and isinstance(args['batch'], str),
              'ted-shared-batch-invalid', 400)
    restored = Event.objects.filter(run=run, kind='ted-shared-generation-restored',
                                    data__batch=args['batch']).first()
    if restored is not None:
        return record
    shared = record.get('shared_batch', {})
    c.require(shared.get('leader') == run.run_id and shared.get('id') == args['batch'],
              'ted-shared-batch-divergent')
    members = shared_records(run, record, lock=True)
    c.require(any(candidate.get('shared_rejected') for _, candidate in members)
              and all(candidate['state'] in ('ACTIVE', 'REVIEWED') and c.no_pending(peer)
                      for peer, candidate in members), 'ted-shared-restore-protected')

    _, slot = shared_slot(run, record)
    host.ted_web.trusted(slot)
    journal = read_json(slot / 'intent.json', {})
    c.require(journal.get('source_revision') == shared['id']
              and journal.get('candidate') == record['web_active'], 'ted-web-switch-uncertain')
    journal['restore_requested'] = True
    atomic_json(slot / 'intent.json', journal)
    root = Path(record['root'])
    host.ted_web.restore(root, slot, journal)
    files = host.ted_web.inventory(root, owner=os.geteuid(), protected=True)
    verify_shared_web(record, journal['baseline'], host.ted_web.routes(record['web_adapter'], files))
    c.require(runtime_and_schema(run) == shared['components'], 'ted-shared-runtime-divergent')

    for peer, candidate in members:
        current = {**candidate, 'state': 'ACTIVE', 'candidate_only': True,
                   'web_active': journal['baseline']}
        for key in ('shared_batch', 'shared_build', 'live_checks', 'web_built', 'live_proof', 'review'):
            current.pop(key, None)
        if current.pop('shared_rejected', None):
            current.pop('queue_ticket', None)
            current.pop('queue_revision', None)
        c.event(peer, 'ted-shared-generation-restored', {'batch': shared['id'],
                'web': journal['baseline'], 'retained': 'queue_ticket' in current})
        if peer.pk == run.pk:
            record = current
        else:
            host.save(peer, current)
    host.transaction.on_commit(lambda: host.prune_web_slot(root, slot, journal['baseline']))
    return record
