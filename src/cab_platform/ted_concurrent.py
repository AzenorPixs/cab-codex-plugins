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
from .core.models import Event
from .paths import atomic_json, read_json


QUEUED = 'ted-candidate-queued'


def private(record):
    return record.get('concurrent') is True and record.get('candidate_only') is True


def request(record):
    return {'profile': host.ted_web.PROFILE, 'files': sorted(record['files']),
            'stateful': record['concurrent_stateful'], 'concurrent': True}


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
