"""Reprise d’un RUN au point d’arrêt avec réutilisation d’une livraison attestée."""
import re
from pathlib import Path

from django.db import transaction

from . import commands as c
from .models import (
    Event, FinalizationPlan, GitDelivery, GitFileReservation, Lease, Run, SessionArchive, SystemUpdate,
)


KEY = 'recovery_replay'
SOURCE = 'cab-recovery-delivery'
BLOCKED = 'BLOQUÉ'


def _qualified_tree_revision(run, commit):
    """Empreinte du périmètre qualifié, recalculée sur les objets Git immuables."""
    from hashlib import sha256
    from cab_platform.git_commit_remove import context
    from cab_platform.publication_changelog import PATH, enabled
    from cab_platform.session_delivery import _git

    options, env = context(run.project)
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    paths = sorted(run.mandate.get('paths', []))
    c.require(paths and len(paths) <= 128, 'recovery-replay-source-unproven')
    result = _git(run.project, options, env, 'ls-tree', '-r', '-t', '-z', commit, '--', *paths)
    c.require(result.returncode == 0 and len(result.stdout) <= 16 * 1024 * 1024,
              'recovery-replay-source-unproven')
    tree = {}
    for entry in result.stdout.split(b'\0'):
        if not entry:
            continue
        row, separator, raw_path = entry.partition(b'\t')
        fields = row.decode('ascii').split()
        c.require(separator and len(fields) == 3, 'recovery-replay-source-unproven')
        tree[raw_path.decode('utf-8', 'strict')] = fields
    entries, blobs, total = [], {}, 0
    for name in paths:
        c.safe_path(Path(run.project.root), name, exists=False)
        if enabled(run) and name == PATH:
            continue
        if name not in tree:
            entries.append([name, 'missing'])
            continue
        descendants = sorted((path for path in tree if path == name or path.startswith(name + '/')), key=Path)
        for path in descendants:
            bits = Path(path).parts
            mode, kind, oid = tree[path]
            if kind == 'tree' or enabled(run) and path == PATH:
                continue
            if bits[-1] in ('STATISTICS.md', 'BLOCKERS.md') and (path == 'STATISTICS.md' or path.startswith('openspec/changes/')):
                continue
            if any(part in c.PROTECTED or part == '.cab-tests' for part in bits):
                continue
            c.safe_path(Path(run.project.root), path, exists=False)
            c.require(kind == 'blob' and mode in ('100644', '100755'),
                      'recovery-replay-source-unproven')
            if oid not in blobs:
                size = _git(run.project, options, env, 'cat-file', '-s', oid)
                c.require(size.returncode == 0 and size.stdout.strip().isdigit(),
                          'recovery-replay-source-unproven')
                total += int(size.stdout)
                c.require(total <= 512 * 1024 * 1024, 'source-limit', 400)
                blob = _git(run.project, options, env, 'cat-file', 'blob', oid)
                c.require(blob.returncode == 0 and len(blob.stdout) == int(size.stdout),
                          'recovery-replay-source-unproven')
                blobs[oid] = sha256(blob.stdout).hexdigest()
            c.require(len(entries) < 100000, 'source-limit', 400)
            entries.append([path, blobs[oid]])
    return c.digest(entries)


def _qualifications(run, revision, plan):
    from .models import Operation

    results = []
    for check in plan.policy['checks']:
        operations = Operation.objects.filter(run=run, state='COMPLETED', source_revision=revision,
            request__argv=check['argv'], request__phase='verification', receipt__exit_code=0).order_by('-pk')
        operation = next((op for op in operations if op.receipt_digest == c.digest(op.receipt)), None)
        c.require(operation is not None, 'recovery-replay-qualification-unproven')
        results.append({'id': operation.pk, 'receipt_digest': operation.receipt_digest})
    c.require(results, 'recovery-replay-qualification-unproven')
    return results


def _project_coverage(run, stop, delivery, archive, plan):
    from .run_lifecycle import archive_state

    record = run.configuration.get(KEY, {})
    step = (record.get('blocked_step') or run.configuration.get('stage_protocol', {}).get('current') or {})
    planned = step.get('cab', {})
    c.require(step.get('stage') == 11 and not step.get('validated')
              and planned.get('scope') == delivery.plan.get('scope') == 'project'
              and planned.get('version') == delivery.version
              and stop.get('delivery_id') == delivery.pk
              and stop.get('commit') == delivery.commit_oid,
              'recovery-replay-coverage-unproven')
    origin_archive, _ = archive_state(run)
    c.require(stop.get('archive') == origin_archive and archive != origin_archive,
              'recovery-replay-archive-divergent', 409)
    revision = _qualified_tree_revision(run, delivery.commit_oid)
    return {'qualification_revision': revision,
            'qualifications': _qualifications(run, revision, plan), 'archive_path': origin_archive}


def delivery_proof(run, successor, *, development=False):
    from .run_lifecycle import archive_state, terminal_proof

    stop = run.configuration.get(KEY, {}).get('blocked_receipt') or run.review.get('closure', {})
    same_change = (run.change_record_id is not None and run.change_record_id == successor.change_record_id
                   and run.change == successor.change)
    project_coverage = (not same_change and stop.get('kind') == 'superseded-publication'
                        and stop.get('stage') == 11 and stop.get('delivered') is False
                        and isinstance(stop.get('delivery_id'), int)
                        and stop.get('delivery_run') == successor.run_id
                        and Event.objects.filter(run=run, kind='run-closed', data=stop).exists())
    c.require(run.pk != successor.pk and run.mode == successor.mode == 'direct'
              and run.project_id == successor.project_id and run.actor_id == successor.actor_id
              and run.session_id == successor.session_id and (same_change or project_coverage)
              and run.created < successor.created, 'recovery-replay-identity-divergent', 409)
    link = ({'run_id': stop['delivery_run'], 'closure_receipt': stop['closure_receipt']}
            if project_coverage else run.configuration.get('closed_recovery') or {})
    c.require(successor.state == 'CLOSED' and link.get('run_id') == successor.run_id,
              'recovery-replay-successor-not-closed', 409)
    closure = terminal_proof(successor)['receipt']
    c.require(closure.get('receipt_id') == link.get('closure_receipt')
              and closure.get('branch') == 'TERMINÉ' and closure.get('delivered') is True,
              'recovery-replay-closure-divergent', 409)
    source_plan = FinalizationPlan.objects.filter(run=successor, phase='CLOSED').first()
    c.require(source_plan is not None and source_plan.receipt == closure
              and source_plan.digest == c.digest(source_plan.policy) == closure.get('policy_digest'),
              'recovery-replay-closure-divergent', 409)
    deliveries = list(GitDelivery.objects.filter(
        run=successor, state='COMPLETED', plan__source_revision=closure.get('source_revision'),
    ).exclude(commit_oid='').order_by('pk')[:2])
    c.require(len(deliveries) == 1, 'recovery-replay-delivery-ambiguous', 409)
    delivery = deliveries[0]
    archive, _ = archive_state(successor)
    if not project_coverage:
        c.require(link.get('archive_path') == archive, 'recovery-replay-archive-divergent', 409)

    plan = FinalizationPlan.objects.get(run=run)
    if development:
        c.require(same_change and plan.policy['nature'] == 'development' and not plan.policy['requirements'],
                  'recovered-development-policy-required')
    coverage = _project_coverage(run, stop, delivery, archive, plan) if project_coverage else {}
    source_groups = {(rule['producer'], rule.get('artifact_group', 'release'))
                     for rule in source_plan.policy['requirements'] if rule['kind'] == 'publication'}
    artifacts = {}
    for rule in plan.policy['requirements']:
        if rule['kind'] != 'publication':
            continue
        group = rule.get('artifact_group', 'release')
        digest = closure.get('artifact_groups', {}).get(group)
        c.require((rule['producer'], group) in source_groups and isinstance(digest, str)
                  and re.fullmatch(r'[0-9a-f]{64}', digest), 'recovery-replay-artifact-unproven', 409)
        artifacts[rule['id']] = digest
    c.require(artifacts or development, 'recovery-replay-delivery-required', 409)

    update_id = None
    if plan.policy.get('post_close_cabu'):
        update_id = successor.configuration.get('post_close_update', {}).get('request_id')
        update = SystemUpdate.objects.filter(pk=update_id, state='OK', target_version=delivery.version).first()
        c.require(update is not None and update.result.get('verified') is True
                  and update.result.get('delivery_proof', {}).get('delivery_id') == delivery.pk
                  and update.result['delivery_proof'].get('package_sha256') == closure['artifact_groups'].get('package'),
                  'recovery-replay-installation-unproven', 409)
    if development:
        coverage = development_coverage(run, successor, source_plan, closure, archive)
    return {'recovery_run':successor.run_id,'closure_receipt':closure['receipt_id'],
            'closure_digest':c.digest(closure),'delivery_id':delivery.pk,
            'commit':delivery.commit_oid,'version':delivery.version,
            'artifact_source_revision':closure['source_revision'],'archive_path':archive,
            'artifacts':artifacts,'update_request_id':update_id,**coverage}


def development_coverage(run, successor, source_plan, closure, archive):
    """Relie chaque critère initial à un contrôle présent dans le sceau de reprise."""
    from .run_evidence import identity

    requirements = run.mandate['criteria']
    scopes = successor.mandate['paths']
    prefix = 'openspec/changes/' + run.change + '/'
    paths = [archive + '/' + path.removeprefix(prefix) if path.startswith(prefix) else path
             for path in run.mandate['paths']]
    c.require(all(any(path == scope or path.startswith(scope + '/') for scope in scopes)
                  for path in paths), 'recovered-development-coverage-unproven')

    checks = {rule['id']: rule for rule in source_plan.policy['checks']}
    selected = {proof['id']: proof for proof in closure['proofs'] if proof['rule_id'] in checks}
    covered = set()
    qualifications = []
    for row in successor.finalization_evidence.filter(pk__in=selected, source='cab-operation').order_by('pk'):
        proof = selected[row.pk]
        payload = row.payload
        rule = proof['rule_id']
        c.require(row.digest == proof['digest'] == c.digest(payload)
                  and payload.get('rule_id') == rule and payload.get('result') == 'passed'
                  and payload.get('scope') == identity(successor),
                  'recovered-development-qualification-divergent')
        covered.update(checks[rule]['criteria'])
        qualifications.append(proof)
    c.require(requirements and set(requirements) <= covered, 'recovered-development-coverage-unproven')
    return {'covered_paths': paths, 'qualifications': qualifications}


def development_closure_proof(run, successor, delivery_id):
    from .run_lifecycle import archive_state, guard
    from .run_replacement import TERMINAL

    closure = run.review.get('closure') or {}
    c.require(run.state == 'BLOCKED' and run.mode == 'direct' and run.actor.active
              and not run.suspension and not run.mandate.get('legacy_snapshot_id')
              and not run.mandate.get('native_frozen_at') and not run.configuration.get(KEY)
              and closure.get('branch') == BLOCKED
              and Event.objects.filter(run=run, kind='run-closed', data=closure).exists(),
              'recovered-development-original-protected')
    guard(run)
    c.require(not SessionArchive.objects.filter(run=run).exists()
              and not GitDelivery.objects.filter(run=run).exists()
              and not GitFileReservation.objects.filter(active=True, stage_run=run).exists()
              and not GitFileReservation.objects.filter(active=True, git_index__initial_run=run).exists()
              and not Run.objects.filter(project=run.project, change_record_id=run.change_record_id)
                      .exclude(pk=run.pk).exclude(state__in=TERMINAL).exists(),
              'recovered-development-effects-protected')
    plan = FinalizationPlan.objects.get(run=run)
    c.require(plan.digest == c.digest(plan.policy) and not plan.receipt,
              'recovered-development-original-protected')
    delivery = delivery_proof(run, successor, development=True)
    archive, _ = archive_state(run)
    c.require(delivery['delivery_id'] == delivery_id and delivery['archive_path'] == archive,
              'recovered-development-delivery-divergent')
    snapshots = verify_sources(run, delivery, run.mandate['paths'])
    proof = {'run_id': run.run_id, 'session_id': run.session_id, 'generation': run.generation,
             'project_id': run.project_id, 'framing_digest': run.mandate['framing_digest'],
             'policy_digest': plan.digest, 'blocked_receipt': closure['receipt_id'],
             'blocked_digest': c.digest(closure), 'delivery': delivery, 'sources': snapshots}
    return {**proof, 'evidence_digest': c.digest(proof)}


@transaction.atomic
def close_development(actor, data, *, apply=False):
    from cab_platform.resource_reservations import git_guard, resource_guard

    required = {'project_id', 'run_id', 'recovery_run_id', 'delivery_id'}
    if apply:
        required |= {'request_id', 'evidence_digest', 'authorization'}
    c.require(set(data) == required and type(data['delivery_id']) is int and data['delivery_id'] > 0,
              'recovered-development-fields-invalid', 400)
    c.require(actor.active and actor.role == 'admin' and actor.uid == 0,
              'recovery-replay-admin-required', 403)
    git_guard()
    resource_guard()
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    successor = c.run_scope(actor, data['recovery_run_id'], data['project_id'], lock=True, owner=False)
    kind = 'run-closed-from-delivered-development-recovery'
    if apply:
        key = c.identifier(data['request_id'])
        fingerprint = c.digest(data)
        previous = Event.objects.filter(run=run, kind=kind, data__request_id=key).first()
        if previous:
            c.require(previous.data['request_digest'] == fingerprint, 'recovered-development-request-conflict')
            return previous.data['receipt']
        c.require(isinstance(data['authorization'], str) and 20 <= len(data['authorization'].strip()) <= 2000,
                  'recovery-replay-authorization-required', 400)
    proof = development_closure_proof(run, successor, data['delivery_id'])
    if not apply:
        return {**proof, 'effects_issued': False}
    c.require(data['evidence_digest'] == proof['evidence_digest'], 'recovery-replay-evidence-stale')
    blocked = run.review['closure']
    plan = run.finalization_plan
    receipt = {'receipt_id': key, 'kind': 'recovered-development', 'branch': 'TERMINÉ',
               'policy_digest': plan.digest, 'nature': plan.policy['nature'], 'delivered': False,
               'archive_path': proof['delivery']['archive_path'], 'reused_delivery': proof['delivery'],
               'blocked_receipt': proof['blocked_receipt'], 'evidence_digest': proof['evidence_digest'],
               'authority': actor.pk, 'effects_replayed': False}
    run.review = {**run.review, 'closure': receipt}
    run.state, run.stage, run.phase = 'CLOSED', run.cycle_steps, 'CLOSED'
    run.save(update_fields=['review', 'state', 'stage', 'phase', 'updated'])
    plan.receipt, plan.phase, plan.missing = receipt, 'CLOSED', []
    plan.save(update_fields=['receipt', 'phase', 'missing', 'updated'])
    c.event(run, kind, {'request_id': key, 'request_digest': fingerprint, 'proof': proof,
                        'blocked_receipt': blocked, 'receipt': receipt, 'authorization': data['authorization']})
    c.event(run, 'run-closed', receipt)
    return receipt


def verify_sources(run, proof, paths):
    from cab_platform.git_commit_remove import context
    from cab_platform.session_delivery import _git, _head

    options, env = context(run.project)
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    _, head = _head(run.project, options, env)
    commit = proof['commit']
    ancestry = _git(run.project, options, env, 'merge-base', '--is-ancestor', commit, head)
    c.require(ancestry.returncode == 0, 'recovery-replay-head-divergent', 409)
    found = {}
    open_root = 'openspec/changes/' + run.change + '/'
    for path in paths:
        c.safe_path(Path(run.project.root), path, exists=False)
        delivered_path = (proof['archive_path'] + '/' + path.removeprefix(open_root)
                          if path.startswith(open_root) else path)
        result = _git(run.project, options, env, 'ls-tree', '-z', commit, '--', delivered_path)
        c.require(result.returncode == 0, 'recovery-replay-source-unproven', 409, details={'path':path})
        if result.stdout:
            row, separator, literal = result.stdout.rstrip(b'\0').partition(b'\t')
            fields = row.decode('ascii').split()
            c.require(separator and literal.decode('utf-8') == delivered_path and len(fields) == 3
                      and fields[1] == 'blob', 'recovery-replay-source-unproven', 409, details={'path':path})
            found[path] = fields[2]
        else:
            deleted = _git(run.project, options, env, 'diff-tree', '--no-commit-id', '-r',
                           '--diff-filter=D', '--name-only', '-z', commit, '--', delivered_path)
            c.require(deleted.returncode == 0 and deleted.stdout == delivered_path.encode() + b'\0',
                      'recovery-replay-source-unproven', 409, details={'path':path})
            found[path] = None
    return {'head':head,'recovered_paths':found,
            'qualification_revision':proof.get('qualification_revision') or c.revision(run)}


def admission(run, successor):
    from cab_platform.stage_protocol import KEY as STAGES, enabled
    from .run_lifecycle import guard

    closure = run.review.get('closure') or {}
    current = run.configuration.get(STAGES, {}).get('current') or {}
    c.require(run.state == 'BLOCKED' and run.actor.active and not run.suspension
              and not run.mandate.get('legacy_snapshot_id') and not run.mandate.get('native_frozen_at')
              and enabled(run) and run.cycle_steps == 12 and run.stage == current.get('stage')
              and isinstance(run.stage, int) and 1 <= run.stage <= 11
              and closure.get('branch') == BLOCKED and not run.configuration.get(KEY),
              'recovery-replay-original-protected', 409)
    guard(run)
    c.require(Event.objects.filter(run=run, kind='run-closed', data=closure).exists()
              and not SessionArchive.objects.filter(run=run).exists()
              and not GitDelivery.objects.filter(run=run).exists()
              and not GitFileReservation.objects.filter(stage_run=run, active=True).exists()
              and not Lease.objects.filter(run=run, state='HELD').exists(),
              'recovery-replay-effects-protected', 409)
    from .run_replacement import TERMINAL
    c.require(not Run.objects.filter(project=run.project,change_record_id=run.change_record_id)
              .exclude(pk=run.pk).exclude(state__in=TERMINAL).exists(),
              'recovery-replay-concurrent-run', 409)
    plan = FinalizationPlan.objects.get(run=run)
    c.require(plan.digest == c.digest(plan.policy) and not plan.receipt,
              'recovery-replay-original-protected', 409)
    delivered = delivery_proof(run, successor)
    sources = verify_sources(run, delivered, current.get('reservations', {}).get('write_paths', []))
    payload = {'project_id':run.project_id,'run_id':run.run_id,'session_id':run.session_id,
               'generation':run.generation,'stage':run.stage,'attempt':current['attempt'],
               'blocked_receipt':closure['receipt_id'],'blocked_digest':c.digest(closure),
               'framing_digest':run.mandate['framing_digest'],'policy_digest':plan.digest,
               'delivery':delivered,'sources':sources}
    return {**payload,'evidence_digest':c.digest(payload)}


@transaction.atomic
def command(actor, data, *, resume=False):
    from cab_platform.resource_reservations import git_guard, resource_guard
    from cab_platform.stage_protocol import KEY as STAGES
    from cab_platform.version_skill import preserve, rule

    fields = {'project_id','run_id','recovery_run_id'}
    if resume:
        fields |= {'request_id','evidence_digest','authorization'}
    c.require(set(data) == fields, 'recovery-replay-fields-invalid', 400)
    c.require(actor.active and actor.role == 'admin' and actor.uid == 0,
              'recovery-replay-admin-required', 403)
    git_guard()
    resource_guard()
    run = c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    successor = c.run_scope(actor,data['recovery_run_id'],data['project_id'],lock=True,owner=False)
    if not resume:
        return admission(run, successor)
    request = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    previous = Event.objects.filter(run=run,kind='run-reopened-after-delivery',data__request_id=request).first()
    if previous:
        c.require(previous.data['request_digest'] == fingerprint, 'recovery-replay-request-conflict')
        return previous.data['receipt']
    c.require(isinstance(data['authorization'], str) and 20 <= len(data['authorization'].strip()) <= 2000,
              'recovery-replay-authorization-required', 400)
    proof = admission(run, successor)
    c.require(proof['evidence_digest'] == data['evidence_digest'], 'recovery-replay-evidence-stale', 409)
    protocol = run.configuration[STAGES]
    old = protocol['current']
    original = run.review['closure']
    boundary = {**old, 'validated':False, 'reservations':{'write_paths':[],'resources':[],'initial':{}}}
    run.configuration = {**run.configuration,
        KEY:{'admission':proof, 'blocked_step':old, 'blocked_receipt':original},
        STAGES:{**protocol, 'current':boundary, 'active':{**protocol['active'],str(run.stage):boundary}}}
    run.configuration.pop('blocked_closure', None)
    run.review = {key:value for key,value in run.review.items() if key != 'closure'}
    run.state = 'WORKING'
    run.save(update_fields=['configuration','review','state','updated'])
    if rule(run)['mode'] == 'preserve':
        preserve(run)
    receipt = {'state':run.state,'run_id':run.run_id,'stage':run.stage,'attempt':old['attempt'],
               'restart':True,'blocked_receipt':original['receipt_id'],
               'recovery_run_id':successor.run_id,'delivery_id':proof['delivery']['delivery_id']}
    c.event(run,'run-reopened-after-delivery',{'request_id':request,'request_digest':fingerprint,
        'authority':actor.pk,'authorization':data['authorization'],'receipt':receipt,'evidence':proof})
    return receipt


def implementation(run):
    record = run.configuration[KEY]
    paths = record['blocked_step'].get('reservations', {}).get('write_paths', [])
    return verify_sources(run, record['admission']['delivery'], paths)


def attach_publication(run, attempt):
    from .run_evidence import identity, store

    record = run.configuration[KEY]
    expected = record['admission']['delivery']
    successor = Run.objects.get(project=run.project, run_id=expected['recovery_run'])
    current = delivery_proof(run, successor)
    c.require(expected == current, 'recovery-replay-delivery-divergent', 409)
    revision = current.get('qualification_revision') or c.revision(run)
    for rule_id, artifact in current['artifacts'].items():
        store(run,SOURCE,c.digest([attempt,rule_id,current['closure_digest'],revision]),
              {'rule_id':rule_id,'kind':'publication','result':'passed','scope':identity(run),
               'source_revision':revision,'artifact_sha256':artifact,
               'artifact_source_revision':current['artifact_source_revision'],
               'recovery_run':successor.run_id,'recovery_receipt':current['closure_receipt'],
               'delivery_id':current['delivery_id'],'reference':'cab-delivery-'+str(current['delivery_id'])})
    return {'state':'COMPLETED','delivery_id':current['delivery_id'],'version':current['version'],
            'reused_delivery':current,'source_revision':revision}
