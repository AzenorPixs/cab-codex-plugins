"""CAB APT catalogue, confirmations, provenance and durable receipts."""

import json
import re
import shlex
import tempfile
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote, urlsplit

from django.db import close_old_connections, connection, transaction
from django.utils import timezone

from . import apt_sources as source
from .apt_sources import AptError
from .core.models import AptCatalog


PKG = re.compile(r'[a-z0-9][a-z0-9+.-]+(?::[a-z0-9][a-z0-9-]*)?')
VERSION = re.compile(r'[0-9][A-Za-z0-9.+:~_-]*')
REQUEST = re.compile(r'[A-Za-z0-9_-]{1,80}')
WORKER_LOCK = 703019
CATALOG = 'system'
PROTECTED = {'pending', 'running', 'unknown'}
PACKAGE_ACTIONS = {'install', 'update', 'uninstall', 'refresh-package'}
SOURCE_ACTIONS = {'add', 'edit', 'activate', 'deactivate', 'refresh'}


def now():
    return timezone.now().isoformat()


def catalog(*, lock=False):
    rows = AptCatalog.objects.select_for_update() if lock else AptCatalog.objects
    return rows.get(pk=CATALOG)


def hash_data(data):
    return source.digest(json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=False))


def package_name(value):
    if not isinstance(value, str) or not PKG.fullmatch(value) or len(value) > 160:
        raise AptError('apt-package-name-invalid')
    return value


def installed():
    output = source.run(['/usr/bin/dpkg-query', '-W',
                         '-f=${Package}\t${Architecture}\t${Version}\t${db:Status-Status}\n'])
    result = {}
    native = source.run(['/usr/bin/dpkg', '--print-architecture']).strip()
    for line in output.splitlines():
        name, arch, version, status = line.split('\t', 3)
        if status == 'installed':
            result[f'{name}:{arch}'] = version
            if arch in (native, 'all'):
                result[name] = version
    return result


def normalized(name):
    return name.split(':', 1)[0]


def versions(package, repositories):
    """Return one candidate per active origin, in APT's version-table order."""
    output = source.run([source.CACHE, 'policy', package_name(package)])
    origins = {}
    active = {identity: row for identity, row in repositories.items() if row['active']}
    version = None
    for line in output.splitlines():
        release = re.fullmatch(r'\s*(?:\*\*\* )?(\S+)\s+\d+\s*', line)
        if release and VERSION.fullmatch(release[1]):
            version = release[1]
            continue
        entry = re.fullmatch(r'\s*\d+\s+(\S+)\s+(\S+)\s+(?:\S+\s+)?Packages\s*', line)
        if not version or not entry:
            continue
        uri, path = entry.groups()
        try:
            uri = source.url(uri)
        except AptError:
            continue
        for identity, repository in active.items():
            suite = repository['suite'].rstrip('/')
            listed = path.rstrip('/')
            if repository['uri'] == uri and (listed == suite or listed.startswith(suite + '/')):
                origins.setdefault(identity, version)
    return origins


def read_packages(names, repositories):
    return {name: versions(name, repositories) for name in names}


def package_list(names):
    if not names:
        return []
    items = list(dict.fromkeys(package_name(value.strip()) for value in names.split(',')))
    if len(items) > 20:
        raise AptError('apt-too-many-linked-packages')
    return items


def display_name(name):
    name = name.strip()
    if not name or len(name) > 120 or not name.isprintable():
        raise AptError('apt-package-name-invalid')
    return name


def creation_plan(name, primary, linked, choices):
    name = display_name(name)
    package_name(primary)
    links = package_list(linked)
    names = [primary, *links]
    if len(set(map(normalized, names))) != len(names):
        raise AptError('apt-linked-package-duplicate')
    repositories = source.scan()
    candidates = read_packages(names, repositories)
    selection, options = {}, {}
    for package, candidates_for_package in candidates.items():
        if not candidates_for_package:
            raise AptError('apt-package-not-in-active-index')
        hint = choices.get(package)
        if hint and hint not in candidates_for_package:
            raise AptError('apt-package-repository-changed')
        selection[package] = hint or (next(iter(candidates_for_package)) if len(candidates_for_package) == 1 else '')
        options[package] = [{'id': repo, 'name': repositories[repo]['name'], 'version': version}
                            for repo, version in candidates_for_package.items()]
    return {'name': name, 'package': primary, 'repository': selection[primary],
            'links': {name: selection[name] for name in links}, 'options': options}


@transaction.atomic
def register(name, primary, linked, choices):
    row = catalog(lock=True)
    data = row.data
    if any(normalized(primary) == normalized(key) for key in data['packages']):
        raise AptError('apt-package-already-registered')
    plan = creation_plan(name, primary, linked, choices)
    if not plan['repository'] or any(not value for value in plan['links'].values()):
        raise AptError('apt-package-repository-required')
    primary = plan['package']
    data['packages'][primary] = {key: plan[key] for key in ('name', 'repository', 'links')}
    data.pop('attempted_at', None)
    row.save(update_fields=['data'])
    return {'package': primary}


@transaction.atomic
def update_metadata(primary, name, linked, choices, expected_revision):
    name = display_name(name)
    row = catalog(lock=True)
    data = row.data
    config = data['packages'].get(primary)
    if config is None:
        raise AptError('apt-package-not-registered')
    revision = config.get('metadata_revision', 0)
    if revision != expected_revision:
        raise AptError('apt-package-metadata-changed')
    if any(item['state'] in PROTECTED for item in data.get('operations', [])):
        raise AptError('apt-operation-pending')

    links = config.get('links', {})
    origins = {primary: config['repository'], **links}
    requested_links = package_list(linked)
    source_changed = set(requested_links) != set(links) or any(
        origin != origins.get(package) for package, origin in choices.items()
        if package == primary or package in requested_links
    )
    updated = {**config, 'name': name}
    if source_changed:
        plan = creation_plan(name, primary, linked, choices)
        if not plan['repository'] or any(not value for value in plan['links'].values()):
            raise AptError('apt-package-repository-required')
        updated.update(repository=plan['repository'], links=plan['links'])
        if 'owned_links' in updated:
            updated['owned_links'] = [link for link in updated['owned_links'] if link in plan['links']]
        observation = data.get('observation', {})
        observation.get('candidates', {}).pop(primary, None)
        data.pop('attempted_at', None)
    if updated != config:
        data['packages'][primary] = {**updated, 'metadata_revision': revision + 1}
        row.save(update_fields=['data'])
    return {'package': primary}


def command_args(action, targets):
    options = ['-o', 'APT::Get::AutomaticRemove=false', '-o', 'APT::Get::AllowUnauthenticated=false']
    if action == 'uninstall':
        return [*options, 'remove', '--', *targets]
    return [*options, '--install-recommends', '--no-remove', 'install', '--', *targets]


def simulate(action, targets):
    result = source.run([source.GET, '-s', *command_args(action, targets)], timeout=25)
    changes = []
    for line in result.splitlines():
        operation = re.match(r'^(Inst|Remv|Purg) ([^\s]+)(.*)', line)
        if operation:
            action_name, name, suffix = operation.groups()
            version = re.search(r'\(([^\s)]+)', suffix) if action_name == 'Inst' else None
            changes.append({'action': action_name, 'package': package_name(name),
                            'version': version[1] if version else None})
    return changes


def other_owners(packages, local, primary, link):
    return [name for name, config in packages.items() if name != primary and name in local
            and normalized(link) in {normalized(item) for item in config.get('links', {})}]


def removal_plan(primary, config, packages, local):
    targets, kept = [primary] if primary in local else [], {}
    for name in config.get('links', {}):
        if name not in local:
            continue
        if name not in config.get('owned_links', []):
            kept[name] = 'already-installed'
        elif other_owners(packages, local, primary, name):
            kept[name] = 'shared'
        else:
            try:
                trial = simulate('uninstall', [*targets, name])
            except AptError:
                kept[name] = 'required'
                continue
            if any(item['action'] != 'Remv' or normalized(item['package']) not in
                   set(map(normalized, [*targets, name])) for item in trial):
                kept[name] = 'required'
            else:
                targets.append(name)
    return targets, kept


def check_downloads(targets, origins):
    """Check acquisition provenance before the executable install command."""
    uris = source.run([source.GET, '--yes', '--print-uris', '--download-only',
                       *command_args('install', targets)], timeout=35)
    approved = set()
    for line in uris.splitlines():
        match = re.match(r"^'([^']+)'\s+(\S+)", line)
        if not match:
            continue
        location, filename = match.groups()
        package = unquote(filename).split('_', 1)[0]
        if package not in origins:
            continue
        base = origins[package]
        request = urlsplit(location)
        repository = urlsplit(base)
        if (request.scheme, request.netloc) != (repository.scheme, repository.netloc) or not request.path.startswith(
                repository.path.rstrip('/') + '/'):
            raise AptError('apt-package-origin-mismatch')
        approved.add(package)
    if set(origins) - approved:
        # Cached packages have no URI in the acquisition plan. The exact version
        # must then occur under one active source, checked when building the plan.
        return False
    return True


def package_plan(primary, action, data):
    if action not in PACKAGE_ACTIONS - {'refresh-package'}:
        raise AptError('apt-action-invalid')
    packages = data['packages']
    if primary not in packages:
        raise AptError('apt-package-not-registered')
    config = packages[primary]
    local = installed()
    repositories = source.scan()
    linked = config.get('links', {})
    targets, kept, origins, needs_uri = [], {}, {}, []
    if action == 'uninstall':
        targets, kept = removal_plan(primary, config, packages, local)
    else:
        if action == 'update' and primary not in local:
            raise AptError('apt-package-not-installed')
        for name, identity in {primary: config['repository'], **linked}.items():
            candidates = versions(name, repositories)
            version = candidates.get(identity)
            if action == 'install' and name in local:
                continue
            if name != primary and name in local:
                continue
            if not version or not VERSION.fullmatch(version):
                raise AptError('apt-package-source-unavailable')
            targets.append(f'{name}={version}')
            origins[normalized(name)] = repositories[identity]['uri']
            if sum(candidate == version for candidate in candidates.values()) > 1:
                needs_uri.append(normalized(name))
    changes = simulate(action, targets) if targets else []
    permitted = {normalized(name) for name in targets}
    if action == 'uninstall' and any(item['action'] != 'Remv' or normalized(item['package']) not in permitted
                                    for item in changes):
        raise AptError('apt-package-removal-outside-plan')
    relevant = {name: local.get(name) for name in (primary, *linked)}
    return {'action': action, 'package': primary, 'targets': targets, 'kept': kept, 'changes': changes,
            'before': relevant, 'origins': origins, 'needs_uri': needs_uri,
            'desired': dict(target.split('=', 1) for target in targets if '=' in target)}


def source_plan(identifier, action, values, data):
    repositories = source.scan()
    row = repositories.get(identifier)
    if action not in SOURCE_ACTIONS:
        raise AptError('apt-action-invalid')
    if action != 'add' and row is None:
        raise AptError('apt-source-not-found')
    if action in ('add', 'edit'):
        values = source.source_form(values)
        target = source.source_id(values['uri'], values['suite'])
        if target != identifier and target in repositories and repositories[target]['refs']:
            raise AptError('apt-source-duplicate')
        if action == 'add' and target in repositories and repositories[target]['refs']:
            raise AptError('apt-source-duplicate')
    elif row:
        values = source.source_form(row) if action == 'activate' and not row['refs'] else {}
        target = identifier
    protected = []
    if action in ('deactivate', 'edit') and row:
        if action == 'deactivate' or target != identifier:
            local = installed()
            protected = [name for name, package in data['packages'].items()
                         if (name in local and package['repository'] == identifier)
                         or any(link in local and repo == identifier for link, repo in package.get('links', {}).items())]
    if protected:
        raise AptError('apt-source-used-by-package')
    if row and len(row['refs']) > 1 and action not in ('add', 'refresh'):
        raise AptError('apt-source-shared')
    return {'action': action, 'repository': identifier, 'target': target, 'values': values,
            'current': [(str(path), index, snapshot) for path, index, snapshot, count in row['refs']] if row else [],
            'active': row['active'] if row else False}


def plan(kind, name, action, source_data=None):
    data = catalog().data
    candidate = (package_plan(name, action, data) if kind == 'package'
                 else source_plan(name, action, source_data or {}, data))
    return {'plan': candidate, 'digest': hash_data(candidate)}


@transaction.atomic
def queue(kind, name, action, request, confirmed, expected, source_data=None):
    if action not in (PACKAGE_ACTIONS if kind == 'package' else SOURCE_ACTIONS):
        raise AptError('apt-action-invalid')
    if not confirmed or not REQUEST.fullmatch(request):
        raise AptError('apt-confirmation-required')
    row = catalog(lock=True)
    intent = {'kind': kind, 'name': name, 'action': action, 'digest': expected, 'values': source_data or {}}
    operations = row.data.setdefault('operations', [])
    for operation in operations:
        if operation['id'] == request:
            if operation['intent'] != intent:
                raise AptError('apt-request-conflict')
            return public_receipt(operation)
    if any(item['state'] in PROTECTED for item in operations):
        raise AptError('apt-operation-pending')
    if kind == 'package' and action == 'refresh-package':
        if name not in row.data['packages']:
            raise AptError('apt-package-not-registered')
    elif not expected:
        raise AptError('apt-confirmation-required')
    receipt = {'id': request, 'intent': intent, 'state': 'pending', 'at': now(), 'error': None}
    operations.insert(0, receipt)
    row.save(update_fields=['data'])
    return public_receipt(receipt)


def public_receipt(item):
    return {**{key: item[key] for key in ('id', 'state', 'at', 'error')},
            'action': item['intent']['action']}


def receipts(data, kind, name):
    return [public_receipt(item) for item in data.get('operations', [])
            if item['intent']['kind'] == kind and name in {item['intent']['name'], item.get('target')}]


@transaction.atomic
def progress(request, state, *, error=None, target=None, owned=None):
    row = catalog(lock=True)
    for operation in row.data['operations']:
        if operation['id'] == request:
            operation.update(state=state, error=error, at=now())
            if target:
                operation['target'] = target
            if owned is not None:
                row.data['packages'][operation['intent']['name']]['owned_links'] = owned
            break
    row.save(update_fields=['data'])



PLAN_HOOK = r"""import json, os, sys
with open(sys.argv[1], encoding='utf-8') as file:
    expected = {tuple(item) for item in json.load(file)}
with os.fdopen(int(os.environ.get('APT_HOOK_INFO_FD', '0')), encoding='utf-8') as pipe:
    version, separator, body = pipe.read().partition('\n\n')
if not separator or version.splitlines()[0] != 'VERSION 2':
    sys.exit(1)
actual = set()
for line in body.splitlines():
    name, previous, direction, current, action = line.split(' ', 4)
    if action == '**REMOVE**':
        actual.add(('Remv', name, None))
    elif action != '**CONFIGURE**':
        actual.add(('Inst', name, current))
sys.exit(int(actual != expected))
"""


def execute_package(candidate):
    with tempfile.TemporaryDirectory(prefix='cab-apt-plan-') as name:
        root = Path(name)
        script = root / 'guard.py'
        script.write_text(PLAN_HOOK, encoding='utf-8')
        approved = root / 'approved.json'
        approved.write_text(json.dumps([
            [item['action'], normalized(item['package']), item['version']]
            for item in candidate['changes']
        ]), encoding='utf-8')
        command = shlex.join(['/usr/bin/python3', '-I', str(script), str(approved)])
        options = ['-o', f'DPkg::Pre-Install-Pkgs::={command}',
                   '-o', f'DPkg::Tools::options::{command}::Version=2']
        source.run([source.GET, '--yes', *options,
                    *command_args(candidate['action'], candidate['targets'])], timeout=600)

def perform_package(record, data):
    intent, request = record['intent'], record['id']
    name, action = intent['name'], intent['action']
    if action == 'refresh-package':
        refresh()
        progress(request, 'completed')
        return
    candidate = package_plan(name, action, data)
    if hash_data(candidate) != intent['digest']:
        raise AptError('apt-state-changed')
    targets = candidate['targets']
    config = data['packages'][name]
    owned = set(config.get('owned_links', []))
    if targets and action != 'uninstall':
        origins = candidate['origins']
        if not check_downloads(targets, origins) and candidate['needs_uri']:
            raise AptError('apt-package-origin-ambiguous')
    if targets:
        progress(request, 'running')
        execute_package(candidate)
    after = installed()
    if action == 'uninstall':
        if any(name in after for name in targets):
            raise AptError('apt-operation-unconfirmed')
        owned.difference_update(targets)
    else:
        if any(after.get(name) != version for name, version in candidate['desired'].items()):
            raise AptError('apt-operation-unconfirmed')
        owned.update(link for link in config.get('links', {}) if link in after and not candidate['before'][link])
    progress(request, 'completed', owned=sorted(owned))


def perform_source(record, data):
    intent, request = record['intent'], record['id']
    candidate = source_plan(intent['name'], intent['action'], intent['values'], data)
    if hash_data(candidate) != intent['digest']:
        raise AptError('apt-state-changed')
    current = source.scan().get(intent['name'])
    progress(request, 'running')
    source.write_source(candidate['action'], current, candidate['values'])
    progress(request, 'completed', target=candidate['target'])


def public_catalog(admin):
    data = catalog().data
    observation = data.get('observation', {})
    packages = []
    busy = any(item['state'] in PROTECTED for item in data.get('operations', []))
    repos = {row['id']: row for row in observation.get('repositories', [])}
    for name, config in data['packages'].items():
        local = observation.get('installed', {}).get(name)
        available = observation.get('candidates', {}).get(name)
        actions = ['refresh-package']
        if not busy and not data.get('error'):
            if local:
                actions.append('uninstall')
                if available and local != available:
                    actions.append('update')
            elif available:
                actions.append('install')
        packages.append({'package': name, 'name': config['name'], 'repository': config['repository'],
                         'repository_name': repos.get(config['repository'], {}).get('name'),
                         'links': list(config.get('links', {})), 'link_repositories': config.get('links', {}),
                         'metadata_revision': config.get('metadata_revision', 0),
                         'local': local, 'candidate': available,
                         'actions': actions if admin and not busy else [],
                         'checked_at': observation.get('at') if name in observation.get('installed', {}) else None,
                         'operations': receipts(data, 'package', name)})
    repositories = [{**repo, 'operations': receipts(data, 'source', repo['id'])} for repo in repos.values()]
    return {'admin': admin, 'packages': packages, 'repositories': repositories,
            'error': data.get('error'), 'busy': busy}


def refresh():
    current = catalog()
    try:
        repositories = source.scan()
        local_all = installed()
        packages = current.data['packages']
        checked = {}
        for identifier, index in source.index_targets():
            indexed_at = source.stamp(index.stat().st_ctime)
            checked[identifier] = max(indexed_at, checked.get(identifier, ''))
        for receipt in current.data.get('operations', []):
            intent = receipt['intent']
            if receipt['state'] == 'completed' and intent['kind'] == 'source' and intent['action'] != 'deactivate':
                identifier = receipt.get('target', intent['name'])
                checked[identifier] = max(receipt['at'], checked.get(identifier, ''))
        observation = {
            'at': now(),
            'repositories': [source.public_source(row, {'checked_at': checked.get(row['id'])})
                             for row in sorted(repositories.values(), key=lambda item: (item['name'].casefold(), item['suite']))],
            'installed': {name: local_all.get(name) for name in packages},
            'candidates': {name: versions(name, repositories).get(config['repository'])
                           for name, config in packages.items()},
        }
    except (AptError, OSError, ValueError):
        observation = None
    with transaction.atomic():
        row = catalog(lock=True)
        if row.data['packages'] != current.data['packages']:
            return
        if observation is not None:
            row.data['observation'] = observation
        row.data.update(error=None if observation is not None else 'apt-observation-unavailable', attempted_at=now())
        row.save(update_fields=['data'])


def run_catalog():
    row = catalog()
    data = row.data
    operation = next(iter(data.get('operations', [])), None)
    if operation and operation['state'] == 'running':
        progress(operation['id'], 'unknown', error='apt-operation-unconfirmed')
    elif operation and operation['state'] == 'pending':
        try:
            dispatch = perform_package if operation['intent']['kind'] == 'package' else perform_source
            dispatch(operation, data)
        except (AptError, OSError, ValueError) as error:
            recorded = catalog().data['operations'][0]
            unknown = recorded['state'] == 'running' and str(error) in {'apt-timeout', 'apt-operation-unconfirmed'}
            progress(operation['id'], 'unknown' if unknown else 'failed',
                     error=str(error) if isinstance(error, AptError) else 'apt-operation-failed')
        refresh()
    elif (data.get('attempted_at') or '') < (timezone.now() - timedelta(minutes=5)).isoformat():
        refresh()


def cycle():
    close_old_connections()
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_try_advisory_lock(%s)', [WORKER_LOCK])
            acquired, = cursor.fetchone()
            if acquired:
                try:
                    run_catalog()
                finally:
                    cursor.execute('SELECT pg_advisory_unlock(%s)', [WORKER_LOCK])
    finally:
        close_old_connections()
