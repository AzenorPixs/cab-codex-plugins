"""CAB catalogue and confirmed operations for system Flatpak applications."""

import base64
import configparser
import re
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from django.db import close_old_connections, connection, transaction
from django.utils import timezone

from .core.models import FlatpakPackage


FLATPAK = '/usr/bin/flatpak'
REMOTE = 'flathub'
FLATHUB_URL = 'https://dl.flathub.org/repo/'
FLATHUB_DESCRIPTOR = FLATHUB_URL + 'flathub.flatpakrepo'
REMOTE_NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,62}')
BRANCH = 'stable'
ACTIONS = {'install', 'update', 'uninstall'}
PROTECTED = {'pending', 'running', 'unknown'}
COMMIT = re.compile(r'[a-f0-9]{64}')
APPLICATION_ID = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_-]*(?:\.[A-Za-z0-9_][A-Za-z0-9_-]*){2,}')
REQUEST_ID = re.compile(r'[A-Za-z0-9_-]{1,80}')
WORKER_LOCK = 703018


class FlatpakPackageError(RuntimeError):
    """Stable diagnostic suitable for the API and persisted receipts."""


class FlatpakOperationUnknown(FlatpakPackageError):
    """Mutation was dispatched and its result needs reconciliation."""


@dataclass(frozen=True)
class Snapshot:
    local: dict | None
    remote: dict | None
    local_error: str | None = None
    remote_error: str | None = None

    @property
    def error(self):
        return self.local_error or self.remote_error


def command(*args, mutation=False):
    try:
        return subprocess.run(
            [FLATPAK, *args], check=True, capture_output=True, encoding='utf-8',
            stdin=subprocess.DEVNULL, timeout=300 if mutation else 15,
            env={'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8', 'PATH': '/usr/bin:/bin'},
        ).stdout
    except FileNotFoundError as error:
        raise FlatpakPackageError('flatpak-client-unavailable') from error
    except subprocess.TimeoutExpired as error:
        if mutation:
            raise FlatpakOperationUnknown('flatpak-operation-unconfirmed') from error
        raise FlatpakPackageError('flatpak-source-unavailable') from error
    except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
        code = 'flatpak-operation-failed' if mutation else 'flatpak-source-unavailable'
        raise FlatpakPackageError(code) from error


def origin_name(value):
    if not isinstance(value, str) or not REMOTE_NAME.fullmatch(value):
        raise FlatpakPackageError('flatpak-remote-name-invalid')
    return value


def system_remotes():
    from .apt_sources import AptError, url

    result = {}
    output = command('remotes', '--system', '--show-disabled', '--columns=name,url:f,options')
    for line in output.splitlines():
        name, _, fields = line.partition('\t')
        location, _, options = fields.partition('\t')
        if not REMOTE_NAME.fullmatch(name):
            continue
        try:
            location = url(location)
        except AptError:
            location = None
        flags = options.split(',')
        result[name] = {'name': name, 'url': location, 'active': 'disabled' not in flags,
                        'signed': 'no-gpg-verify' not in flags}
    return result


def engine_state():
    try:
        package = subprocess.run(
            ['/usr/bin/dpkg-query', '-W', '-f=${db:Status-Status}', '--', 'flatpak'],
            capture_output=True, text=True, timeout=3,
            env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'},
        )
        if package.stderr.startswith('dpkg-query: no packages found matching flatpak') or (
                package.returncode == 0 and package.stdout in {'not-installed', 'config-files'}):
            return 'absent', {}
        if package.returncode or package.stdout != 'installed' or not Path(FLATPAK).is_file():
            return 'unavailable', {}
        remotes = system_remotes()
    except (FlatpakPackageError, OSError, subprocess.SubprocessError):
        return 'unavailable', {}
    flathub = remotes.get(REMOTE)
    if flathub and (flathub['url'] != FLATHUB_URL.rstrip('/') or not flathub['signed']):
        return 'conflict', remotes
    return ('active' if flathub and flathub['active'] else 'incomplete'), remotes


def ensure_flathub():
    state, remotes = engine_state()
    if state == 'incomplete':
        if REMOTE in remotes:
            command('remote-modify', '--system', '--enable', '--', REMOTE, mutation=True)
        else:
            command('remote-add', '--system', '--if-not-exists', '--from', '--',
                    REMOTE, FLATHUB_DESCRIPTOR, mutation=True)
    if engine_state()[0] != 'active':
        raise FlatpakPackageError('flatpak-engine-unconfirmed')


def lock_engine():
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_try_advisory_xact_lock(%s)', [WORKER_LOCK])
        acquired, = cursor.fetchone()
    if not acquired:
        raise FlatpakPackageError('flatpak-operation-pending')


def require_application_access():
    from .apt_packages import catalog, flatpak_busy

    lock_engine()
    state, remotes = engine_state()
    if state != 'active':
        raise FlatpakPackageError('flatpak-engine-inactive')
    if flatpak_busy(catalog().data):
        raise FlatpakPackageError('flatpak-operation-pending')
    return remotes


def require_idle_applications():
    if any(item['state'] in PROTECTED for data in FlatpakPackage.objects.values_list('data', flat=True)
           for item in data.get('operations', [])):
        raise FlatpakPackageError('flatpak-operation-pending')


def remote_descriptor(name, descriptor):
    from .apt_sources import AptError, key_details, url

    origin_name(name)
    if name == REMOTE:
        raise FlatpakPackageError('flatpak-remote-reserved')
    try:
        address = url(descriptor, key=True)
        with urlopen(address, timeout=12) as response:
            url(response.geturl(), key=True)
            data = response.read(64 * 1024 + 1)
        if len(data) > 64 * 1024:
            raise ValueError
        parser = configparser.ConfigParser(interpolation=None)
        parser.read_string(data.decode('utf-8'))
        repo = parser['Flatpak Repo']
        location = url(url(repo['Url'], key=True))
        encoded_key = ''.join(repo['GPGKey'].split())
        key = base64.b64decode(encoded_key, validate=True)
        keys = key_details(key)
        if not any(item['usable'] for item in keys):
            raise ValueError
    except (AptError, URLError, OSError, UnicodeError, ValueError, KeyError,
            configparser.Error) as error:
        raise FlatpakPackageError('flatpak-remote-descriptor-invalid') from error
    return {'name': name, 'descriptor': address, 'url': location, 'keys': keys}, key


def install_remote(plan, key):
    with tempfile.NamedTemporaryFile() as public_key:
        public_key.write(key)
        public_key.flush()
        command('remote-add', '--system', '--no-authenticator-install',
                f'--gpg-import={public_key.name}', '--', plan['name'], plan['url'], mutation=True)
    row = system_remotes().get(plan['name'])
    if not row or not row['active'] or not row['signed'] or row['url'] != plan['url']:
        raise FlatpakPackageError('flatpak-remote-unconfirmed')


def system_ref(application):
    arch = command('--default-arch').strip()
    if not re.fullmatch(r'[A-Za-z0-9_]+', arch):
        raise FlatpakPackageError('flatpak-source-unavailable')
    return f'app/{application}/{arch}/{BRANCH}'


def installed(ref):
    for line in command('list', '--system', '--app', '--columns=ref,origin,version').splitlines():
        installed_ref, separator, metadata = line.partition('\t')
        if installed_ref not in {ref, ref.removeprefix('app/')}:
            continue
        origin, version_separator, version = metadata.partition('\t')
        if not (separator and version_separator and origin):
            raise FlatpakPackageError('flatpak-source-unavailable')
        commit = command('info', '--system', '--show-commit', '--', ref).strip()
        if not COMMIT.fullmatch(commit):
            raise FlatpakPackageError('flatpak-source-unavailable')
        return {'ref': ref, 'commit': commit, 'version': version.strip() or None, 'origin': origin}
    return None


def published(ref, origin=REMOTE):
    remotes = command('remotes', '--system', '--columns=name').splitlines()
    if origin not in remotes:
        raise FlatpakPackageError('flatpak-remote-unavailable')
    try:
        info = command('remote-info', '--system', origin, '--', ref)
    except FlatpakPackageError as error:
        cause = error.__cause__
        if isinstance(cause, subprocess.CalledProcessError) and (cause.stderr or '').startswith(
                f"error: No such ref '{ref}' in remote {origin}"):
            raise FlatpakPackageError('flatpak-application-not-found') from error
        raise
    fields = dict(re.findall(r'^\s*(Ref|Version|Commit):[ \t]*([^\n]+)$', info, re.MULTILINE))
    commit = fields.get('Commit', '').strip()
    if fields.get('Ref', '').strip() != ref or not COMMIT.fullmatch(commit):
        raise FlatpakPackageError('flatpak-source-unavailable')
    return {'ref': ref, 'commit': commit, 'version': fields.get('Version', '').strip() or None, 'origin': origin}


def observe(application, *, with_remote=True, origin=REMOTE, source_url=None):
    try:
        ref = system_ref(application)
    except FlatpakPackageError as error:
        return Snapshot(None, None, str(error), str(error))
    local, remote, local_error, remote_error = None, None, None, None
    try:
        local = installed(ref)
    except FlatpakPackageError as error:
        local_error = str(error)
    if with_remote:
        try:
            if origin != REMOTE:
                current = system_remotes().get(origin)
                if not current or not current['active'] or not current['signed'] or current['url'] != source_url:
                    raise FlatpakPackageError('flatpak-remote-unavailable')
            remote = published(ref, origin)
        except FlatpakPackageError as error:
            remote_error = str(error)
    return Snapshot(local, remote, local_error, remote_error)


def action_options(local, remote, local_ready, remote_ready, origin=REMOTE):
    if not local_ready or (local and local['origin'] != origin):
        return []
    if not local:
        return ['install'] if remote_ready and remote else []
    actions = ['uninstall']
    if remote_ready and remote and local['commit'] != remote['commit']:
        actions.insert(0, 'update')
    return actions


def public_row(row, *, writable=True):
    data = row.data
    local, remote = data.get('local'), data.get('remote')
    receipts = data.get('operations', [])
    origin = data.get('origin', REMOTE)
    actions = action_options(local, remote, 'local' in data and not data.get('local_error'),
                             not data.get('remote_error'), origin) if writable else []
    return {
        'application': row.application, 'name': data['name'], 'origin': origin, 'local': local, 'remote': remote,
        'metadata_revision': data.get('metadata_revision', 0),
        'checked_at': data.get('checked_at'), 'attempted_at': data.get('attempted_at'),
        'error': data.get('local_error') or data.get('remote_error'),
        'actions': [] if any(receipt['state'] in PROTECTED for receipt in receipts) else actions,
        'refresh_pending': bool(data.get('refresh_pending')), 'operations': receipts,
    }


def display_name(name):
    name = name.strip()
    if not name or len(name) > 120 or not name.isprintable():
        raise FlatpakPackageError('flatpak-name-invalid')
    return name


@transaction.atomic
def register(application, name, origin=REMOTE):
    remotes = require_application_access()
    origin_name(origin)
    application, name = application.strip(), display_name(name)
    if len(application) > 255 or not APPLICATION_ID.fullmatch(application):
        raise FlatpakPackageError('flatpak-application-invalid')
    if FlatpakPackage.objects.filter(pk=application).exists():
        raise FlatpakPackageError('flatpak-already-registered')
    metadata = {'name': name, 'origin': origin}
    if origin != REMOTE:
        remote = remotes.get(origin)
        if not remote or not remote['active'] or not remote['signed'] or not remote['url']:
            raise FlatpakPackageError('flatpak-remote-unavailable')
        metadata['source_url'] = remote['url']
    snapshot = observe(application, origin=origin, source_url=metadata.get('source_url'))
    if snapshot.remote_error or not snapshot.remote:
        raise FlatpakPackageError(snapshot.remote_error or 'flatpak-source-unavailable')
    row, created = FlatpakPackage.objects.get_or_create(
        application=application, defaults={'data': observations(metadata, snapshot)},
    )
    if not created:
        raise FlatpakPackageError('flatpak-already-registered')
    return public_row(row)


@transaction.atomic
def update_metadata(application, name, expected_revision):
    require_application_access()
    name = display_name(name)
    row = FlatpakPackage.objects.select_for_update().get(pk=application)
    data = row.data
    revision = data.get('metadata_revision', 0)
    if revision != expected_revision:
        raise FlatpakPackageError('flatpak-metadata-changed')
    if any(item['state'] in PROTECTED for item in data.get('operations', [])):
        raise FlatpakPackageError('flatpak-operation-pending')
    if name != data['name']:
        row.data = {**data, 'name': name, 'metadata_revision': revision + 1}
        row.save(update_fields=['data'])
    return public_row(row)


@transaction.atomic
def queue_refresh(application):
    require_application_access()
    row = FlatpakPackage.objects.select_for_update().get(pk=application)
    row.data = {**row.data, 'refresh_pending': True}
    row.save(update_fields=['data'])
    return {'refresh_pending': True}


def revision(item):
    return item and item['commit']


@transaction.atomic
def queue_operation(application, action, request_id, confirmed, expected_local, expected_remote):
    if action not in ACTIONS or not confirmed or not REQUEST_ID.fullmatch(request_id):
        raise FlatpakPackageError('flatpak-confirmation-required')
    require_application_access()
    row = FlatpakPackage.objects.select_for_update().get(pk=application)
    intent = {'action': action, 'local': expected_local, 'remote': expected_remote}
    operations = row.data.get('operations', [])
    for receipt in operations:
        if receipt['id'] == request_id:
            if receipt['intent'] != intent:
                raise FlatpakPackageError('flatpak-request-conflict')
            return receipt
    if any(receipt['state'] in PROTECTED for receipt in operations):
        raise FlatpakPackageError('flatpak-operation-pending')
    view = public_row(row)
    if revision(view['local']) != expected_local or (action != 'uninstall' and
            revision(view['remote']) != expected_remote):
        raise FlatpakPackageError('flatpak-state-changed')
    if action not in view['actions']:
        raise FlatpakPackageError('flatpak-action-unavailable')
    operation = {'id': request_id, 'intent': intent, 'state': 'pending',
                 'updated_at': timezone.now().isoformat(), 'history': ['pending']}
    row.data = {**row.data, 'operations': [operation, *operations]}
    row.save(update_fields=['data'])
    return operation


def observations(data, snapshot, *, with_remote=True):
    stamp = timezone.now().isoformat()
    result = {**data, 'attempted_at': stamp, 'local_error': snapshot.local_error}
    if not snapshot.local_error:
        result.update(local=snapshot.local, checked_at=stamp)
    if with_remote:
        result.update(remote_error=snapshot.remote_error, refresh_pending=False)
        if not snapshot.remote_error:
            result.update(remote=snapshot.remote)
    return result


@transaction.atomic
def store_result(application, *, snapshot=None, operation=None, with_remote=True):
    row = FlatpakPackage.objects.select_for_update().get(pk=application)
    data = row.data
    if snapshot is not None:
        data = observations(data, snapshot, with_remote=with_remote)
    if operation is not None:
        for index, entry in enumerate(data['operations']):
            if entry['id'] == operation['id']:
                history = entry['history']
                if history[-1] != operation['state']:
                    history = [*history, operation['state']]
                data['operations'][index] = {**operation, 'history': history}
                break
    row.data = data
    row.save(update_fields=['data'])


def reached(action, snapshot, commit, origin=REMOTE):
    local = snapshot.local
    if snapshot.local_error:
        return False
    if action == 'uninstall':
        return local is None
    return bool(local and local['origin'] == origin and local['commit'] == commit)


def apply(action, ref, commit, origin=REMOTE):
    flags = ['--system', '--noninteractive']
    if action == 'install':
        command('install', *flags, origin, '--', ref, mutation=True)
    elif action == 'update':
        command('update', *flags, f'--commit={commit}', '--', ref, mutation=True)
    else:
        command('uninstall', *flags, '--no-related', '--', ref, mutation=True)


def perform(row, operation):
    application = row.application
    intent = operation['intent']
    action = intent['action']
    with_remote = action != 'uninstall'
    origin = row.data.get('origin', REMOTE)
    before = observe(application, with_remote=with_remote, origin=origin, source_url=row.data.get('source_url'))
    state, error = 'completed', None
    if before.error:
        state, error = 'failed', before.error
    elif reached(action, before, intent['remote'], origin):
        pass
    elif (revision(before.local) != intent['local'] or
          (with_remote and revision(before.remote) != intent['remote'])):
        state, error = 'failed', 'flatpak-state-changed'
    elif action not in action_options(before.local, before.remote, True, with_remote, origin):
        state, error = 'failed', 'flatpak-action-unavailable'
    else:
        target = before.remote if with_remote else before.local
        store_result(application, operation={**operation, 'state': 'running',
                                             'updated_at': timezone.now().isoformat()})
        try:
            apply(action, target['ref'], intent['remote'], origin)
        except FlatpakOperationUnknown as failure:
            state, error = 'unknown', str(failure)
        except FlatpakPackageError as failure:
            state, error = 'failed', str(failure)
        after = observe(application, with_remote=False)
        before = Snapshot(after.local, before.remote, after.local_error, before.remote_error)
        if state == 'completed' and not reached(action, before, intent['remote'], origin):
            state, error = 'unknown', 'flatpak-operation-unconfirmed'
    store_result(application, snapshot=before, with_remote=with_remote,
                 operation={**operation, 'state': state, 'error': error,
                            'updated_at': timezone.now().isoformat()})


def run_catalog(*, refresh_all=False):
    from .apt_packages import catalog, flatpak_busy

    if engine_state()[0] != 'active' or flatpak_busy(catalog().data):
        return False if refresh_all else None
    cutoff = (timezone.now() - timedelta(minutes=5)).isoformat()
    rows = list(FlatpakPackage.objects.order_by('application'))
    if refresh_all and any(row.data.get('operations', [{}])[0].get('state') in ('running', 'pending')
                           for row in rows if row.data.get('operations')):
        refresh_all = False
    success = True
    for row in rows:
        latest = next(iter(row.data.get('operations', [])), None)
        if latest and latest['state'] == 'pending':
            perform(row, latest)
        elif latest and latest['state'] == 'running':
            store_result(row.application, operation={**latest, 'state': 'unknown',
                         'error': 'flatpak-operation-unconfirmed', 'updated_at': timezone.now().isoformat()})
        elif refresh_all or row.data.get('refresh_pending') or (row.data.get('attempted_at') or '') < cutoff:
            origin = row.data.get('origin', REMOTE)
            snapshot = observe(row.application, origin=origin, source_url=row.data.get('source_url'))
            verified = None
            if latest and latest['state'] == 'unknown':
                intent = latest['intent']
                if reached(intent['action'], snapshot, intent['remote'], origin):
                    verified = {**latest, 'state': 'completed', 'error': None,
                                'updated_at': timezone.now().isoformat()}
            store_result(row.application, snapshot=snapshot, operation=verified)
            success = success and not snapshot.error
    return success if refresh_all else None


def cycle(*, refresh_all=False):
    close_old_connections()
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_try_advisory_lock(%s)', [WORKER_LOCK])
            acquired, = cursor.fetchone()
            if not acquired:
                return
            try:
                return run_catalog(refresh_all=refresh_all)
            finally:
                cursor.execute('SELECT pg_advisory_unlock(%s)', [WORKER_LOCK])
    finally:
        close_old_connections()
