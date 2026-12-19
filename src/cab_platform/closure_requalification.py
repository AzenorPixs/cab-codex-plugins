"""Contrôle local ciblé après livraison et avant scellement du RUN."""

from pathlib import Path

from .core import commands as c
from .core.models import Event, GitDelivery, GitFileReservation, Lease


def delivered_check_inputs(run, delivery, rules):
    from .git_commit_remove import context
    from .session_delivery import _git

    root = Path(run.project.root)
    options, env = context(run.project)
    env = {**env, 'GIT_LITERAL_PATHSPECS': '1'}
    paths = sorted({path for rule in rules for path in rule['inputs']})
    for name in paths:
        path = c.safe_path(root, name)
        c.require(path.is_file() and path.stat().st_size <= 64 * 1024 * 1024,
                  'closure-delivered-input-unavailable')
        tree = _git(run.project, options, env, 'ls-tree', '-z', delivery.commit_oid, '--', name)
        row, tab, target = tree.stdout.rstrip(b'\0').partition(b'\t')
        fields = row.split()
        c.require(tree.returncode == 0 and tab and target == name.encode()
                  and len(fields) == 3 and fields[1] == b'blob'
                  and fields[0] in (b'100644', b'100755'), 'closure-delivered-input-unavailable')
        blob = _git(run.project, options, env, 'cat-file', 'blob', fields[2].decode('ascii'))
        c.require(blob.returncode == 0 and blob.stdout == path.read_bytes()
                  and (fields[0] == b'100755') == bool(path.stat().st_mode & 0o111),
                  'closure-delivered-input-divergent', details={'path': name})


def qualification(run):
    from .core.run_finalization import dossier
    from .git_workspaces import source_projection_issue, source_root
    from .run_cleanup import cleanup_passage
    from .stage_protocol import KEY, _compatible_delivery

    c.working(run)
    protocol = run.configuration.get(KEY, {})
    current = protocol.get('current', {})
    publication = protocol.get('active', {}).get('11', {})
    cleanup = cleanup_passage(run)
    c.require(current.get('stage') == 12 and not current.get('validated')
              and publication.get('validated') and cleanup and cleanup.get('validated')
              and source_root(run) == Path(run.project.root)
              and source_projection_issue(run, closing=True) is None,
              'closure-requalification-not-admissible')
    c.require(c.no_pending(run) and not Lease.objects.filter(run=run, state='HELD').exists()
              and not GitFileReservation.objects.filter(stage_run=run, active=True).exists(),
              'closure-requalification-effects-protected')
    cab = publication['cab']
    delivery = GitDelivery.objects.filter(run=run, state='COMPLETED', version=cab['version']).first()
    c.require(delivery and delivery.commit_oid and _compatible_delivery(delivery, cab),
              'closure-requalification-delivery-unverified')
    checks = list(delivery.steps.filter(key__startswith='verify:'))
    c.require(checks and all(step.state == 'COMPLETED' and step.receipt.get('verified') is True for step in checks),
              'closure-requalification-delivery-unverified')
    plan = run.finalization_plan
    missing = dossier(run, plan)['missing']
    rules = [rule for rule in plan.policy['checks'] if rule.get('inputs') and rule['executor'] == 'local'
             and any(f'evidence:{rule["id"]}:{reason}' in missing for reason in
                     ('source-stale', 'check-revised', 'not-passed', 'receipt-stale'))]
    c.require(bool(rules), 'closure-requalification-check-ineligible')
    delivered_check_inputs(run, delivery, rules)
    revision = c.revision(run)
    snapshot = {'delivery_id': delivery.pk, 'commit': delivery.commit_oid,
                'source_revision': revision, 'rules': [rule['id'] for rule in rules]}
    return snapshot, rules


def prepare(run):
    from .workshops import workshop

    snapshot, _ = qualification(run)
    return {**snapshot, 'workshop': str(workshop(run, testing=True))}


def admit(run, attempt, request_id):
    from .stage_protocol import KEY, _save

    snapshot, rules = qualification(run)
    previous = Event.objects.filter(run=run, kind='stage-action-declared',
        data__result__attempt=attempt, data__result__action='preparer-cloture').order_by('-pk').first()
    c.require(previous and all(previous.data['result'].get(key) == value for key, value in snapshot.items()),
              'closure-requalification-preparation-stale')
    operations = []
    for rule in rules:
        data = {'project_id': run.project_id, 'run_id': run.run_id, 'session_id': run.session_id,
                'generation': run.generation, 'request_id': 'CLOSURE-' + c.digest([request_id, rule['id']]),
                'kind': 'local', 'phase': 'verification', 'argv': rule['argv']}
        operation, _ = c.start_operation(run.actor, data, closure_qualification=True)
        operations.append(operation.pk)
    protocol = run.configuration[KEY]
    current = {**protocol['current'], 'cab': {'state': 'ADMITTED', 'operations': operations}}
    _save(run, {**protocol, 'current': current, 'active': {**protocol['active'], '12': current}})
    return {**snapshot, 'operations': operations}


def clean(run, current):
    from .workshops import cleanup_workshop

    if not current['cab'].get('operations'):
        return
    c.require(c.no_pending(run), 'closure-requalification-effects-protected')
    status = cleanup_workshop(run)
    c.require(status in ('REMOVED', 'ABSENT'), 'closure-requalification-workshop-protected')
    if status == 'REMOVED':
        c.event(run, 'run-cleanup-workshop-removed',
                {'attempt': current['attempt'], 'phase': 'closure-requalification'})
