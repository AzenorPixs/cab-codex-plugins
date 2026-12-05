"""Vérification et copie privée du runtime Python public du paquet CAB."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

from .reservation_file_view import FileRefused


ROOT = Path('/usr/lib/cab')
OWNER_UID = 0
MARKER = 'runtime-manifest.json'
PROFILE = 'cab-package'
CANDIDATE = 'ted-package'
SOURCE_PREFIX = 'src/cab_platform/'
PAYLOAD_PREFIX = 'python/cab_platform/'


def validate_path(path, *, trusted, directory=False):
    info = path.lstat()
    valid_type = stat.S_ISDIR(info.st_mode) if directory else (
        stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    )
    if not valid_type or path.resolve() != path or trusted and (info.st_uid != OWNER_UID or info.st_mode & 0o022):
        raise FileRefused('ted-package-path-unsafe')


def digest(path, *, trusted):
    validate_path(path, trusted=trusted)
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        before = os.fstat(stream.fileno())
        if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                or trusted and (before.st_uid != OWNER_UID or before.st_mode & 0o022)):
            raise FileRefused('ted-package-path-unsafe')
        value = hashlib.file_digest(stream, 'sha256').hexdigest()
        after = os.fstat(stream.fileno())
        if (before.st_size, before.st_ctime_ns) != (after.st_size, after.st_ctime_ns):
            raise FileRefused('ted-package-file-changed')
        return value


def python_files(root, *, trusted):
    validate_path(root, trusted=trusted, directory=True)
    python = root / 'python'
    validate_path(python, trusted=trusted, directory=True)
    files = {}
    def unreadable(error):
        raise error

    for folder, directories, names in os.walk(python, onerror=unreadable):
        if trusted and '__pycache__' in directories:
            directories.remove('__pycache__')
        for name in directories:
            path = Path(folder) / name
            validate_path(path, trusted=trusted, directory=True)
            if not trusted and name == '__pycache__':
                raise FileRefused('ted-package-candidate-divergent')
        for name in names:
            path = Path(folder) / name
            files[path.relative_to(python).as_posix()] = digest(path, trusted=trusted)
    return files


def payload_digest(files):
    canonical = json.dumps(files, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(canonical).hexdigest()


def installed():
    validate_path(ROOT, trusted=True, directory=True)
    marker = ROOT / MARKER
    validate_path(marker, trusted=True)
    try:
        with os.fdopen(os.open(marker, os.O_RDONLY | os.O_NOFOLLOW), 'rb') as stream:
            raw = stream.read(262145)
        if len(raw) > 262144:
            raise ValueError('manifest-length')
        manifest = json.loads(raw)
        version = manifest['version']
        expected = manifest['payload_sha256']['python']
        if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)+', version) or not re.fullmatch(r'[a-f0-9]{64}', expected):
            raise ValueError('manifest-fields')
    except (ValueError, KeyError, TypeError) as error:
        raise FileRefused('ted-version-invalid') from error
    files = python_files(ROOT, trusted=True)
    if not files or payload_digest(files) != expected:
        raise FileRefused('ted-package-payload-divergent')
    return {'version': version, 'marker_digest': hashlib.sha256(raw).hexdigest(),
            'payload_digest': expected, 'files': files}


def worker(packet):
    observed = installed()
    operation = packet['operation']
    if operation == 'installed':
        return observed
    target = Path(packet['directory'])
    if target.name != CANDIDATE or not target.is_relative_to('/tmp/cab'):
        raise FileRefused('ted-package-workshop-invalid')
    validate_path(target.parent, trusted=False, directory=True)
    if observed['marker_digest'] != packet['marker_digest']:
        raise FileRefused('ted-package-base-changed')
    if operation == 'prepare':
        if os.path.lexists(target):
            raise FileRefused('ted-package-workshop-occupied')
        with tempfile.TemporaryDirectory(prefix='.ted-package-', dir=target.parent) as scratch:
            candidate = Path(scratch) / CANDIDATE
            candidate.mkdir(mode=0o700)
            shutil.copytree(ROOT / 'python', candidate / 'python', symlinks=True,
                            copy_function=shutil.copyfile, ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copyfile(ROOT / MARKER, candidate / MARKER, follow_symlinks=False)
            verify_candidate(candidate, observed, {})
            candidate.rename(target)
    elif operation == 'verify':
        verify_candidate(target, observed, packet['overrides'])
    else:
        raise FileRefused('ted-package-operation-invalid')
    return {'verified': True, 'payload_digest': observed['payload_digest']}


def verify_candidate(target, installed_snapshot, overrides):
    baseline = installed_snapshot['files']
    validate_path(target, trusted=False, directory=True)
    if ({item.name for item in target.iterdir()} != {'python', MARKER}
            or not set(overrides) <= baseline.keys()
            or python_files(target, trusted=False) != {**baseline, **overrides}
            or digest(target / MARKER, trusted=False) != installed_snapshot['marker_digest']):
        raise FileRefused('ted-package-candidate-divergent')
