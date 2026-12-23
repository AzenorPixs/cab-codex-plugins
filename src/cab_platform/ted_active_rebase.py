"""Reprend un candidat Web actif à partir d'une installation CABU attestée."""

from pathlib import Path

from . import ted_host as host
from . import ted_migration_retention, ted_package, ted_stateful_cab, ted_web
from .core import commands as c
from .core.models import Event, GitDelivery, GitDeliveryStep, GitSessionEffect
from .paths import STATE, atomic_json, read_json
from .ted_stateful_plan import MIGRATION_PATH

ACTION = 'rebase_active_after_cabu'
JOURNAL = 'cabu-rebase.json'
EVENT = 'ted-active-rebased-after-cabu'


def restoration_point(run, record):
    slot = host.web_slot(run, record)
    ted_web.trusted(slot)
    intent = read_json(slot / 'intent.json', {})
    source = host.web_build_revision(record)
    operation = host.stateful_operation_id(run, record, source, record['web_active'])
    c.require(intent.get('root') == record['root'] and intent.get('baseline') == record['web_baseline']
              and intent.get('candidate') == record['web_active'] and intent.get('source_revision') == source
              and intent.get('stateful_operation') == operation and intent.get('stateful_apply_issued') is True
              and not intent.get('restore_requested') and not intent.get('stateful_restore_issued')
              and intent.get('stateful_candidate') == record['stateful_current']
              and ted_web.revision(slot / 'resources') == record['web_baseline'],
              'ted-active-rebase-restore-point-divergent')
    runtime_path = ted_stateful_cab.OPERATIONS / (operation + '.json')
    ted_web.trusted(runtime_path.parent)
    ted_web.trusted(runtime_path, directory=False)
    runtime = read_json(runtime_path, {})
    identity = {'project': run.project_id, 'run': run.run_id, 'generation': run.generation}
    plan = runtime.get('plan', {})
    c.require(runtime.get('state') == 'APPLIED' and runtime.get('baseline') == record['stateful_baseline']
              and runtime.get('candidate') == record['stateful_current']
              and plan.get('identity') == identity and 'migration' in plan,
              'ted-active-rebase-runtime-restore-unverified')
    point = {'web': c.digest(intent), 'runtime': c.digest(runtime)}
    try:
        migration = ted_migration_retention.applied_migration(record, runtime)
    except ted_web.WebDeploymentError as error:
        raise c.Refused(str(error)) from error
    if migration:
        point['migration'] = migration
    return slot, operation, point


def verify_installation(run, record):
    from .session_delivery import delivery_version_order
    from .system_updates import verified_local_installation

    adapter = host.resolve_web_adapter(run, record)
    controller = adapter.get('stateful', {})
    version, marker = ted_web.version(adapter)
    c.require(adapter == record['web_adapter'] and controller.get('adapter') == 'cab-postgresql'
              and controller.get('target') == 'cab' and controller.get('managed') is True
              and Path(adapter['root']) == ted_package.ROOT / 'web'
              and delivery_version_order(version) > delivery_version_order(record['version'])
              and version == host.source_version(run) and marker != record['marker_digest'],
              'ted-active-rebase-version-divergent')
    installed = verified_local_installation(version)
    c.require(installed and GitDeliveryStep.objects.filter(
        key='verify:package', state='COMPLETED', receipt__verified=True,
        receipt__package_sha256=installed['package_sha256'], delivery__version=version,
        delivery__project=run.project, delivery__state='COMPLETED',
    ).exists(), 'ted-active-rebase-installation-unverified')
    observed, _ = ted_stateful_cab.CabAdapter().preflight()
    c.require(observed['schema'] == record['stateful_current']['schema'],
              'ted-active-rebase-schema-divergent')
    return adapter, version, marker, installed['package_sha256'], observed


def verified_candidate(run, record, migration=None):
    root = host.deployment_source_root(run)
    candidate = {}
    for path, item in record['files'].items():
        retained = bool(migration and path == migration['source'])
        c.require(retained or (item['baseline'] is not None and not path.startswith(MIGRATION_PATH)),
                  'ted-active-rebase-path-protected')
        local = host.file(run, root, path, catalogue_source=True, allow_create=retained)
        packaged = host.file(run, run.project.root, path, catalogue_source=True, allow_create=retained)
        saved = host.deployment_file(run, record, item['deployed'])
        permitted = {item['baseline'], item['current']} if retained else {item['baseline']}
        c.require(local['digest'] == packaged['digest'] and packaged['digest'] in permitted
                  and saved['digest'] == item['current'], 'ted-active-rebase-source-divergent:' + path)
        candidate[path] = {**saved, 'rebased_baseline': packaged['digest']}
    return candidate


def complete_previous(slot, operation, controller, record, intent):
    ledger = STATE / 'ted-stateful' / (controller['target'] + '.json')
    ted_web.trusted(ledger.parent)
    ted_web.trusted(ledger, directory=False)
    observed = read_json(ledger, {})
    receipt = observed.get('receipt', {})
    c.require(observed.get('operation') == operation
              and observed.get('hook') == ted_stateful_cab.CabAdapter.fingerprint()
              and receipt.get('state') == 'APPLIED'
              and ted_web.stateful_revision(receipt) == record['stateful_current'],
              'ted-active-rebase-receipt-divergent')
    snapshot = {**intent, 'controller': {key: value for key, value in observed.items() if key != 'released'}}
    journal = slot / JOURNAL
    if journal.exists():
        ted_web.trusted(journal, directory=False)
        c.require(read_json(journal) == snapshot, 'ted-active-rebase-request-conflict')
    else:
        c.require(not observed.get('released'), 'ted-active-rebase-receipt-divergent')
        atomic_json(journal, snapshot)
    if not observed.get('released'):
        result = ted_web.stateful_request(controller, 'complete', operation=operation)
        c.require(result['state'] == 'APPLIED'
                  and ted_web.stateful_revision(result) == record['stateful_current'],
                  'ted-active-rebase-receipt-divergent')


def rebase(actor, run, record, args):
    from .core.run_lifecycle import guard
    from .publication_boundary import frozen
    from .stage_protocol import authority
    from .stage_reservations import deployment_keys, require_uses

    c.require(actor.pk == run.actor_id and authority(actor, run), 'ted-active-rebase-protected', 403)
    c.require(set(args) == {'request_id', 'digest', 'authorization'}
              and isinstance(args['authorization'], str)
              and 20 <= len(args['authorization'].strip()) <= 4000, 'ted-active-rebase-fields-invalid', 400)
    request_id = c.identifier(args['request_id'])
    fingerprint = c.digest(args)
    prior = Event.objects.filter(run=run, kind=EVENT, data__request_id=request_id).first()
    if prior:
        c.require(prior.data['fingerprint'] == fingerprint, 'ted-active-rebase-request-conflict')
        return prior.data['receipt']
    c.working(run)
    c.require(host.live_contract(run) and run.stage == 6 and record.get('state') in ('ACTIVE', 'REVIEWED')
              and record.get('profile') == ted_web.PROFILE and 'stateful_baseline' in record
              and not run.review and not run.suspension and not frozen(run)
              and not run.mandate.get('native_frozen_at') and 'template_assets' not in record
              and not record.get('applied_migrations') and not GitDelivery.objects.filter(run=run).exists()
              and not GitSessionEffect.objects.filter(run=run).exists(), 'ted-active-rebase-protected')
    host.scoped_ted_authority(run, privileged=True)
    guard(run, allow_measurement=True, allow_held_resources=True)
    require_uses(run, resources=deployment_keys(record))
    c.require(args['digest'] == host.deployment_digest(record)
              and record.get('live_proof', {}).get('digest') == record['web_active']
              and record['live_proof'].get('components') == record['stateful_current']
              and Event.objects.filter(run=run, kind='ted-live_check', data__digest=c.digest({
                  key: value for key, value in record.items() if key != 'review'
              } | {'state': 'ACTIVE'})).exists(), 'ted-active-rebase-proof-unverified')

    slot, operation, point = restoration_point(run, record)
    adapter, version, marker, package, baseline = verify_installation(run, record)
    migration = point.get('migration')
    if migration:
        installed = ted_package.installed()
        ted_migration_retention.observe_acquired(migration, baseline['schema'], installed['files'])
    sources = verified_candidate(run, record, migration)
    complete_previous(slot, operation, adapter['stateful'], record,
                      {'request_id': request_id, 'fingerprint': fingerprint,
                       'deployment': args['digest'], 'package': package, 'restore_point': point})

    updated = host.qualify_web(
        run, {'profile': ted_web.PROFILE, 'files': sorted(sources), 'stateful': True},
        candidate_path=host.renewed_web_candidate(run), reference_root=run.project.root,
    )
    c.require(updated['version'] == version and updated['marker_digest'] == marker
              and updated['web_adapter'] == adapter and updated['stateful_baseline'] == baseline,
              'ted-active-rebase-baseline-divergent')
    updated['web_slot_epoch'] = fingerprint
    for path, saved in sources.items():
        target = updated['files'][path]
        c.require(target['baseline'] == saved['rebased_baseline'], 'ted-active-rebase-source-divergent:' + path)
        if saved['digest'] != target['current']:
            copied = host.deployment_file(run, updated, target['deployed'], expected=target['current'],
                                          content=saved['text'], allow_create=target['baseline'] is None)
            c.require(copied['digest'] == saved['digest'], 'ted-active-rebase-source-divergent:' + path)
            target['current'] = copied['digest']
    if migration and updated['files'][migration['source']]['baseline'] is None:
        updated['applied_migrations'] = {migration['source']: migration['sha256']}
    host.save(run, updated)
    receipt = {'state': 'REBASED', 'request_id': request_id, 'version': version,
               'previous_deployment_digest': args['digest'], 'deployment_digest': host.deployment_digest(updated),
               'restore_point': {'slot': slot.name, 'operation': operation, **point}}
    c.event(run, EVENT, {'request_id': request_id, 'fingerprint': fingerprint, 'previous': record, 'receipt': receipt})
    return receipt
