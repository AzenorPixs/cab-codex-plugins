"""CAB APT catalogue, confirmations, provenance and durable receipts."""

import fcntl
import ipaddress
import json
import re
import shlex
import socket
import subprocess
import tempfile
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote, urlsplit

from django.db import close_old_connections, connection, transaction
from django.utils import timezone

from . import apt_sources as source, flatpak_packages as flatpak
from .apt_sources import AptError
from .core.models import AptCatalog


PKG = re.compile(r'[a-z0-9][a-z0-9+.-]+(?::[a-z0-9][a-z0-9-]*)?')
VERSION = re.compile(r'[0-9][A-Za-z0-9.+:~_-]*')
REQUEST = re.compile(r'[A-Za-z0-9_-]{1,80}')
WORKER_LOCK = 703019
CATALOG = 'system'
FLATPAK_PACKAGE = 'flatpak'
FLATPAK_LINKS = ('bubblewrap', 'fuse3', 'xdg-dbus-proxy')
FLATPAK_DESKTOPS = {
    'gnome-shell': ('gnome-software-plugin-flatpak', 'xdg-desktop-portal-gnome'),
    'plasma-desktop': ('plasma-discover-backend-flatpak', 'kde-config-flatpak', 'xdg-desktop-portal-kde'),
    'cinnamon': ('xdg-desktop-portal-xapp',),
    'mate-session-manager': ('xdg-desktop-portal-xapp',),
    'xfce4-session': ('xdg-desktop-portal-xapp',),
    'lxqt-session': ('xdg-desktop-portal-lxqt',),
    'phosh': ('xdg-desktop-portal-phosh',),
    'hyprland': ('xdg-desktop-portal-hyprland',),
    'sway': ('xdg-desktop-portal-wlr', 'xdg-desktop-portal-gtk'),
    'gnome-software': ('gnome-software-plugin-flatpak',),
    'plasma-discover': ('plasma-discover-backend-flatpak',),
    'budgie-desktop': ('xdg-desktop-portal-gtk',),
    'lxsession': ('xdg-desktop-portal-gtk',),
    'i3-wm': ('xdg-desktop-portal-gtk',),
    'labwc': ('xdg-desktop-portal-wlr', 'xdg-desktop-portal-gtk'),
    'wayfire': ('xdg-desktop-portal-wlr', 'xdg-desktop-portal-gtk'),
    'river': ('xdg-desktop-portal-wlr', 'xdg-desktop-portal-gtk'),
    'niri': ('xdg-desktop-portal-gnome', 'xdg-desktop-portal-gtk'),
}
FLATPAK_INTEGRATIONS = {'gnome-software-plugin-flatpak', 'plasma-discover-backend-flatpak', 'kde-config-flatpak'}
FLATPAK_KINDS = {'flatpak-engine', 'flatpak-remote'}
DPKG_STATE = Path('/var/lib/dpkg')
PROTECTED = {'pending', 'running', 'unknown'}
PACKAGE_ACTIONS = {'install', 'update', 'uninstall', 'refresh-package'}
POSTGRES_ACTIONS = PACKAGE_ACTIONS | {'prepare-source', 'switch-source', 'downgrade-source', 'create-instance'}
POSTGRES_MAJORS = ('16', '17', '18', '19')
POSTGRES_PACKAGE = re.compile(r'postgresql-([1-9][0-9]*(?:\.[0-9]+)?)')
POSTGRES_PREFERENCE = source.APT / 'preferences.d' / 'cab-postgresql-17.pref'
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
        entry = re.fullmatch(r'\s*\d+\s+(\S+)(?:\s+(\S+)(?:\s+\S+)?)?\s+Packages\s*', line)
        if not version or not entry:
            continue
        uri, path = entry.groups()
        try:
            uri = source.url(uri)
        except AptError:
            continue
        for identity, repository in active.items():
            suite = repository['suite'].rstrip('/')
            listed = (path or '').rstrip('/')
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
    if source.debian_codename() == 'trixie' and POSTGRES_PACKAGE.fullmatch(normalized(package_name(primary))):
        raise AptError('apt-postgresql-managed-catalog')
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


def newer(candidate, local):
    return bool(candidate and local and candidate != local and subprocess.run(
        ['/usr/bin/dpkg', '--compare-versions', candidate, 'gt', local], check=False,
        stdin=subprocess.DEVNULL, capture_output=True, timeout=5,
    ).returncode == 0)


def command_args(action, targets):
    options = ['-o', 'APT::Get::AutomaticRemove=false', '-o', 'APT::Get::AllowUnauthenticated=false']
    if action == 'uninstall':
        return [*options, 'remove', '--', *targets]
    if action == 'downgrade-source':
        options.append('--allow-downgrades')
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


def check_downloads(targets, origins, *, action='install'):
    """Check acquisition provenance before the executable install command."""
    uris = source.run([source.GET, '--yes', '--print-uris', '--download-only',
                       *command_args(action, targets)], timeout=35)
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
        majors = {match[1] for target in targets
                  if (match := POSTGRES_PACKAGE.fullmatch(normalized(target)))}
        if majors & cab_postgres_majors(postgres_clusters() if majors else ()):
            raise AptError('apt-postgresql-used-by-cab')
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


def postgres_variants(repositories, metadata=None):
    if source.debian_codename() != 'trixie':
        return {}
    pgdg = next((key for key, row in repositories.items()
                 if row['name'] == 'PostgreSQL PGDG' and row['suite'] == 'trixie-pgdg'), None)
    debian = next((key for key, row in repositories.items()
                   if row['name'] == 'Debian' and row['suite'] == 'trixie'), None)
    variants = {}
    for family, repository, versions_for_family in (
            ('debian', debian, ('17',)), ('pgdg', pgdg, POSTGRES_MAJORS)):
        if not repository:
            continue
        for major in versions_for_family:
            package = f'postgresql-{major}'
            key = f'{package}--{family}'
            saved = (metadata or {}).get(key, {})
            client = f'postgresql-client-{major}'
            links = {**saved.get('links', {}), client: repository}
            variants[key] = {'package': package, 'major': major, 'family': family,
                             'repository': repository, 'links': links,
                             'name': saved.get('name', f'PostgreSQL {major}'),
                             'metadata_revision': saved.get('metadata_revision', 0)}
    return variants


def postgres_config(name, data, repositories):
    config = postgres_variants(repositories, data.get('postgresql_metadata')).get(name)
    if config is None:
        raise AptError('apt-package-not-registered')
    return config


def postgres_links(config, linked, choices, repositories):
    primary = config['package']
    client = f"postgresql-client-{config['major']}"
    origin = config['repository']
    packages = package_list(linked)
    if (client not in packages or choices.get(client, origin) != origin
            or choices.get(primary, origin) != origin):
        raise AptError('apt-postgresql-identity-fixed')
    if len({primary, *map(normalized, packages)}) != len(packages) + 1:
        raise AptError('apt-linked-package-duplicate')
    selected, options = {client: origin}, {}
    for package in packages:
        if package == client:
            continue
        candidates = versions(package, repositories)
        hint = choices.get(package) or config['links'].get(package)
        if hint and hint not in candidates:
            raise AptError('apt-package-repository-changed')
        if not candidates:
            raise AptError('apt-package-not-in-active-index')
        selected[package] = hint or (next(iter(candidates)) if len(candidates) == 1 else '')
        options[package] = [{'id': key, 'name': repositories[key]['name'], 'version': version}
                            for key, version in candidates.items()]
    return selected, options


def discover_postgres(name, variant, linked, choices):
    repositories = source.scan()
    config = postgres_config(variant, catalog().data, repositories)
    _, options = postgres_links(config, linked, choices, repositories)
    return {'name': display_name(name), 'package': config['package'], 'options': options}


@transaction.atomic
def update_postgres_metadata(variant, name, linked, choices, expected_revision):
    name = display_name(name)
    row = catalog(lock=True)
    data = row.data
    repositories = source.scan()
    config = postgres_config(variant, data, repositories)
    revision = config['metadata_revision']
    if revision != expected_revision:
        raise AptError('apt-package-metadata-changed')
    if any(item['state'] in PROTECTED for item in data.get('operations', [])):
        raise AptError('apt-operation-pending')
    old = config['links']
    packages = package_list(linked)
    unchanged = set(packages) == set(old) and all(choices.get(key, value) == value for key, value in old.items())
    if choices.get(config['package'], config['repository']) != config['repository']:
        raise AptError('apt-postgresql-identity-fixed')
    links = old if unchanged else postgres_links(config, linked, choices, repositories)[0]
    if any(not choice for choice in links.values()):
        raise AptError('apt-package-repository-required')
    if name != config['name'] or links != old:
        data.setdefault('postgresql_metadata', {})[variant] = {'name': name, 'links': links,
                                                               'metadata_revision': revision + 1}
        if links != old:
            data.get('observation', {}).get('postgresql', {}).pop(variant, None)
            data.pop('attempted_at', None)
        row.save(update_fields=['data'])
    return {'id': variant, 'package': config['package']}


def postgres_origins(config, repositories):
    if config['family'] == 'pgdg':
        return {config['repository']}
    return {key for key, row in repositories.items() if row['name'] in
            {'Debian', 'Debian Security', 'Debian Updates'} and row['suite'] in
            {'trixie', 'trixie-security', 'trixie-updates'}}


def postgres_target_origins(package, config, repositories):
    if package in {config['package'], f"postgresql-client-{config['major']}"}:
        return postgres_origins(config, repositories)
    return {config['links'][package]}


def postgres_candidate(package, config, repositories):
    allowed = postgres_target_origins(package, config, repositories)
    candidates = versions(package, repositories)
    return next(((key, version) for key, version in candidates.items() if key in allowed), (None, None))


def postgres_family(version):
    if not version:
        return None
    if re.search(r'\.pgdg13(?:\+|$)', version):
        return 'pgdg'
    if re.search(r'(?:\+|~)deb13(?:u[0-9]+)?$', version):
        return 'debian'
    return None


def postgres_local_source(package, version, repositories):
    if not version:
        return None
    local_sources = {identifier for identifier, candidate in versions(package, repositories).items()
                     if candidate == version}
    pgdg = next((key for key, row in repositories.items()
                 if row['name'] == 'PostgreSQL PGDG' and row['suite'] == 'trixie-pgdg'), '')
    families = {family for family in ('debian', 'pgdg') if local_sources & postgres_origins(
        {'family': family, 'repository': pgdg}, repositories)}
    if len(families) > 1:
        return None
    return next(iter(families), postgres_family(version))


def postgres_clusters(*, measure=False):
    executable = Path('/usr/bin/pg_lsclusters')
    if not executable.is_file():
        return []
    output = source.run([str(executable), '--no-header'])
    clusters = []
    for line in output.splitlines():
        fields = line.split(maxsplit=5)
        if len(fields) != 6:
            raise AptError('apt-postgresql-cluster-unavailable')
        major, name, port, status, owner, files = fields
        directory, _, _log = files.rpartition(' ')
        directory = directory.rstrip()
        if not directory.startswith('/'):
            raise AptError('apt-postgresql-cluster-unavailable')
        size = None
        if measure:
            try:
                size = int(source.run(['/usr/bin/du', '-sB1', '--', directory], timeout=10).split()[0])
            except (AptError, ValueError, IndexError):
                pass
        clusters.append({'major': major, 'name': name, 'port': port, 'status': status,
                         'directory': directory, 'size': size, 'owner': owner})
    return clusters


def resolved_addresses(host):
    return {ipaddress.ip_address(row[4][0]) for row in socket.getaddrinfo(
        host, None, type=socket.SOCK_STREAM,
    )}


def local_address(address):
    if address.is_loopback:
        return True
    family = socket.AF_INET if address.version == 4 else socket.AF_INET6
    try:
        with socket.socket(family, socket.SOCK_STREAM) as listener:
            listener.bind((str(address), 0))
    except OSError:
        return False
    return True


def postgres_cluster_serves_cab(cluster):
    from django.conf import settings
    from .database_instances import InstanceError, configured_listen_addresses, query

    observation = None
    configured = settings.DATABASES['default']
    if str(configured.get('PORT') or '5432') != str(cluster['port']):
        return False
    hosts = str(configured.get('HOST') or '').split(',')
    if any(not host or host.startswith('/') for host in hosts):
        return True
    try:
        addresses = {address for host in hosts for address in resolved_addresses(host)
                     if local_address(address)}
        if not addresses:
            return False
        if observation is None and cluster['status'].startswith('online'):
            observation = query(cluster, """
                SELECT json_build_object('server', current_setting('listen_addresses'),
                    'port', current_setting('port')::integer,
                    'directory', current_setting('data_directory'))
            """)
            if not observation or observation['directory'] != cluster['directory']:
                return True
        server = observation['server'] if observation is not None else configured_listen_addresses(cluster)
        names = [name.strip() for name in ('localhost' if server is None else server).split(',')]
        if '*' in names:
            return True
        listeners = {address for name in names if name for address in resolved_addresses(name)}
        return bool(addresses & listeners or any(
            listener.is_unspecified and listener.version == address.version
            for listener in listeners for address in addresses
        ))
    except (InstanceError, socket.gaierror):
        # Un port correspondant reste protégé si son adresse effective est indéterminée.
        return True



def cab_postgres_clusters(clusters):
    return {(cluster['major'], cluster['name']) for cluster in clusters if postgres_cluster_serves_cab(cluster)}


def cab_postgres_majors(clusters):
    return {major for major, _name in cab_postgres_clusters(clusters)}


def postgres_plan(name, action, data):
    repositories = source.scan()
    config = postgres_config(name, data, repositories)
    package = config['package']
    repository = repositories.get(config['repository'])
    if repository is None:
        raise AptError('apt-package-source-unavailable')
    local = installed()
    previous = local.get(package)
    clusters = [cluster for cluster in postgres_clusters() if cluster['major'] == config['major']]
    if action == 'prepare-source':
        activation = source_plan(repository['id'], 'activate', {}, data) if not repository['active'] else None
        return {'action': action, 'selected': name, 'activation': activation,
                'repository': repository['id'], 'local': previous}
    if action == 'uninstall':
        if config['major'] in cab_postgres_majors(clusters):
            raise AptError('apt-postgresql-used-by-cab')
        targets = [package] if previous else []
        changes = simulate(action, targets) if targets else []
        if any(change['action'] != 'Remv' or normalized(change['package']) != package for change in changes):
            raise AptError('apt-package-removal-outside-plan')
        return {'action': action, 'targets': targets, 'changes': changes, 'desired': {},
                'before': previous, 'clusters': clusters,
                'kept': {link: 'already-installed' for link in config['links'] if link in local}}
    creating = action == 'create-instance'
    if action not in {'install', 'update', 'switch-source', 'downgrade-source', 'create-instance'}:
        raise AptError('apt-action-invalid')
    if action in {'switch-source', 'downgrade-source'} and cab_postgres_majors(clusters):
        raise AptError('apt-postgresql-used-by-cab')
    if not repository['active']:
        raise AptError('apt-source-inactive')
    if not creating and (action == 'install') == bool(previous):
        raise AptError('apt-state-changed')
    family = postgres_local_source(package, previous, repositories)
    if (action == 'update' or creating and previous) and family != config['family']:
        raise AptError('apt-postgresql-source-changed')
    if action in {'switch-source', 'downgrade-source'}:
        if family == config['family']:
            return {'action': action, 'targets': [], 'changes': [], 'desired': {},
                    'before': previous, 'clusters': clusters}
        if any(normalized(item).startswith(package + '-') for item in local):
            raise AptError('apt-postgresql-extensions-unverified')
    desired, origins = {}, {}
    for target in (package, *config['links']):
        if creating and target in local:
            desired[target] = local[target]
            continue
        identity, version = postgres_candidate(target, config, repositories)
        if not version or not VERSION.fullmatch(version):
            raise AptError('apt-package-source-unavailable')
        current = local.get(target)
        if version == current:
            if target == package and family != config['family']:
                raise AptError('apt-package-origin-ambiguous')
            continue
        if newer(current, version):
            if action == 'update':
                continue
            if action != 'downgrade-source':
                raise AptError('apt-postgresql-downgrade-confirmation-required')
        desired[target] = version
        origins[target] = repositories[identity]['uri']
        if any(candidate == version and key not in postgres_target_origins(target, config, repositories)
               for key, candidate in versions(target, repositories).items()):
            raise AptError('apt-package-origin-ambiguous')
    targets = [f'{target}={version}' for target, version in desired.items()]
    changes = simulate(action, targets) if targets else []
    if any(change['action'] != 'Inst' for change in changes):
        raise AptError('apt-package-removal-outside-plan')
    keep = {'postgresql-17', 'postgresql-client-17'}
    if creating:
        protected = cab_postgres_majors(postgres_clusters())
        keep.update(f'{prefix}-{major}' for major in protected for prefix in ('postgresql', 'postgresql-client'))
        if any(normalized(change['package']) in keep and normalized(change['package']) in local
               for change in changes):
            raise AptError('apt-postgresql-used-by-cab')
    if config['major'] != '17' and any(normalized(change['package']) in keep for change in changes):
        raise AptError('apt-postgresql-other-major')
    return {'action': action, 'targets': targets, 'changes': changes, 'desired': desired,
            'origins': origins, 'before': previous, 'clusters': clusters,
            'repository': repository['id'], 'family': config['family'], 'major': config['major']}


def postgres_pin(family):
    if family is None:
        return
    marker = b'# CAB PostgreSQL 17\n'
    path = POSTGRES_PREFERENCE
    if path.is_symlink() or (path.exists() and not path.read_bytes().startswith(marker)):
        raise AptError('apt-postgresql-preference-conflict')
    pins = {'debian': ('release o=Debian', 'origin apt.postgresql.org'),
            'pgdg': ('origin apt.postgresql.org', 'release o=Debian')}
    content = marker + ''.join(
        f'Package: postgresql-17 postgresql-client-17\nPin: {pin}\nPin-Priority: {priority}\n\n'
        for pin, priority in zip(pins[family], (990, 100))
    ).encode()
    if not path.exists() or path.read_bytes() != content:
        source.atomic_write(path, content)


def postgres_creation_plan(name, values, data):
    from .database_instances import InstanceError, validate_new_instance

    repositories = source.scan()
    config = postgres_config(name, data, repositories)
    try:
        instance = validate_new_instance(config['major'], values)
    except InstanceError as error:
        raise AptError(str(error)) from error
    preparation = postgres_plan(name, 'prepare-source', data)
    local = preparation['local']
    if local and postgres_local_source(config['package'], local, repositories) != config['family']:
        raise AptError('apt-postgresql-source-changed')
    packages = (None if preparation['activation']
                else postgres_plan(name, 'create-instance', data))
    return {'instance': instance, 'packages': packages, 'preparation': preparation,
            'major': config['major'], 'server_package': config['package'], 'links': list(config['links']),
            'allow_package_cluster': not local and not postgres_clusters()}


def activate_postgres_source(candidate):
    activation = candidate['activation']
    if activation:
        repositories = source.scan()
        row = repositories[candidate['repository']]
        local = installed().get('postgresql-17')
        family = postgres_local_source('postgresql-17', local, repositories)
        if local and family is None:
            raise AptError('apt-postgresql-source-unknown')
        postgres_pin(family)
        source.write_source('activate', row, activation['values'])


def perform_postgres_creation(record, data):
    from .database_instances import InstanceError, create_named_instance

    intent, request = record['intent'], record['id']
    name, values = intent['name'], intent['values']
    creation = postgres_creation_plan(name, values, data)
    if hash_data(creation) != intent['digest']:
        raise AptError('apt-state-changed')
    preparation = creation['preparation']
    if preparation['activation']:
        progress(request, 'running')
        activate_postgres_source(preparation)
    update_indexes()
    active = postgres_creation_plan(name, values, data)
    candidate = active['packages']
    if (candidate is None or creation['packages'] not in (None, candidate)
            or active['allow_package_cluster'] != creation['allow_package_cluster']):
        raise AptError('apt-state-changed')
    expected = expected_package_state(candidate)
    if not expected:
        raise AptError('apt-state-changed')
    if candidate['changes']:
        check_downloads(candidate['targets'], candidate['origins'], action=candidate['action'])
    progress(request, 'running', expected_installed=expected,
             expected_instance={'major': candidate['major'], **creation['instance']})
    if candidate['changes']:
        execute_package(candidate)
    after = installed()
    if any(after.get(package) != version for package, version in expected.items()):
        raise AptError('apt-operation-unconfirmed')
    if candidate['major'] == '17':
        postgres_pin(candidate['family'])
    try:
        create_named_instance(candidate['major'], creation['instance'],
                              allow_package_cluster=creation['allow_package_cluster'])
    except InstanceError as error:
        raise AptError(str(error)) from error
    online = {(row['major'], row['name']) for row in postgres_clusters() if row['status'].startswith('online')}
    if any(row['status'].startswith('online') and (row['major'], row['name']) not in online
           for row in candidate['clusters']):
        raise AptError('apt-postgresql-cluster-unavailable')
    progress(request, 'completed')


def perform_postgres(record, data):
    intent, request = record['intent'], record['id']
    name, action = intent['name'], intent['action']
    if action == 'create-instance':
        perform_postgres_creation(record, data)
        return
    if action == 'refresh-package':
        update_indexes()
        if not refresh():
            raise AptError('apt-observation-unavailable')
        progress(request, 'completed')
        return
    candidate = postgres_plan(name, action, data)
    if hash_data(candidate) != intent['digest']:
        raise AptError('apt-state-changed')
    if action == 'prepare-source':
        if candidate['activation']:
            progress(request, 'running')
            activate_postgres_source(candidate)
        try:
            update_indexes()
        except AptError as error:
            progress(request, 'failed', error=str(error))
            return
        progress(request, 'completed')
        return
    targets = candidate['targets']
    if not targets:
        progress(request, 'completed')
        return
    if action != 'uninstall':
        update_indexes()
        if postgres_plan(name, action, data) != candidate:
            raise AptError('apt-state-changed')
        check_downloads(targets, candidate['origins'], action=action)
    expected = expected_package_state(candidate)
    if not expected:
        raise AptError('apt-state-changed')
    progress(request, 'running', expected_installed=expected)
    execute_package(candidate)
    after = installed()
    if any(after.get(package) != version for package, version in expected.items()):
        raise AptError('apt-operation-unconfirmed')
    if action != 'uninstall':
        if action == 'install' and not candidate['clusters']:
            from .database_instances import InstanceError, installed_cluster

            try:
                installed_cluster(candidate['major'], candidate['clusters'])
            except InstanceError as error:
                raise AptError(str(error)) from error
        if candidate['major'] == '17':
            postgres_pin(candidate['family'])
        before_online = {(item['major'], item['name']) for item in candidate['clusters']
                         if item['status'].startswith('online')}
        after_online = {(item['major'], item['name']) for item in postgres_clusters()
                        if item['status'].startswith('online')}
        if not before_online <= after_online:
            raise AptError('apt-postgresql-cluster-unavailable')
    progress(request, 'completed')


def catalog_update_plan(data):
    local = installed()
    repositories = source.scan()
    updates, desired, origins, needs_uri = [], {}, {}, []
    for name, config in sorted(data['packages'].items()):
        if source.debian_codename() == 'trixie' and POSTGRES_PACKAGE.fullmatch(normalized(name)):
            continue
        if name not in local:
            continue
        candidates = versions(name, repositories)
        identity = config['repository']
        version = candidates.get(identity)
        if not version or not VERSION.fullmatch(version) or not newer(version, local[name]):
            continue
        desired[name] = version
        origins[normalized(name)] = repositories[identity]['uri']
        if sum(candidate == version for candidate in candidates.values()) > 1:
            needs_uri.append(normalized(name))
        updates.append({'id': name, 'name': config['name'], 'local': local[name], 'target': version})
    targets = [f'{name}={version}' for name, version in desired.items()]
    changes = simulate('update', targets) if targets else []
    if any(change['action'] != 'Inst' for change in changes):
        raise AptError('apt-package-removal-outside-plan')
    return {'action': 'update', 'updates': updates, 'targets': targets, 'desired': desired,
            'changes': changes, 'origins': origins, 'needs_uri': needs_uri}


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
            protected.extend(config['package'] for config in data.get('postgresql', {}).values()
                             if config['repository'] == identifier and
                             postgres_family(local.get(config['package'])) == config['family'])
    if protected:
        raise AptError('apt-source-used-by-package')
    if row and len(row['refs']) > 1 and action not in ('add', 'refresh'):
        raise AptError('apt-source-shared')
    return {'action': action, 'repository': identifier, 'target': target, 'values': values,
            'current': [(str(path), index, snapshot) for path, index, snapshot, count in row['refs']] if row else [],
            'active': row['active'] if row else False}


def flatpak_busy(data):
    return any(item['intent']['kind'] in FLATPAK_KINDS and item['state'] in PROTECTED
               for item in data.get('operations', []))


DOCKER_CATALOG_PACKAGES = ('containerd.io', 'docker-ce', 'docker-ce-cli', 'docker-buildx-plugin',
                           'docker-compose-plugin', 'docker-ce-rootless-extras')


def container_catalog_protected(operations):
    affected = {*DOCKER_CATALOG_PACKAGES, 'uidmap', 'nvidia-container-toolkit'}
    for item in operations:
        if item['state'] in {'pending', 'running'}:
            return True
        if item['state'] != 'unknown':
            continue
        intent = item['intent']
        if intent['kind'] == 'catalog':
            expected = item.get('expected_installed')
            if not expected or any(normalized(name) in affected for name in expected):
                return True
        elif intent['kind'] == 'package' and normalized(intent['name']) in affected:
            return True
    return False


def seed_container_packages(packages, repositories):
    docker = next((row['id'] for row in repositories.values()
                   if row.get('uri') == 'https://download.docker.com/linux/debian'
                   and row['name'] == 'Docker'), None)
    if docker:
        for package in DOCKER_CATALOG_PACKAGES:
            packages.setdefault(package, {'name': package, 'repository': docker, 'links': {}})
        config = packages['docker-ce']
        links = config.get('links', {})
        if config['repository'] == docker and 'uidmap' not in links:
            uidmap = flatpak_origin('uidmap', repositories)
            if uidmap is None:
                uidmap = next((row['id'] for row in repositories.values() if row['name'] == 'Debian'), None)
            if uidmap:
                packages['docker-ce'] = {**config, 'links': {**links, 'uidmap': uidmap},
                                         'metadata_revision': config.get('metadata_revision', 0) + 1}
    nvidia = next((row['id'] for row in repositories.values() if row.get('uri') ==
                   'https://nvidia.github.io/libnvidia-container/stable/deb/amd64'), None)
    if nvidia:
        package = 'nvidia-container-toolkit'
        packages.setdefault(package, {'name': package, 'repository': nvidia, 'links': {}})


def flatpak_origin(package, repositories):
    debian = {key: row for key, row in repositories.items()
              if source.release_family(row.get('uri', '')) == 'debian'}
    return next(iter(versions(package, debian)), None)


def flatpak_config(repositories):
    origin = flatpak_origin(FLATPAK_PACKAGE, repositories)
    links = {name: flatpak_origin(name, repositories) for name in FLATPAK_LINKS}
    if not origin or not all(links.values()):
        raise AptError('apt-package-source-unavailable')
    return {'name': 'Flatpak', 'repository': origin, 'links': links}


def flatpak_engine_plan(action, data):
    if action not in {'install', 'uninstall'}:
        raise AptError('apt-action-invalid')
    local = installed()
    state, remotes = flatpak.engine_state()
    if state == 'unavailable' or (action == 'install' and state == 'conflict'):
        raise AptError('flatpak-engine-' + state)
    if action == 'install':
        repositories = source.scan()
        config = data['packages'].get(FLATPAK_PACKAGE) or flatpak_config(repositories)
        integrations = {name for desktop, names in FLATPAK_DESKTOPS.items() if desktop in local
                        for name in names}
        selected = {name: flatpak_origin(name, repositories) for name in sorted(integrations)}
        linked = {**config['links'], **{name: origin for name, origin in selected.items() if origin}}
        entries = {**data['packages'], FLATPAK_PACKAGE: {**config, 'links': linked}}
        candidate = package_plan(FLATPAK_PACKAGE, action, {**data, 'packages': entries})
        candidate['integrations'] = sorted(name for name, origin in selected.items() if origin)
    else:
        targets = [FLATPAK_PACKAGE] if FLATPAK_PACKAGE in local else []
        changes = simulate(action, targets) if targets else []
        if any(item['action'] != 'Remv' or normalized(item['package']) not in
               FLATPAK_INTEGRATIONS | {FLATPAK_PACKAGE} for item in changes):
            raise AptError('apt-package-removal-outside-plan')
        candidate = {'action': action, 'package': FLATPAK_PACKAGE, 'targets': targets,
                     'changes': changes, 'desired': {},
                     'integrations': sorted(normalized(item['package']) for item in changes
                                            if normalized(item['package']) in FLATPAK_INTEGRATIONS),
                     'before': {name: local.get(name) for name in (FLATPAK_PACKAGE, *FLATPAK_INTEGRATIONS)}}
    applications = [] if state == 'absent' else flatpak.command(
        'list', '--system', '--app', '--columns=application').splitlines()
    return {**candidate, 'engine_state': state, 'flathub': remotes.get(flatpak.REMOTE),
            'applications': sorted(applications)}


def observe_flatpak(data):
    state, remotes = flatpak.engine_state()
    flathub = {'name': flatpak.REMOTE, 'url': flatpak.FLATHUB_URL, 'active': False, 'signed': True}
    if state == 'absent':
        remotes = {name: {**remote, 'active': None}
                   for name, remote in data.get('flatpak_remotes', {}).items()}
    remotes = {flatpak.REMOTE: flathub, **remotes}
    return {'state': state, 'busy': flatpak_busy(data), 'repositories': list(remotes.values()),
            'operations': [public_receipt(item) for item in data.get('operations', [])
                           if item['intent']['kind'] in FLATPAK_KINDS]}


def flatpak_remote_plan(name, values):
    state, remotes = flatpak.engine_state()
    if state != 'active':
        raise AptError('flatpak-engine-inactive')
    if name in remotes:
        raise AptError('flatpak-remote-already-exists')
    return flatpak.remote_descriptor(name, values.get('descriptor', ''))


def docker_engine_plan(action, values, data):
    from .docker_engine import plan as docker_plan

    return docker_plan(action, values, data)


def plan(kind, name, action, source_data=None):
    data = catalog().data
    candidate = {'package': lambda: package_plan(name, action, data),
                 'postgresql': lambda: (postgres_creation_plan(name, source_data or {}, data)
                                        if action == 'create-instance' else postgres_plan(name, action, data)),
                 'source': lambda: source_plan(name, action, source_data or {}, data),
                 'docker-engine': lambda: docker_engine_plan(action, source_data or {}, data),
                 'flatpak-engine': lambda: flatpak_engine_plan(action, data),
                 'flatpak-remote': lambda: flatpak_remote_plan(name, source_data or {})[0]}[kind]()
    return {'plan': candidate, 'digest': hash_data(candidate)}


@transaction.atomic
def queue(kind, name, action, request, confirmed, expected, source_data=None):
    allowed = {'catalog': {'update'}, 'package': PACKAGE_ACTIONS,
               'postgresql': POSTGRES_ACTIONS, 'source': SOURCE_ACTIONS,
               'docker-engine': {'install', 'uninstall', 'configure'},
               'flatpak-engine': {'install', 'uninstall'}, 'flatpak-remote': {'add'}}[kind]
    if action not in allowed:
        raise AptError('apt-action-invalid')
    if kind == 'package' and normalized(name) == FLATPAK_PACKAGE and action in {'install', 'uninstall'}:
        raise AptError('flatpak-engine-use-switch')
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
    if kind in FLATPAK_KINDS:
        flatpak.lock_engine()
        if kind == 'flatpak-engine' and action == 'uninstall':
            flatpak.require_idle_applications()
    if kind == 'package' and action == 'refresh-package':
        if name not in row.data['packages']:
            raise AptError('apt-package-not-registered')
    elif kind == 'postgresql' and action == 'refresh-package':
        postgres_config(name, row.data, source.scan())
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
            if (item['intent']['kind'] == kind and name in {item['intent']['name'], item.get('target')})
            or (kind == 'package' and name in item['intent'].get('values', {}).get('packages', []))]


@transaction.atomic
def progress(request, state, *, error=None, target=None, owned=None, expected_installed=None,
             expected_remote=None, expected_instance=None):
    row = catalog(lock=True)
    for operation in row.data['operations']:
        if operation['id'] == request:
            operation.update(state=state, error=error, at=now())
            if target:
                operation['target'] = target
            if expected_installed is not None:
                operation['expected_installed'] = expected_installed
            if expected_remote is not None:
                operation['expected_remote'] = expected_remote
            if expected_instance is not None:
                operation['expected_instance'] = expected_instance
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


def expected_package_state(candidate):
    expected = ({name: None for name in candidate['targets']} if candidate['action'] == 'uninstall'
                else dict(candidate['desired']))
    for change in candidate['changes']:
        if change['action'] == 'Remv':
            version = None
        elif change['action'] == 'Inst' and change['version']:
            version = change['version']
        else:
            return None
        if expected.setdefault(change['package'], version) != version:
            return None
    return expected


def perform_package(record, data):
    intent, request = record['intent'], record['id']
    name, action = intent['name'], intent['action']
    if action == 'refresh-package':
        update_indexes()
        if not refresh():
            raise AptError('apt-observation-unavailable')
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
        progress(request, 'running', expected_installed=expected_package_state(candidate))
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


@transaction.atomic
def record_flatpak_remotes(remotes):
    row = catalog(lock=True)
    row.data['flatpak_remotes'] = remotes
    row.save(update_fields=['data'])


def perform_flatpak(record, data):
    intent, request = record['intent'], record['id']
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_try_advisory_lock(%s)', [flatpak.WORKER_LOCK])
        acquired, = cursor.fetchone()
        if not acquired:
            return
        try:
            if intent['kind'] == 'flatpak-remote':
                candidate, key = flatpak_remote_plan(intent['name'], intent['values'])
                if hash_data(candidate) != intent['digest']:
                    raise AptError('flatpak-state-changed')
                progress(request, 'running', expected_remote=candidate['url'])
                flatpak.install_remote(candidate, key)
                remotes = flatpak.system_remotes()
            else:
                candidate = flatpak_engine_plan(intent['action'], data)
                if hash_data(candidate) != intent['digest']:
                    raise AptError('flatpak-state-changed')
                remotes = flatpak.engine_state()[1]
                targets = candidate['targets']
                if targets and candidate['action'] == 'install':
                    if not check_downloads(targets, candidate['origins']) and candidate['needs_uri']:
                        raise AptError('apt-package-origin-ambiguous')
                progress(request, 'running', expected_installed=expected_package_state(candidate))
                if targets:
                    execute_package(candidate)
                if candidate['action'] == 'install':
                    flatpak.ensure_flathub()
                    remotes = flatpak.system_remotes()
                elif FLATPAK_PACKAGE in installed() or flatpak.engine_state()[0] != 'absent':
                    raise AptError('flatpak-engine-unconfirmed')
            record_flatpak_remotes(remotes)
            progress(request, 'completed')
        finally:
            cursor.execute('SELECT pg_advisory_unlock(%s)', [flatpak.WORKER_LOCK])


def perform_catalog_update(record, data):
    candidate = catalog_update_plan(data)
    if hash_data(candidate) != record['intent']['digest'] or not candidate['targets']:
        raise AptError('apt-state-changed')
    if not check_downloads(candidate['targets'], candidate['origins']) and candidate['needs_uri']:
        raise AptError('apt-package-origin-ambiguous')
    expected = expected_package_state(candidate)
    if not expected:
        raise AptError('apt-state-changed')
    request = record['id']
    progress(request, 'running', expected_installed=expected)
    execute_package(candidate)
    after = installed()
    if any(after.get(name) != version for name, version in expected.items()):
        raise AptError('apt-operation-unconfirmed')
    progress(request, 'completed')


def perform_source(record, data):
    intent, request = record['intent'], record['id']
    candidate = source_plan(intent['name'], intent['action'], intent['values'], data)
    if hash_data(candidate) != intent['digest']:
        raise AptError('apt-state-changed')
    current = source.scan().get(intent['name'])
    if action in {'activate', 'add'} and current and current['name'] == 'PostgreSQL PGDG':
        local = installed().get('postgresql-17')
        family = postgres_local_source('postgresql-17', local, source.scan())
        if local and family is None:
            raise AptError('apt-postgresql-source-unknown')
        postgres_pin(family)
    progress(request, 'running')
    source.write_source(candidate['action'], current, candidate['values'])
    progress(request, 'completed', target=candidate['target'])


def postgres_observation(repositories, local, metadata):
    variants = postgres_variants(repositories, metadata)
    if not variants:
        return {}, {}
    observations = {}
    for key, config in variants.items():
        package = config['package']
        installed_version = local.get(package)
        family = postgres_local_source(package, installed_version, repositories)
        _, candidate = postgres_candidate(package, config, repositories)
        links = {link: {'local': local.get(link), 'candidate': postgres_candidate(link, config, repositories)[1]}
                 for link in config['links']}
        observations[key] = {'local': installed_version, 'candidate': candidate, 'family': family,
                             'links': links, 'active': repositories[config['repository']]['active'],
                             'outdated': family == config['family'] and bool(
                                 newer(candidate, installed_version)
                                 or any(newer(item['candidate'], item['local']) for item in links.values()))}
    return variants, observations


def public_postgres(data, repositories, admin, busy):
    raw = data.get('observation', {})
    observations = raw.get('postgresql', {})
    protected = cab_postgres_clusters(raw.get('postgresql_clusters', []))
    variants = postgres_variants(repositories, data.get('postgresql_metadata'))
    if 'postgresql' in data:
        variants = {key: config for key, config in variants.items() if key in data['postgresql']}
    rows = []
    for key, config in variants.items():
        major = config['major']
        observed = observations.get(key, {})
        local = observed.get('local')
        family = observed.get('family')
        repository = repositories.get(config['repository'], {})
        protected_names = sorted(name for version, name in protected if version == major)
        actions = ['refresh-package'] if admin and not busy else []
        if admin and not busy and not data.get('error') and observed:
            if local and family == config['family']:
                if not protected_names:
                    actions.append('uninstall')
                if observed['outdated']:
                    actions.append('update')
            elif not observed['active'] or not observed['candidate']:
                actions.append('prepare-source')
            elif not local:
                actions.append('install')
            elif major == '17' and not protected_names:
                targets = [(observed['candidate'], local), *[
                    (item['candidate'], item['local']) for item in observed['links'].values()]]
                actions.append('downgrade-source' if any(newer(current, target)
                               for target, current in targets) else 'switch-source')
        clusters = [cluster for cluster in raw.get('postgresql_clusters', []) if cluster['major'] == major]
        rows.append({
            'id': key, 'package': config['package'], 'name': config['name'],
            'repository': config['repository'], 'repository_name': repository.get('name'),
            'links': list(config['links']), 'link_repositories': config['links'],
            'metadata_revision': config['metadata_revision'],
            'local': local, 'candidate': observed.get('candidate'), 'checked_at': raw.get('at'),
            'outdated': observed.get('outdated', False), 'actions': actions,
            'operations': receipts(data, 'postgresql', key),
            'postgresql': {'major': major, 'source': config['family'], 'local_source': family,
                           'observed': bool(observed), 'supported': True,
                           'clusters': clusters, 'binary': f'/usr/lib/postgresql/{major}/bin/postgres',
                           'protected_clusters': protected_names,
                           'checked_links': observed.get('links', {})},
        })
    return rows


def public_catalog(admin):
    data = catalog().data
    observation = data.get('observation', {})
    packages = []
    busy = any(item['state'] in PROTECTED for item in data.get('operations', []))
    repos = {row['id']: row for row in observation.get('repositories', [])}
    protected_postgres = cab_postgres_majors(observation.get('postgresql_clusters', []))
    for name, config in data['packages'].items():
        postgres_package = POSTGRES_PACKAGE.fullmatch(normalized(name))
        if source.debian_codename() == 'trixie' and postgres_package:
            continue
        local = observation.get('installed', {}).get(name)
        available = observation.get('candidates', {}).get(name)
        outdated = observation.get('outdated', {}).get(name, bool(local and available and local != available))
        actions = ['refresh-package']
        if not busy and not data.get('error'):
            if local:
                if name != FLATPAK_PACKAGE and not (postgres_package and postgres_package[1] in protected_postgres):
                    actions.append('uninstall')
                if outdated:
                    actions.append('update')
            elif available and name != FLATPAK_PACKAGE:
                actions.append('install')
        packages.append({'package': name, 'name': config['name'], 'repository': config['repository'],
                         'repository_name': repos.get(config['repository'], {}).get('name'),
                         'links': list(config.get('links', {})), 'link_repositories': config.get('links', {}),
                         'metadata_revision': config.get('metadata_revision', 0),
                         'local': local, 'candidate': available, 'outdated': outdated,
                         'actions': actions if admin and not busy else [],
                         'checked_at': observation.get('at') if name in observation.get('installed', {}) else None,
                         'operations': receipts(data, 'package', name)})
    repositories = [{**repo, 'operations': receipts(data, 'source', repo['id'])}
                    for repo in source.catalogue_repositories(repos.values())]
    packages.extend(public_postgres(data, {repo['id']: repo for repo in repositories}, admin, busy))
    return {'admin': admin, 'packages': packages, 'repositories': repositories,
            'error': data.get('error'), 'busy': busy}


def reconcile_package(operation):
    if not operation or operation['state'] != 'unknown':
        return
    intent = operation['intent']
    creates_instance = intent['kind'] == 'postgresql' and intent['action'] == 'create-instance'
    if not creates_instance and intent['kind'] not in ({'package', 'catalog'} | FLATPAK_KINDS):
        return
    expected = operation.get('expected_installed')
    if intent['kind'] == 'flatpak-engine':
        state, remotes = flatpak.engine_state()
        if intent['action'] == 'uninstall' and state == 'absent':
            progress(operation['id'], 'completed')
        elif intent['action'] == 'install' and state == 'active' and expected == {}:
            record_flatpak_remotes(remotes)
            progress(operation['id'], 'completed')
        elif intent['action'] == 'install' and state == 'incomplete' and expected == {}:
            progress(operation['id'], 'failed', error='flatpak-engine-incomplete')
        if state != 'active' and not (state == 'incomplete' and expected):
            return
    if intent['kind'] == 'flatpak-remote':
        _, remotes = flatpak.engine_state()
        remote = remotes.get(intent['name'])
        if remote and remote['active'] and remote['signed'] and remote['url'] == operation.get('expected_remote'):
            record_flatpak_remotes(remotes)
            progress(operation['id'], 'completed')
        return
    if not expected:
        return
    try:
        apt_config = source.run(['/usr/bin/apt-config', 'shell', 'status', 'Dir::State::status/f',
                                 'no_locking', 'Debug::NoLocking/b']).splitlines()
        if apt_config not in (["status='/var/lib/dpkg/status'"],
                              ["status='/var/lib/dpkg/status'", "no_locking='false'"]):
            return
        # Match the POSIX locks held by APT and dpkg. Never create or truncate them.
        with (DPKG_STATE / 'lock-frontend').open('r+b') as frontend, (DPKG_STATE / 'lock').open('r+b') as backend:
            fcntl.lockf(frontend, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.lockf(backend, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if source.run(['/usr/bin/dpkg', '--audit']).strip():
                return
            local = installed()
            if all(local.get(name) == version for name, version in expected.items()):
                if creates_instance:
                    if observed_created_instance(operation.get('expected_instance')):
                        progress(operation['id'], 'completed')
                elif intent['kind'] == 'flatpak-engine':
                    if flatpak.engine_state()[0] == 'active':
                        progress(operation['id'], 'completed')
                    elif flatpak.engine_state()[0] == 'incomplete':
                        progress(operation['id'], 'failed', error='flatpak-engine-incomplete')
                else:
                    complete_observed_package(operation, expected)
    except (AptError, OSError, ValueError):
        return


def observed_created_instance(expected):
    from .database_instances import InstanceError, observe, resolve

    if not expected:
        return False
    try:
        cluster = resolve(expected['major'], expected['name'])
        return observe(cluster)['observed'] == {'server': expected['server'], 'port': expected['port']}
    except InstanceError:
        return False


@transaction.atomic
def complete_observed_package(operation, expected):
    row = catalog(lock=True)
    latest = next(iter(row.data.get('operations', [])), None)
    if latest != operation:
        return
    if operation['intent']['action'] == 'uninstall':
        package = row.data['packages'][operation['intent']['name']]
        if 'owned_links' in package:
            package['owned_links'] = [name for name in package['owned_links']
                                      if name not in expected or expected[name] is not None]
    latest.update(state='completed', error=None, at=now(), resolution='observed',
                  interruption=operation['error'])
    row.save(update_fields=['data'])


def update_indexes():
    source.run([source.GET, '-o', 'APT::Update::Error-Mode=any',
                '-o', 'APT::Get::AllowUnauthenticated=false', 'update'], timeout=180)


def refresh_catalog():
    try:
        update_indexes()
    except AptError:
        return False
    return refresh()


def refresh():
    current = catalog()
    try:
        repositories = source.scan()
        local_all = installed()
        packages = current.data['packages'].copy()
        if not container_catalog_protected(current.data.get('operations', [])):
            seed_container_packages(packages, repositories)
        if FLATPAK_PACKAGE not in packages:
            try:
                packages[FLATPAK_PACKAGE] = flatpak_config(repositories)
            except AptError:
                pass
        checked = {}
        indexes = source.index_targets()
        for identifier, index in indexes:
            indexed_at = source.stamp(index.stat().st_ctime)
            checked[identifier] = max(indexed_at, checked.get(identifier, ''))
        for receipt in current.data.get('operations', []):
            intent = receipt['intent']
            if receipt['state'] == 'completed' and intent['kind'] == 'source' and intent['action'] != 'deactivate':
                identifier = receipt.get('target', intent['name'])
                checked[identifier] = max(receipt['at'], checked.get(identifier, ''))
        candidates = {name: versions(name, repositories).get(config['repository'])
                      for name, config in packages.items()}
        observation = {
            'at': now(),
            'repositories': [source.public_source(row, {'checked_at': checked.get(row['id'])})
                             for row in sorted(repositories.values(), key=lambda item: (item['name'].casefold(), item['suite']))],
            'installed': {name: local_all.get(name) for name in packages},
            'candidates': candidates,
            'outdated': {name: newer(candidate, local_all.get(name)) for name, candidate in candidates.items()},
        }
        try:
            variants, observations = postgres_observation(repositories, local_all, current.data.get('postgresql_metadata'))
            clusters = postgres_clusters(measure=True) if variants else []
        except (AptError, OSError, ValueError, subprocess.SubprocessError):
            variants = postgres_variants(repositories, current.data.get('postgresql_metadata'))
            observations, clusters = {}, []
        observation.update(postgresql=observations, postgresql_clusters=clusters)
    except (AptError, OSError, ValueError, subprocess.SubprocessError):
        observation = None
    with transaction.atomic():
        row = catalog(lock=True)
        if (row.data['packages'] != current.data['packages']
                or row.data.get('postgresql_metadata') != current.data.get('postgresql_metadata')
                or observation is not None and packages != current.data['packages']
                and row.data.get('operations') != current.data.get('operations')):
            return
        if observation is not None:
            row.data['packages'] = packages
            row.data['observation'] = observation
            row.data['postgresql'] = variants
        row.data.update(error=None if observation is not None else 'apt-observation-unavailable', attempted_at=now())
        row.save(update_fields=['data'])
    reconcile_package(next(iter(current.data.get('operations', [])), None))
    return observation is not None


def perform_docker_engine(operation, data):
    from .docker_engine import perform

    perform(operation, data)


def run_catalog(*, refresh_all=False):
    row = catalog()
    data = row.data
    operation = next(iter(data.get('operations', [])), None)
    if operation and operation['state'] == 'running':
        progress(operation['id'], 'unknown', error='apt-operation-unconfirmed')
        refresh()
    elif operation and operation['state'] == 'pending':
        try:
            dispatch = {'package': perform_package, 'source': perform_source,
                        'catalog': perform_catalog_update, 'postgresql': perform_postgres,
                        'docker-engine': perform_docker_engine,
                        'flatpak-engine': perform_flatpak, 'flatpak-remote': perform_flatpak
                        }[operation['intent']['kind']]
            dispatch(operation, data)
        except (AptError, flatpak.FlatpakPackageError, OSError, ValueError, subprocess.SubprocessError) as error:
            recorded = catalog().data['operations'][0]
            unknown = recorded['state'] == 'running' and (
                operation['intent']['kind'] in {'package', 'catalog', 'postgresql'}
                or isinstance(error, flatpak.FlatpakOperationUnknown)
                or (operation['intent']['kind'] == 'flatpak-engine' and str(error) == 'apt-command-failed')
                or str(error) in {'apt-timeout', 'apt-operation-unconfirmed', 'docker-config-restore-unconfirmed'}
            )
            progress(operation['id'], 'unknown' if unknown else 'failed',
                     error=str(error) if isinstance(error, (AptError, flatpak.FlatpakPackageError)) else 'apt-operation-failed')
        if operation['intent']['action'] != 'refresh-package':
            refresh()
    elif refresh_all:
        return refresh_catalog()
    elif (data.get('attempted_at') or '') < (timezone.now() - timedelta(minutes=5)).isoformat():
        refresh()


def cycle(*, refresh_all=False):
    close_old_connections()
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_try_advisory_lock(%s)', [WORKER_LOCK])
            acquired, = cursor.fetchone()
            if acquired:
                try:
                    return run_catalog(refresh_all=refresh_all)
                finally:
                    cursor.execute('SELECT pg_advisory_unlock(%s)', [WORKER_LOCK])
    finally:
        close_old_connections()
