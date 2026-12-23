"""Conservation CABU d'une migration TED acquise par une génération non reportée."""

from hashlib import sha256
import os

from . import ted_package, ted_stateful, ted_stateful_cab, ted_stateful_plan, ted_web
from .paths import STATE, atomic_json, read_json

JOURNAL = 'cabu-retained-migration.json'


def require(condition, code='ted-active-rebase-migration-unverified'):
    if not condition:
        raise ted_web.WebDeploymentError(code)


def applied_migration(record, runtime):
    """Identifie le seul fichier de migration de l'ancien plan natif."""
    plan = runtime['plan']
    name = plan.get('migration')
    if name is None:
        require(not plan.get('operations') and not plan.get('applied_migrations')
                and runtime['baseline']['schema'] == runtime['candidate']['schema'],
                'ted-active-rebase-runtime-restore-unverified')
        return None
    require(ted_stateful_plan.name(name, ted_stateful_plan.MIGRATION_NAME)
            and not plan.get('applied_migrations')
            and runtime['baseline']['schema'] != runtime['candidate']['schema'],
            'ted-active-rebase-runtime-restore-unverified')
    ted_stateful_plan.validate_operations(plan.get('operations'))
    source = ted_stateful_plan.MIGRATION_PATH + name + '.py'
    pending = [path for path in record['files'] if path.startswith(ted_stateful_plan.MIGRATION_PATH)]
    item = record['files'].get(source, {})
    relative = source.removeprefix('src/')
    change = runtime.get('changes', {}).get('python/' + relative, {})
    content = change.get('after')
    require(pending == [source] and item.get('baseline') is None and change.get('before') is None
            and isinstance(content, str)
            and sha256(content.encode('utf-8')).hexdigest() == item.get('current') == plan['files'].get(source))
    return {'name': name, 'source': source, 'relative': relative, 'sha256': item['current']}


def observe_acquired(migration, schema, files):
    observed = ted_stateful_cab.CabAdapter.database(
        'observe', {'python/' + path: digest for path, digest in files.items()},
        {'migration': None, 'operations': [], 'applied_migrations': [migration['name']]},
    )
    require(observed['schema'] == schema, 'ted-active-rebase-schema-divergent')


def preserve_unowned(root, slot, package, migration, *, operation, point):
    """Détache uniquement le fichier acquis et vérifie le runtime du paquet."""
    files = package['files']
    relative = migration['relative']
    without_migration = {path: digest for path, digest in files.items() if path != relative}
    expected = package['payload_digest']
    target = root / 'python' / relative
    saved = slot / ('retained-' + migration['name'] + '.py')
    journal = slot / JOURNAL
    intent = {'migration': migration, 'operation': operation, 'marker': package['marker_digest'],
              'point': point, 'saved': saved.name}
    if journal.exists():
        ted_web.trusted(journal, directory=False)
        require(read_json(journal) == intent, 'ted-active-rebase-migration-intent-divergent')
    if files and ted_package.payload_digest(files) == expected:
        if relative in files:
            require(files[relative] == migration['sha256'])
        if journal.exists():
            require(ted_package.digest(saved, trusted=True) == migration['sha256'])
        return
    require(files.get(relative) == migration['sha256'] and without_migration
            and ted_package.payload_digest(without_migration) == expected,
            'ted-active-rebase-package-retention-divergent')
    require(not os.path.lexists(saved) and ted_package.digest(target, trusted=True) == migration['sha256'],
            'ted-active-rebase-migration-source-divergent')
    atomic_json(journal, intent)
    os.replace(target, saved)
    for directory in (target.parent, saved.parent):
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    require(ted_package.digest(saved, trusted=True) == migration['sha256'],
            'ted-active-rebase-migration-source-divergent')
    ted_package.installed(root)


def retain_for_installation():
    """Contrôle après dépaquetage, avant toute migration Django du paquet."""
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor

    from . import __version__, ted_active_rebase, ted_host
    from .core.models import Event, Run

    ledger = STATE / 'ted-stateful' / 'cab.json'
    if not ledger.exists():
        return
    ted_web.trusted(ledger.parent)
    ted_web.trusted(ledger, directory=False)
    current = read_json(ledger, {})
    if not current or current.get('released'):
        return
    baseline = current.get('baseline', {})
    candidate = current.get('candidate', {})
    if baseline.get('schema') == candidate.get('schema'):
        return
    operation = current['operation']
    require(current.get('receipt', {}).get('state') == 'APPLIED'
            and ted_web.stateful_revision(current['receipt']) == ted_web.stateful_revision(candidate))
    candidates = []
    for run in Run.objects.filter(configuration__ted__profile='active-web',
                                  configuration__ted__state__in=['ACTIVE', 'REVIEWED'],
                                  configuration__ted__stateful_current=ted_web.stateful_revision(candidate)):
        record = ted_host.state(run)
        source = ted_host.web_build_revision(record)
        if ted_host.stateful_operation_id(run, record, source, record['web_active']) == operation:
            candidates.append((run, record))
    require(len(candidates) == 1)
    run, record = candidates[0]
    prior = {key: value for key, value in record.items() if key != 'review'} | {'state': 'ACTIVE'}
    require(record.get('live_proof', {}).get('components') == record['stateful_current']
            and Event.objects.filter(run=run, kind='ted-live_check', data__digest=ted_host.c.digest(prior)).exists())
    slot, retained_operation, point = ted_active_rebase.restoration_point(run, record)
    require(retained_operation == operation and point.get('migration'))
    migration = point['migration']
    package = ted_package.observe_installed()
    require(package['version'] == __version__, 'ted-active-rebase-package-retention-divergent')
    observe_acquired(migration, record['stateful_current']['schema'], package['files'])
    preserve_unowned(ted_package.ROOT, slot, package, migration, operation=operation, point=point)
    executor = MigrationExecutor(connection)
    executor.loader.check_consistent_history(connection)
    require(not executor.migration_plan(executor.loader.graph.leaf_nodes()),
            'ted-active-rebase-package-migrations-protected')
