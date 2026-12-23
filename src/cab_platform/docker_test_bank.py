"""Qualification bornée sur un moteur Docker dédié déclaré par l’administrateur."""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import time


COMMAND = 'cab-docker-qualify'
CONFIG = Path('/etc/cab/docker-test-banks.json')
IDENTIFIER = re.compile(r'[a-z0-9][a-z0-9_.-]{0,62}')
ENV_NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]{0,127}')
BROWSERS = {'chromium', 'firefox'}
HEADER_NAME = re.compile(r'[A-Za-z0-9-]{1,63}')


class QualificationError(ValueError):
    pass


def requested(argv):
    return bool(argv and argv[0] == COMMAND)


def bench_id(resource):
    prefix, _, name = resource.partition(':')
    if prefix != 'docker' or not IDENTIFIER.fullmatch(name):
        raise QualificationError('docker-bank-resource-invalid')
    return name


def unique_fields(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError('duplicate configuration field')
        data[key] = value
    return data


def recipe(argv):
    try:
        if len(argv) != 2:
            raise ValueError
        data = json.loads(argv[1], object_pairs_hook=unique_fields)
        if set(data) - {'bank', 'files', 'dockerfile', 'build_args', 'port', 'path', 'json_field', 'browsers'}:
            raise ValueError
        if not isinstance(data['bank'], str) or not IDENTIFIER.fullmatch(data['bank']):
            raise ValueError
        files = data['files']
        if (not isinstance(files, list) or not 1 <= len(files) <= 128
                or not all(isinstance(item, str) and item for item in files)
                or len(set(files)) != len(files) or data['dockerfile'] not in files):
            raise ValueError
        build_args = data.get('build_args', {})
        if (not isinstance(build_args, dict) or len(build_args) > 32
                or not all(ENV_NAME.fullmatch(k) and isinstance(v, str)
                           and len(v) <= 512 and all(c.isprintable() for c in v)
                           for k, v in build_args.items())):
            raise ValueError
        port, path = data['port'], data['path']
        if (type(port) is not int or not 1 <= port <= 65535 or not isinstance(path, str)
                or not re.fullmatch(r'/[A-Za-z0-9._~/?&=%+:-]{0,1023}', path)
                or path.startswith('//')):
            raise ValueError
        if 'json_field' in data and not re.fullmatch(r'[A-Za-z0-9_.-]{1,63}', data['json_field']):
            raise ValueError
        browsers = data.get('browsers', [])
        if (not isinstance(browsers, list) or not all(isinstance(item, str) and item in BROWSERS for item in browsers)
                or len(set(browsers)) != len(browsers)):
            raise ValueError
        return {**data, 'build_args': build_args}
    except (ValueError, KeyError, TypeError):
        raise QualificationError('docker-bank-recipe-invalid') from None


def browser_resources(argv, resource):
    bank = bench_id(resource)
    return ['browser:' + bank + '/' + name for name in sorted(recipe(argv).get('browsers', []))]


def browser_proof(result, check, label):
    browsers = sorted(check.get('browsers', []))
    if not browsers:
        return None
    proof = result.get('browser_cleanup')
    expected = {'browsers': browsers, 'cleanup': label, 'verification': label}
    if result.get('dockerClean') is True and proof == expected:
        return proof
    if result.get('dockerClean') is True and result['status'] == 'FAILED_TO_START':
        return {'browsers': browsers, 'no_effect': True}
    raise QualificationError('docker-browser-cleanup-unverified')


def read_protected(path):
    if not path.is_absolute() or path.resolve() != path:
        raise QualificationError('docker-bank-config-unsafe')
    # Le dernier composant ne doit pas pouvoir être remplacé par le codeur.
    for parent in path.parents:
        info = parent.stat()
        if info.st_uid != 0 or info.st_mode & 0o022:
            raise QualificationError('docker-bank-config-unsafe')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0
                or info.st_mode & 0o022 or info.st_nlink != 1 or info.st_size > 65536):
            raise QualificationError('docker-bank-config-unsafe')
        return stream.read(65537)


def target(name, *, config=CONFIG):
    if not isinstance(name, str) or not IDENTIFIER.fullmatch(name):
        raise QualificationError('docker-bank-resource-invalid')
    try:
        profiles = json.loads(read_protected(config), object_pairs_hook=unique_fields)
        bank = profiles[name]
        if set(bank) != {'socket', 'engine_id', 'platform', 'mode', 'auth_headers_file'}:
            raise ValueError
        socket_path = Path(bank['socket'])
        if (not socket_path.is_absolute()
                or not re.fullmatch(r'/[A-Za-z0-9/_.-]+', str(socket_path))
                or not re.fullmatch(r'[A-Za-z0-9:_-]{12,128}', bank['engine_id'])
                or not re.fullmatch(r'linux/[a-z0-9]+(?:/[a-z0-9]+)?', bank['platform'])
                or bank['mode'] not in ('rootless', 'isolated', 'shared')):
            raise ValueError
        if sum(item.get('engine_id') == bank['engine_id'] for item in profiles.values()) != 1:
            raise ValueError
    except QualificationError:
        raise
    except (FileNotFoundError, KeyError):
        raise QualificationError('docker-bank-not-configured') from None
    except (OSError, ValueError, TypeError, AttributeError):
        raise QualificationError('docker-bank-config-invalid') from None
    return {**bank, 'socket': str(socket_path.resolve())}


@contextmanager
def engine_reservation(endpoint, directory, *, attempt=None):
    """Sérialise les mutateurs CAB et protège une qualification sans reçu certain."""
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_mode & 0o077 or directory.resolve() != directory):
        raise QualificationError('docker-bank-lock-directory-unsafe')
    key = hashlib.sha256(os.fsencode(Path(endpoint).resolve())).hexdigest()
    fd = os.open(directory / key, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                or info.st_mode & 0o077 or info.st_nlink != 1):
            raise QualificationError('docker-bank-lock-unsafe')
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise QualificationError('docker-bank-engine-busy') from None
        if os.read(fd, 1):
            raise QualificationError('docker-bank-engine-effect-unresolved')
        if attempt:
            os.write(fd, attempt.encode('ascii') + b'\n')
            os.fsync(fd)

        def finish():
            if attempt:
                os.ftruncate(fd, 0)
                os.fsync(fd)

        yield finish
    finally:
        os.close(fd)


def auth_headers(bank):
    try:
        headers = json.loads(read_protected(Path(bank['auth_headers_file'])),
                             object_pairs_hook=unique_fields)
        if (not isinstance(headers, dict) or not 1 <= len(headers) <= 12
                or len({key.lower() for key in headers}) != len(headers)
                or any(not HEADER_NAME.fullmatch(key) or key.lower() in {
                    'host', 'connection', 'content-length', 'transfer-encoding',
                } or not isinstance(value, str) or not 1 <= len(value) <= 4096
                    or not value.isascii() or not value.isprintable()
                    for key, value in headers.items())):
            raise ValueError
        return headers
    except (OSError, ValueError, KeyError, TypeError):
        raise QualificationError('docker-bank-probe-auth-unavailable') from None


class Docker:
    def __init__(self, name, bank, work, client_home):
        self.name = name
        self.bank = bank
        self.work = work
        self.socket = Path(bank['socket'])
        self.socket_identity = self.identity()
        self.environment = {
            'PATH': '/usr/bin:/bin', 'HOME': str(client_home), 'LANG': 'C.UTF-8',
            'DOCKER_CONFIG': str(client_home),
        }

    def identity(self):
        try:
            info = self.socket.lstat()
            if not stat.S_ISSOCK(info.st_mode) or (self.bank['mode'] == 'rootless' and info.st_uid == 0):
                raise QualificationError('docker-bank-socket-unsafe')
            return info.st_dev, info.st_ino
        except OSError:
            raise QualificationError('docker-bank-socket-unavailable') from None

    def call(self, args, timeout, failure, *, stdout=False):
        if self.identity() != self.socket_identity:
            raise QualificationError('docker-bank-socket-changed')
        try:
            process = subprocess.Popen(
                ['/usr/bin/docker', '--host', 'unix://' + str(self.socket), *args],
                cwd=self.work, env=self.environment, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE if stdout else subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, start_new_session=True,
            )
        except OSError:
            raise QualificationError(failure) from None
        with process:
            try:
                output, _ = process.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.communicate()
                raise QualificationError('docker-bank-command-unconfirmed') from None
            if process.returncode:
                raise QualificationError(failure)
            return output

    def verify(self, timeout):
        raw = self.call(['info', '--format', '{{json .}}'], timeout,
                        'docker-bank-engine-unavailable', stdout=True)
        try:
            info = json.loads(raw)
            if info['ID'] != self.bank['engine_id']:
                raise ValueError
            if self.bank['mode'] != 'shared' and 'cab.test-bank=' + self.name not in info['Labels']:
                raise ValueError
            if self.bank['mode'] == 'rootless' and not any(
                'name=rootless' in option.split(',') for option in info['SecurityOptions']
            ):
                raise ValueError
        except (ValueError, TypeError, KeyError):
            raise QualificationError('docker-bank-engine-divergent') from None


def probe(docker, label, check, headers, remaining):
    raw = docker.call(['port', label, str(check['port']) + '/tcp'], remaining(),
                      'docker-bank-port-unavailable', stdout=True)
    match = re.fullmatch(rb'127\.0\.0\.1:(\d{1,5})\s*', raw)
    if not match or not 1 <= int(match[1]) <= 65535:
        raise QualificationError('docker-bank-port-divergent')
    while True:
        connection = http.client.HTTPConnection('127.0.0.1', int(match[1]),
                                                 timeout=min(2, remaining()))
        try:
            connection.request('GET', check['path'], headers=headers)
            with connection.getresponse() as response:
                if 200 <= response.status < 300:
                    if 'json_field' in check:
                        body = response.read(65537)
                        try:
                            content = json.loads(body) if len(body) <= 65536 else None
                        except ValueError:
                            content = None
                        if not isinstance(content, dict) or check['json_field'] not in content:
                            raise QualificationError('docker-bank-probe-response-invalid')
                    return
                if response.status in (401, 403):
                    raise QualificationError('docker-bank-probe-unauthorized')
        except (OSError, http.client.HTTPException):
            pass
        finally:
            connection.close()
        time.sleep(min(0.25, remaining()))


def cleanup(docker, label, builder_attempted):
    # Le nom et le tag sont la dérivation de l’identité stable de la tentative.
    docker.verify(5)
    if builder_attempted:
        existing = docker.call(['buildx', 'ls', '--format', '{{.Name}}'], 10,
                               'docker-bank-cleanup-unverified', stdout=True)
        if label.encode() in existing.splitlines():
            docker.call(['buildx', 'rm', '--force', label], 20, 'docker-bank-cleanup-failed')
        existing = docker.call(['buildx', 'ls', '--format', '{{.Name}}'], 10,
                               'docker-bank-cleanup-unverified', stdout=True)
        if label.encode() in existing.splitlines():
            raise QualificationError('docker-bank-cleanup-unverified')
    for kind in ('container', 'image'):
        filters = ['--filter', ('name=^/' if kind == 'container' else 'reference=') + label]
        command = [kind, 'ls', '-aq', *filters]
        if docker.call(command, 5, 'docker-bank-cleanup-unverified', stdout=True).strip():
            remove = [kind, 'rm', '-f']
            if kind == 'container':
                remove.append('-v')
            docker.call([*remove, label], 20, 'docker-bank-cleanup-failed')
        if docker.call(command, 5, 'docker-bank-cleanup-unverified', stdout=True).strip():
            raise QualificationError('docker-bank-cleanup-unverified')


def verify_browser_cleanup(docker, label):
    docker.verify(5)
    sources = (
        ['buildx', 'ls', '--format', '{{.Name}}'],
        ['container', 'ls', '-aq', '--filter', 'name=^/' + label + '$'],
        ['image', 'ls', '-aq', '--filter', 'reference=' + label],
    )
    for index, command in enumerate(sources):
        observed = docker.call(command, 5, 'docker-browser-cleanup-unverified', stdout=True)
        present = label.encode() in observed.splitlines() if index == 0 else bool(observed.strip())
        if present:
            raise QualificationError('docker-browser-cleanup-unverified')


def qualify(name, attempt, argv, work, timeout_ms, client_home, lock_directory, *, allow_isolated=False):
    try:
        check = recipe(argv)
        bank = target(name)
        if bank['mode'] == 'isolated' and not allow_isolated:
            raise QualificationError('docker-bank-mode-unavailable')
        headers = auth_headers(bank)
        docker = Docker(name, bank, work, client_home)
        with engine_reservation(bank['socket'], lock_directory, attempt=attempt) as finish:
            try:
                docker.verify(5)
            except QualificationError:
                finish()
                raise
            result = execute(docker, label='cab-qual-' + attempt, check=check, headers=headers,
                             platform=bank['platform'], timeout_ms=timeout_ms)
            if result.get('dockerClean') is True:
                finish()
            return result
    except QualificationError as error:
        return {'status': 'FAILED_TO_START', 'exitCode': None,
                'errorCode': str(error), 'dockerClean': True}


def execute(docker, *, label, check, headers, platform, timeout_ms):
    deadline = time.monotonic() + timeout_ms / 1000

    def remaining():
        value = deadline - time.monotonic()
        if value <= 0:
            raise QualificationError('docker-bank-test-timeout')
        return value

    exit_code, error_code, builder_attempted = 0, None, False
    try:
        flags = [value for k, v in sorted(check['build_args'].items())
                 for value in ('--build-arg', f'{k}={v}')]
        builder_attempted = True
        docker.call(['buildx', 'create', '--name', label, '--driver', 'docker-container',
                     'unix://' + str(docker.socket)],
                    remaining(), 'docker-bank-builder-create-failed')
        docker.call(['buildx', 'build', '--builder', label, '--load',
                     '--platform', platform, '--tag', label,
                     '--file', check['dockerfile'], *flags, '.'],
                    remaining(), 'docker-bank-build-failed')
        docker.call(['container', 'create', '--name', label,
                     '--publish', f"127.0.0.1::{check['port']}", label],
                    remaining(), 'docker-bank-create-failed')
        docker.call(['container', 'start', label], remaining(), 'docker-bank-start-failed')
        probe(docker, label, check, headers, remaining)
    except QualificationError as error:
        exit_code, error_code = 1, str(error)
    try:
        cleanup(docker, label, builder_attempted)
        browsers = sorted(check.get('browsers', []))
        if browsers:
            verify_browser_cleanup(docker, label)
    except QualificationError as error:
        return {'status': 'UNKNOWN', 'exitCode': exit_code, 'errorCode': str(error),
                'controlErrorCode': error_code, 'dockerClean': False}
    if error_code == 'docker-bank-command-unconfirmed':
        return {'status': 'UNKNOWN', 'exitCode': exit_code,
                'errorCode': error_code, 'dockerClean': False}
    result = {'status': 'COMPLETED', 'exitCode': exit_code, 'errorCode': error_code,
              'dockerClean': True, 'platform': platform}
    if browsers:
        result['browser_cleanup'] = {'browsers': browsers, 'cleanup': label, 'verification': label}
    return result
