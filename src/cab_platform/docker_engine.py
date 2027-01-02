"""Observed host Docker state and the Docker operation of the CAB APT worker."""

import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile

from . import apt_packages as apt, apt_sources as source, github_packages as github
from .core.models import GithubPackage

PACKAGES = ('containerd.io', 'docker-ce', 'docker-ce-cli', 'docker-buildx-plugin',
            'docker-compose-plugin')
TOOLKIT = 'nvidia-container-toolkit'
DAEMON = Path('/etc/docker/daemon.json')
DIU_LOG_OPTIONS = {'tag': 'docker-{{.Name}}', 'mode': 'non-blocking'}
DRIVER = re.compile(r'(?:nvidia-(?:driver(?:-cuda)?|kernel(?:-open)?-dkms|open|dkms)|'
                    r'cuda-drivers)(?:-\d+)?(?:-server|-open)?$')
RELATED = re.compile(r'(?:libnvidia|libcuda|libnvcuvid|nvidia-|firmware-nvidia|'
                     r'xserver-xorg-video-nvidia|cuda-drivers)')
REGISTRY = re.compile(r'(?:[A-Za-z0-9][A-Za-z0-9.-]*|\[[0-9a-fA-F:]+\])(?::[0-9]{1,5})?')


def local_command(argv, *, timeout=10):
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError):
        return None


def nvidia_inventory():
    rows = source.run(['/usr/bin/dpkg-query', '-W',
                       '-f=${Package}\t${Architecture}\t${Version}\t${source:Package}\t${db:Status-Status}\n'])
    packages = [tuple(line.split('\t', 4)) for line in rows.splitlines()]
    drivers = {origin for name, _, _, origin, status in packages
               if status == 'installed' and DRIVER.fullmatch(name)}
    if not drivers:
        return {'present': False, 'packages': [], 'active_version': None}
    details = [{'name': name, 'architecture': arch, 'version': version}
               for name, arch, version, origin, status in packages
               if status == 'installed' and (origin in drivers or RELATED.match(name))]
    active = local_command(['/usr/bin/nvidia-smi', '--query-gpu=driver_version', '--format=csv,noheader'])
    versions = sorted(set(active.stdout.split())) if active and active.returncode == 0 else []
    return {'present': True, 'packages': details, 'active_version': ', '.join(versions) or None}


def daemon_state():
    try:
        with DAEMON.open('rb') as handle:
            before = handle.read(1024 * 1024 + 1)
    except FileNotFoundError:
        if DAEMON.is_symlink():
            raise apt.AptError('docker-config-unavailable')
        return None, {}
    if DAEMON.is_symlink() or len(before) > 1024 * 1024:
        raise apt.AptError('docker-config-unavailable')
    try:
        config = json.loads(before)
    except (UnicodeError, ValueError) as error:
        raise apt.AptError('docker-config-invalid') from error
    if not isinstance(config, dict):
        raise apt.AptError('docker-config-invalid')
    return before, config


def registry_values(values):
    if not isinstance(values, list) or len(values) > 64:
        raise apt.AptError('docker-registries-invalid')
    result = []
    for value in values:
        if not isinstance(value, str) or not 1 <= len(value) <= 255:
            raise apt.AptError('docker-registries-invalid')
        if '/' in value:
            try:
                ipaddress.ip_network(value, strict=False)
            except ValueError as error:
                raise apt.AptError('docker-registries-invalid') from error
        elif not REGISTRY.fullmatch(value):
            raise apt.AptError('docker-registries-invalid')
        if value not in result:
            result.append(value)
    return result


def settings(before, config):
    return {'log_driver': config.get('log-driver', 'syslog'),
            'insecure_registries': config.get('insecure-registries', [])}


def configured_daemon(before, config, values, nvidia_runtime):
    from copy import deepcopy

    result = deepcopy(config)
    effective = settings(before, config)
    effective.update({key: values[key] for key in effective if values.get(key) is not None})
    driver = effective['log_driver']
    if not isinstance(driver, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}', driver):
        raise apt.AptError('docker-log-driver-invalid')
    if driver != result.get('log-driver') and driver != 'syslog':
        result.pop('log-opts', None)
    result['log-driver'] = driver
    if driver == 'syslog':
        options = result.setdefault('log-opts', {})
        if not isinstance(options, dict):
            raise apt.AptError('docker-config-invalid')
        options.update(DIU_LOG_OPTIONS)

    if values.get('insecure_registries') is not None:
        registries = registry_values(effective['insecure_registries'])
        existing = config.get('insecure-registries', [])
        if not isinstance(existing, list) or any(entry not in existing for entry in registries):
            raise apt.AptError('docker-insecure-registry-addition-unavailable')
        if registries != existing:
            result['insecure-registries'] = registries
    if nvidia_runtime:
        runtimes = result.setdefault('runtimes', {})
        if not isinstance(runtimes, dict) or not isinstance(runtimes.get('nvidia', {}), dict):
            raise apt.AptError('docker-config-invalid')
        runtime = runtimes.setdefault('nvidia', {})
        runtime.update(path='nvidia-container-runtime')
        runtime.setdefault('args', [])
    return result


def service_state():
    result = local_command(['/usr/bin/systemctl', 'is-active', 'docker.service'])
    state = result.stdout.strip() if result else ''
    return state if state in {'active', 'inactive', 'failed', 'activating', 'deactivating', 'reloading'} else 'unknown'


def write_daemon(content, mode, *, validate=False):
    DAEMON.parent.mkdir(mode=0o755, exist_ok=True)
    if DAEMON.parent.resolve() != DAEMON.parent:
        raise apt.AptError('docker-config-unavailable')
    fd, filename = tempfile.mkstemp(prefix='.cab-daemon-', dir=DAEMON.parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            os.fchmod(handle.fileno(), mode)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        if validate:
            check = local_command(['/usr/bin/dockerd', '--validate', '--config-file', filename])
            if not check or check.returncode:
                raise apt.AptError('docker-config-validation-failed')
        os.replace(filename, DAEMON)
    finally:
        Path(filename).unlink(missing_ok=True)


def apply_daemon(before, config, result):
    if before is not None and config == result:
        return
    if daemon_state()[0] != before:
        raise apt.AptError('docker-config-changed')
    mode = stat.S_IMODE(DAEMON.stat().st_mode) if before is not None else 0o644
    active = service_state() == 'active'
    write_daemon((json.dumps(result, indent=2, ensure_ascii=False) + '\n').encode(), mode, validate=True)
    if not active:
        return
    restart = ['/usr/bin/systemctl', 'restart', 'docker.service']
    command = local_command(restart, timeout=90)
    if command and command.returncode == 0 and service_state() == 'active':
        return
    if before is None:
        DAEMON.unlink()
    else:
        write_daemon(before, mode)
    restored = local_command(restart, timeout=90)
    if not restored or restored.returncode or service_state() != 'active':
        raise apt.AptError('docker-config-restore-unconfirmed')
    raise apt.AptError('docker-config-activation-failed')


def compose_state():
    row = GithubPackage.objects.filter(pk=github.COMPOSE_REPOSITORY).first()
    data = row.data or {} if row else {}
    receipt = next(iter(data.get('operations', [])), None)
    from .docker_package_adoption import fingerprint

    binary = shutil.which('docker-compose')
    try:
        observed = (github.local_state(row) if row and data.get('config') else None) or {}
        if not binary or not observed or Path(binary).resolve() != Path(observed['path']).resolve():
            observed = {}
    except (github.GithubPackageError, OSError, ValueError):
        observed = {}
    version = observed.get('version')
    if binary and not observed:
        version = github.probe_version(Path(binary))
    remote = data.get('remote')
    snapshot = observed.get('adoption')
    controllable = bool(observed.get('managed') or snapshot)
    local_version = github.stable_version(version)
    remote_version = github.stable_version(remote['version']) if remote else None
    return {'version': version, 'path': binary, 'managed': bool(observed.get('managed')),
            'can_remove': controllable,
            'can_update': bool(controllable and local_version and remote_version and local_version < remote_version),
            'remove_digest': fingerprint(snapshot), 'remote': remote, 'receipt': receipt}


def dive_state():
    from types import SimpleNamespace
    from .docker_package_adoption import DIVE

    row = GithubPackage.objects.filter(pk=DIVE).first()
    data = (row.data or {}) if row else {}
    receipt = next(iter(data.get('operations', [])), None)
    try:
        local = github.local_state(row or SimpleNamespace(repository=DIVE))
    except (github.GithubPackageError, OSError, ValueError):
        return {'installed': None, 'version': None, 'path': None, 'can_install': False,
                'can_remove': False, 'can_update': False, 'receipt': receipt}
    detected = local or {}
    version = detected.get('version')
    remote = github.effective_remote(data, local, DIVE) or {}
    version_key = github.stable_version(version)
    target_key = github.stable_version(remote.get('version'))
    manageable = bool(detected.get('managed') or detected.get('adoption'))
    return {'installed': False if local is None else True if version else None,
            'version': version, 'path': detected.get('path'),
            'can_install': local is None and bool(remote),
            'can_remove': manageable,
            'can_update': bool(manageable and version_key and target_key and version_key < target_key),
            'receipt': receipt}


def observation(admin=False):
    data = apt.catalog().data
    local = apt.installed()
    compose = compose_state()
    dive = dive_state()
    try:
        configuration = settings(*daemon_state())
    except apt.AptError:
        configuration = None
    ops = apt.receipts(data, 'docker-engine', 'docker')
    return {'admin': admin and github.writes_allowed(),
            'installed': all(name in local for name in PACKAGES),
            'packages': [{'name': name, 'version': local.get(name)} for name in PACKAGES],
            'compose': {key: value for key, value in compose.items() if key not in ('remote', 'remove_digest')},
            'dive': dive,
            'nvidia': nvidia_inventory(), 'toolkit': local.get(TOOLKIT),
            'service': service_state(), 'settings': configuration,
            'operations': ops, 'busy': any(item['state'] in apt.PROTECTED for item in data.get('operations', []))
                     or bool(compose['receipt'] and compose['receipt']['state'] in github.PROTECTED)}


def containers():
    if service_state() != 'active':
        return []
    output = local_command(['/usr/bin/docker', '--host', 'unix:///var/run/docker.sock',
                            'ps', '--format', '{{.Names}}'])
    if not output or output.returncode:
        raise apt.AptError('docker-containers-unavailable')
    return sorted(output.stdout.splitlines())


def package_candidate(action, targets, origins=None, ambiguous=None):
    changes = apt.simulate(action, targets) if targets else []
    if action == 'uninstall':
        if any(change['action'] != 'Remv' or apt.normalized(change['package']) not in targets for change in changes):
            raise apt.AptError('docker-package-removal-outside-plan')
    elif any(change['action'] != 'Inst' for change in changes):
        raise apt.AptError('docker-package-install-would-remove')
    return {'action': action, 'targets': targets, 'changes': changes, 'origins': origins or {},
            'needs_uri': ambiguous or [],
            'desired': dict(target.split('=', 1) for target in targets if '=' in target)}


def repository_plans(names, data):
    repositories = source.scan()
    expected = {'Docker': 'https://download.docker.com/linux/debian',
                'NVIDIA Container Toolkit': 'https://nvidia.github.io/libnvidia-container/stable/deb/amd64'}
    result = {}
    for name in names:
        config = data['packages'].get(name, {})
        row = repositories.get(config.get('repository'), {})
        label = 'NVIDIA Container Toolkit' if name == TOOLKIT else 'Docker'
        if row.get('uri', '').rstrip('/') != expected[label]:
            raise apt.AptError('docker-apt-source-unavailable')
        identity = row['id']
        result[name] = {'id': identity, 'name': label, 'active': row['active'],
                        'activation': None if row['active'] else apt.source_plan(identity, 'activate', {}, data)}
    return result


def compose_plan(wanted, compose):
    if wanted is None or wanted is True and compose['version'] or wanted is False and not compose['path']:
        return None
    if not wanted:
        if not (compose['managed'] or compose.get('can_remove')):
            raise apt.AptError('docker-compose-unmanaged')
        return {'action': 'uninstall', 'version': compose['version'], 'sha256': compose.get('remove_digest')}
    if compose['path'] or not compose['remote']:
        raise apt.AptError('docker-compose-release-unavailable')
    return {'action': 'install', 'version': compose['remote']['version'], 'sha256': compose['remote']['sha256']}


def plan(action, values, data):
    local = apt.installed()
    if action not in {'install', 'uninstall', 'configure'}:
        raise apt.AptError('docker-action-invalid')
    running = containers() if action != 'configure' or service_state() == 'active' else []
    result = {'action': action, 'packages': [], 'repositories': [], 'containers': running,
              'changes': [], 'compose': None}
    if action == 'uninstall':
        service = local_command(['/usr/bin/systemd-detect-virt', '--container'])
        if not service or service.returncode != 1:
            raise apt.AptError('docker-engine-host-required')
        if any(re.match(r'cab(?:[-_]|$)', name, re.I) for name in running):
            raise apt.AptError('docker-engine-used-by-cab')
        candidate = package_candidate('uninstall', [name for name in reversed(PACKAGES) if name in local])
        return {**result, 'packages': candidate['targets'], 'changes': candidate['changes']}

    nvidia = nvidia_inventory()['present']
    before, config = daemon_state()
    engine_installed = all(name in local for name in PACKAGES)
    result['compose'] = compose_plan(values.get('compose'), compose_state())
    names = [name for name in PACKAGES if action == 'install' and name not in local]
    if nvidia and TOOLKIT not in local and (action == 'install' or engine_installed):
        names.append(TOOLKIT)
    repos = repository_plans(names, data)
    effective = configured_daemon(before, config, values, nvidia and bool(shutil.which('nvidia-container-runtime')))
    if nvidia and TOOLKIT in names:
        effective = configured_daemon(before, config, values, True)
    configure = action == 'install' or engine_installed
    changes = before is None or effective != config
    return {**result, 'packages': names, 'repositories': list({row['id']: row for row in repos.values()}.values()),
            'package_sources': {name: row['id'] for name, row in repos.items()},
            'daemon_digest': apt.hash_data(config) if before is not None else None,
            'daemon': settings(before, effective) if configure else None,
            'restart': configure and changes and service_state() == 'active',
            'nvidia': nvidia}


def install_targets(candidate):
    repositories = source.scan()
    targets, origins, ambiguous = [], {}, []
    for name, identity in candidate['package_sources'].items():
        candidates = apt.versions(name, repositories)
        version = candidates.get(identity)
        if not version or not apt.VERSION.fullmatch(version):
            raise apt.AptError('docker-apt-candidate-unavailable')
        targets.append(f'{name}={version}')
        origins[name] = repositories[identity]['uri']
        if list(candidates.values()).count(version) > 1:
            ambiguous.append(name)
    return package_candidate('install', targets, origins, ambiguous)


def perform(record, data):
    intent, request = record['intent'], record['id']
    action, values = intent['action'], intent['values']
    candidate = plan(action, values, data)
    if apt.hash_data(candidate) != intent['digest']:
        raise apt.AptError('apt-state-changed')
    if action == 'uninstall':
        removal = package_candidate(action, candidate['packages'])
        if removal['changes'] != candidate['changes']:
            raise apt.AptError('apt-state-changed')
        if removal['targets']:
            apt.progress(request, 'running')
            apt.execute_package(removal)
        if any(name in apt.installed() for name in PACKAGES):
            raise apt.AptError('apt-operation-unconfirmed')
        apt.progress(request, 'completed')
        return

    apt.progress(request, 'running')
    for repository in candidate['repositories']:
        activation = repository['activation']
        if activation:
            row = source.scan().get(repository['id'])
            live = apt.source_plan(repository['id'], 'activate', {}, data)
            if live != activation:
                raise apt.AptError('apt-state-changed')
            source.write_source('activate', row, activation['values'])
    if candidate['packages']:
        apt.update_indexes()
        packages = install_targets(candidate)
        if not apt.check_downloads(packages['targets'], packages['origins']) and packages['needs_uri']:
            raise apt.AptError('apt-package-origin-ambiguous')
        apt.execute_package(packages)
        local = apt.installed()
        if any(local.get(name) != version for name, version in packages['desired'].items()):
            raise apt.AptError('apt-operation-unconfirmed')
    if candidate['daemon'] is not None:
        before, config = daemon_state()
        if (apt.hash_data(config) if before is not None else None) != candidate['daemon_digest']:
            raise apt.AptError('docker-config-changed')
        runtime = candidate['nvidia'] and bool(shutil.which('nvidia-container-runtime'))
        if candidate['nvidia'] and not runtime:
            raise apt.AptError('docker-nvidia-runtime-unavailable')
        apply_daemon(before, config, configured_daemon(before, config, values, runtime))
    compose = candidate['compose']
    if compose:
        try:
            if not github.writes_allowed():
                raise github.GithubPackageError('github-package-qualification-active')
            github.queue_operation(github.COMPOSE_REPOSITORY, compose['action'], 'docker-' + request,
                                   True, compose['sha256'])
        except (github.GithubPackageError, GithubPackage.DoesNotExist) as error:
            raise apt.AptError('docker-compose-operation-unavailable') from error
    apt.progress(request, 'completed')
