"""Restitution sur preuve des navigateurs exécutés dans un atelier CAB."""

import os
from pathlib import Path
import stat

from .connector_process import identity
from .core import commands as c
from .core.models import Lease, Workshop
from .resource_reservations import bank_activity, resource_guard
from .run_cleanup import bank_proof

ACTION = 'reconcile-local-browser-leases'
WORKSHOP_ROOT = Path('/tmp/cab')
BROWSERS = {'browser:chromium': 'chromium', 'browser:firefox': 'firefox'}


def process_stopped(executor, uid):
    """Le reçu désigne le parent du bac à sable à espace PID privé."""
    pid = executor.get('pid')
    if (type(pid) is not int or pid < 1 or executor.get('uid') != uid
            or not executor.get('start') or not executor.get('boot')):
        return False
    observed = identity(pid)
    if observed is None:
        return not Path('/proc').joinpath(str(pid)).exists()
    return (executor['boot'], executor['start']) != (observed['boot'], observed['start'])


def isolated_environment(request, receipt):
    environment = receipt.get('execution_environment')
    if environment != 'ted-candidate':
        return environment in ('sandbox', 'ted-host')
    candidate = request.get('ted_environment')
    return (request.get('ted_candidate') is True and isinstance(candidate, str)
            and candidate != '' and receipt.get('ted_environment') == candidate)


def local_receipts(run, lease):
    rows = bank_activity(run.pk, lease.resource_id, lease.created).select_related('operation').order_by('pk')
    receipts = []
    for entry in rows:
        op = entry.operation
        receipt = op.receipt
        request = op.request
        if not (op.run_id == run.pk and entry.state == 'RELEASED' and op.state == 'COMPLETED'
                and op.dispatched and receipt.get('dispatched') is True
                and request.get('kind') == 'local' and not request.get('write_paths')
                and not request.get('host_authorization')
                and request.get('generation') == run.generation
                and request.get('session_id') == run.session_id
                and lease.resource_id in request.get('resources', [])
                and isolated_environment(request, receipt)
                and receipt.get('request_id') == op.request_id
                and receipt.get('input_digest') == op.input_digest
                and op.receipt_digest == c.digest(receipt)
                and process_stopped(receipt.get('executor') or {}, run.actor.uid)):
            return []
        receipts.append({'request_id': op.request_id, 'sha256': op.receipt_digest})
    return receipts


def inspect_workshop(run, browsers):
    known = Workshop.objects.filter(run=run).first()
    if known is None:
        return None
    target = WORKSHOP_ROOT / run.project_id / '.cab-tests' / run.change / run.run_id
    if str(target) != known.path or target.resolve() != target:
        return None
    try:
        fd = os.open(target, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            info = os.fstat(fd)
            if (not stat.S_ISDIR(info.st_mode) or info.st_uid != known.uid or known.uid != run.actor.uid
                    or (info.st_dev, info.st_ino) != (known.device, known.inode)):
                return None
            names = os.listdir(fd)
            clean = [browser for browser in browsers
                     if not any(name.startswith(browser + '-profile-') for name in names)]
            return {'device': info.st_dev, 'inode': info.st_ino, 'uid': info.st_uid}, clean
        finally:
            os.close(fd)
    except OSError:
        return None


def preview(run, current):
    if not current.get('attempt') or not run.configuration.get('stage_reservations'):
        return None
    if run.operation_set.filter(request__kind='local').exclude(state__in=c.TERMINAL).exists():
        return None

    from .session_terminal import CONSOLES, REGISTRY

    if not REGISTRY.acquire(blocking=False):
        return None
    try:
        if any(console.scope[0] == run.pk and console.finished is None for console in CONSOLES.values()):
            return None
        return _preview(run, current)
    finally:
        REGISTRY.release()


def _preview(run, current):
    leases = Lease.objects.filter(run=run, stage_attempt=current['attempt'], state='HELD',
                                  operation__isnull=True, resource_id__in=BROWSERS).order_by('pk')
    candidates = []
    for lease in leases:
        if lease.evidence.get('uncertain') or bank_proof(lease) != ():
            continue
        receipts = local_receipts(run, lease)
        if receipts:
            candidates.append({'id': lease.pk, 'resource': lease.resource_id, 'fencing': lease.fencing,
                               'operations': receipts})
    observed = inspect_workshop(run, [BROWSERS[lease['resource']] for lease in candidates]) if candidates else None
    if not observed:
        return None
    workshop, clean = observed
    ready = [lease for lease in candidates if BROWSERS[lease['resource']] in clean]
    if ready:
        return {'action': ACTION, 'stage': current['stage'], 'attempt': current['attempt'],
                'workshop': workshop, 'leases': ready}
    return None


def apply(run, proof, request_id):
    from .session_terminal import CONSOLES, REGISTRY
    from .stage_reservations import current

    resource_guard()
    c.require(REGISTRY.acquire(blocking=False), 'cleanup-terminal-pending')
    try:
        c.require(not any(console.scope[0] == run.pk and console.finished is None for console in CONSOLES.values()),
                  'cleanup-terminal-pending')
        c.require(not run.operation_set.filter(request__kind='local').exclude(state__in=c.TERMINAL).exists(),
                  'run-recovery-preview-stale')
        observed = _preview(run, current(run))
        c.require(observed == {key: proof[key] for key in ('action', 'stage', 'attempt', 'workshop', 'leases')},
                  'run-recovery-preview-stale')
        for item in proof['leases']:
            lease = Lease.objects.select_for_update().get(pk=item['id'], run=run, state='HELD',
                                                          stage_attempt=proof['attempt'])
            lease.evidence = {**lease.evidence, 'disposition': 'local-browser-reconciled',
                              'request_id': request_id, 'workshop': proof['workshop'],
                              'operations': item['operations']}
            lease.state = 'RELEASED'
            lease.save(update_fields=['evidence', 'state'])
        return {'state': 'RELEASED', 'resources': [item['resource'] for item in proof['leases']],
                'stage': proof['stage'], 'attempt': proof['attempt']}
    finally:
        REGISTRY.release()
