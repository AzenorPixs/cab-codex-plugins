"""Réconciliation auditée d’un verrou SGS après une livraison postérieure."""

from pathlib import Path
import re

from django.db import connection, transaction

from cab_platform.git_commit_remove import OID, context, run as git
from cab_platform.session_git import shared_entry_matches, shared_scope_digest

from . import commands as c
from .archive_retirement import project_lock_key
from .models import Event, GitDelivery, Project, RunEvidence, StatisticsLock
from .run_lifecycle import archive_state
from .statistics_service import PROJECT_DELETION_INTENT, alive, document_index_matches, file_hash


GLOBAL = 'STATISTICS.md'
BLOCKER = 'BLOCKERS.md'
RECOVERED = 'statistics-global-index-superseded'
SHA256 = re.compile(r'[0-9a-f]{64}')


def stopped_indexing(job, active_blocker):
    child = job.result.get('child', {})
    c.require(not alive(job.owner_pid, job.owner_start)
              and not alive(child.get('pid', 0), child.get('start', '')),
              'statistics-supersession-writer-active')
    documents = job.result.get('indexed_documents', {})
    global_index = job.result.get('global_index', {})
    path = GLOBAL if global_index.get('state') == 'RUNNING' else active_blocker
    indexed = documents.get(path, {})
    expected = indexed.get('sha256')
    c.require(job.state == 'UNKNOWN' and job.action == 'sync' and not job.expected
              and job.result.get('error') == 'statistics-global-index-divergent'
              and indexed.get('state') == 'RUNNING' and indexed.get('path') == path
              and (not global_index or global_index == documents.get(GLOBAL))
              and isinstance(expected, str) and SHA256.fullmatch(expected)
              and all(item.get('state') in ('COMPLETED', 'SKIPPED')
                      for name, item in documents.items() if name != path),
              'statistics-supersession-unknown-scope')
    return path, expected


def publication(target, delivery_id, job):
    row = GitDelivery.objects.filter(pk=delivery_id, run=target, project_id=target.project_id,
                                    state='COMPLETED').first()
    c.require(row is not None and row.plan.get('scope') == 'project'
              and OID.fullmatch(row.commit_oid) and OID.fullmatch(row.tag_oid)
              and isinstance(row.version, str) and re.fullmatch(r'[0-9]+(?:\.[0-9]+){0,6}', row.version),
              'statistics-supersession-delivery-unproven')
    producer = 'cab-delivery:' + target.project_id
    c.require(row.plan.get('evidence_producer') == producer, 'statistics-supersession-delivery-unproven')
    evidence = RunEvidence.objects.filter(
        run=target, source='producer:' + producer, created__gt=job.created,
        payload__kind='publication', payload__result='passed', payload__reference=f'cab-delivery-{row.pk}',
        payload__source_revision=row.plan.get('source_revision', ''),
    ).order_by('pk').first()
    c.require(evidence is not None and evidence.digest == c.digest(evidence.payload)
              and evidence.payload.get('scope', {}).get('project_id') == target.project_id
              and evidence.payload.get('scope', {}).get('run_id') == target.run_id,
              'statistics-supersession-delivery-unproven')
    return row, evidence


def git_value(project, options, env, *args):
    result = git(project, options, env, *args)
    c.require(result.returncode == 0, 'statistics-supersession-git-unavailable')
    return result.stdout.decode('utf-8').strip()


def require_retired_blocker(project, options, env, obsolete_path, head, commit):
    root = Path(project.root)
    directory = c.safe_path(root, obsolete_path, exists=False).parent
    literal = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    c.require(not (directory.exists() or directory.is_symlink())
              and not git_value(project, options, literal, 'ls-files', '--stage', '--', obsolete_path)
              and not git_value(project, options, literal, 'ls-tree', head, '--', obsolete_path)
              and not git_value(project, options, literal, 'ls-tree', commit, '--', obsolete_path),
              'statistics-supersession-active-report-present')


def report_proof(project, row, archive, obsolete_path, obsolete):
    root = Path(project.root)
    moved = obsolete_path != GLOBAL
    reports = (f'{archive}/{BLOCKER}',) if moved else (GLOBAL, f'{archive}/{GLOBAL}')
    paths = (obsolete_path, *reports) if moved else reports
    options, env = context(project)
    lock_path = Path(git_value(project, options, env, 'rev-parse', '--path-format=absolute',
                               '--git-path', 'index.lock'))
    c.require(lock_path.is_absolute() and not (lock_path.exists() or lock_path.is_symlink()),
              'statistics-supersession-index-busy')
    head = git_value(project, options, env, 'rev-parse', '--verify', 'HEAD^{commit}')
    tag_ref = 'refs/tags/' + row.version
    tag = git_value(project, options, env, 'rev-parse', '--verify', tag_ref)
    c.require(tag == row.tag_oid
              and git_value(project, options, env, 'rev-parse', '--verify', tag_ref + '^{commit}') == row.commit_oid
              and git(project, options, env, 'merge-base', '--is-ancestor', row.commit_oid, head).returncode == 0,
              'statistics-supersession-delivery-divergent')
    index = shared_scope_digest(project, options, env, paths)
    if moved:
        require_retired_blocker(project, options, env, obsolete_path, head, row.commit_oid)
    hashes = {}
    for path in reports:
        expected = file_hash(project, c.safe_path(root, path))
        c.require(expected and document_index_matches(project, path, expected)
                  and shared_entry_matches(project, options, env, path, commit=head)
                  and shared_entry_matches(project, options, env, path, commit=row.commit_oid),
                  'statistics-supersession-reports-divergent')
        hashes[path] = expected
    if moved:
        c.require(hashes[reports[0]] == obsolete, 'statistics-supersession-reports-divergent')
        require_retired_blocker(project, options, env, obsolete_path, head, row.commit_oid)
    else:
        c.require(hashes[GLOBAL] != obsolete, 'statistics-supersession-not-obsolete')
    c.require(not (lock_path.exists() or lock_path.is_symlink())
              and shared_scope_digest(project, options, env, paths) == index
              and git_value(project, options, env, 'rev-parse', '--verify', 'HEAD^{commit}') == head
              and git_value(project, options, env, 'rev-parse', '--verify', tag_ref) == tag
              and all(file_hash(project, root / name) == digest for name, digest in hashes.items()),
              'statistics-supersession-reports-divergent')
    return {'head': head, 'index_digest': index, 'reports': hashes}


def snapshot(target, lock, data):
    c.require(target.state == 'FINALIZING' and target.stage == 12 and not target.suspension
              and target.configuration.get('stage_protocol', {}).get('active', {}).get('12', {}).get('validated') is True
              and not target.configuration.get('legacy_snapshot_id')
              and PROJECT_DELETION_INTENT not in target.project.configuration and c.no_pending(target),
              'statistics-supersession-run-ineligible')
    job = lock.owner
    c.require(job is not None and job.project_id == target.project_id and job.pk == data['job_id'],
              'statistics-supersession-lock-divergent')
    obsolete_path, obsolete = stopped_indexing(job, f'openspec/changes/{target.change}/{BLOCKER}')
    original = {'state': job.state, 'expected': job.expected, 'result': job.result}
    row, evidence = publication(target, data['delivery_id'], job)
    archive, _ = archive_state(target)
    reports = report_proof(target.project, row, archive, obsolete_path, obsolete)
    proof = {
        'project_id': target.project_id, 'run_id': target.run_id, 'job_id': job.pk,
        'job_request_id': job.request_id, 'lock_fencing': lock.fencing,
        'original_receipt_digest': c.digest(original), 'obsolete_path': obsolete_path, 'obsolete_digest': obsolete,
        'delivery_id': row.pk, 'version': row.version, 'commit': row.commit_oid, 'tag_oid': row.tag_oid,
        'publication_evidence': evidence.pk, 'publication_digest': evidence.digest, **reports,
    }
    return proof, original


def dispatch(actor, name, data):
    c.require(actor.active and actor.pk == 'system-admin' and actor.uid == 0 and actor.role == 'admin',
              'statistics-supersession-local-admin-required', 403)
    inspect = name == 'inspect'
    base = {'project_id', 'run_id', 'job_id', 'delivery_id'}
    fields = base if inspect else base | {'request_id', 'expected_digest', 'authorization'}
    c.require(name in ('inspect', 'apply') and set(data) == fields
              and type(data['delivery_id']) is int and data['delivery_id'] > 0,
              'statistics-supersession-fields-invalid', 400)
    c.identifier(data['job_id'])
    target = c.run_scope(actor, data['run_id'], data['project_id'], owner=False)
    if inspect:
        lock = StatisticsLock.objects.select_related('owner').filter(project_id=target.project_id).first()
        c.require(lock is not None, 'statistics-supersession-lock-divergent')
        proof, _ = snapshot(target, lock, data)
        return {'proof': proof, 'expected_digest': c.digest(proof), 'effects_issued': False}

    key = c.identifier(data['request_id'])
    reason = data['authorization']
    c.require(isinstance(reason, str) and 20 <= len(reason.strip()) <= 2000,
              'statistics-supersession-authorization-required', 400)
    request_digest = c.digest(data)
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_try_advisory_xact_lock(%s)', [project_lock_key(target.project)])
            c.require(cursor.fetchone()[0], 'archive-retirement-busy')
        project = Project.objects.select_for_update().get(pk=target.project_id)
        prior = Event.objects.filter(project=project, kind=RECOVERED, data__request_id=key).first()
        if prior is not None:
            c.require(prior.data['request_digest'] == request_digest, 'statistics-supersession-request-conflict')
            return prior.data['receipt']
        target = c.run_scope(actor, target.run_id, project.pk, owner=False, lock=True)
        lock = StatisticsLock.objects.select_for_update(of=('self',)).select_related('owner').filter(project=project).first()
        c.require(lock is not None, 'statistics-supersession-lock-divergent')
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_try_advisory_xact_lock(%s,%s)', [7348501, 7348502])
            c.require(cursor.fetchone()[0], 'statistics-supersession-index-busy')
        proof, original = snapshot(target, lock, data)
        c.require(c.digest(proof) == data['expected_digest'], 'statistics-supersession-preview-stale')
        receipt = {**proof, 'request_id': key, 'classification': 'OBSOLETE_ON_VERIFIED_PUBLICATION',
                   'original_state': 'UNKNOWN', 'lock_released': True, 'effects_replayed': False}
        c.event(target, RECOVERED, {'request_id': key, 'request_digest': request_digest,
                                   'authority': actor.pk, 'authorization': reason,
                                   'original_receipt': original, 'receipt': receipt})
        lock.owner = None
        lock.save(update_fields=['owner'])
        return receipt
