"""Vérification et copie privée des charges utiles publiques du paquet CAB."""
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
FRONTEND_PREFIX = 'frontend/'
FRONTEND_FILES = ('index.html', 'package.json', 'package-lock.json', 'tsconfig.json')
MAX_PREVIEW = 8 * 1024 * 1024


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


def tree_files(root, *, trusted):
    validate_path(root, trusted=trusted, directory=True)
    files = {}
    for path in sorted(root.rglob('*')):
        if path.is_dir():
            validate_path(path, trusted=trusted, directory=True)
        else:
            files[path.relative_to(root).as_posix()] = digest(path, trusted=trusted)
    return files


def frontend_files(root):
    validate_path(root, trusted=False, directory=True)
    files = {name: digest(root / name, trusted=False) for name in FRONTEND_FILES}
    files.update({'src/' + name: value for name, value in tree_files(root / 'src', trusted=False).items()})
    return files


def copy_frontend(source, target):
    before = frontend_files(source)
    dependencies = source / 'node_modules'
    validate_path(dependencies, trusted=False, directory=True)
    target.mkdir()
    for relative in before:
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / relative, destination, follow_symlinks=False)
    if frontend_files(target) != before or frontend_files(source) != before:
        raise FileRefused('ted-package-frontend-source-changed')
    (target / 'node_modules').symlink_to(dependencies, target_is_directory=True)
    return before


def web_digest(root):
    files = tree_files(root, trusted=False)
    if 'index.html' not in files:
        raise FileRefused('ted-package-web-build-invalid')
    return payload_digest(files)


def observe_installed(root=ROOT, *, verify_web=False):
    validate_path(root, trusted=True, directory=True)
    marker = root / MARKER
    validate_path(marker, trusted=True)
    try:
        with os.fdopen(os.open(marker, os.O_RDONLY | os.O_NOFOLLOW), 'rb') as stream:
            raw = stream.read(262145)
        if len(raw) > 262144:
            raise ValueError('manifest-length')
        manifest = json.loads(raw)
        version = manifest['version']
        declarations = manifest['payload_sha256']
        expected = declarations['python']
        web = declarations.get('web')
        if (not re.fullmatch(r'[0-9]+(?:\.[0-9]+)+', version)
                or not re.fullmatch(r'[a-f0-9]{64}', expected)
                or verify_web and (not isinstance(web, str) or not re.fullmatch(r'[a-f0-9]{64}', web))):
            raise ValueError('manifest-fields')
    except (ValueError, KeyError, TypeError) as error:
        raise FileRefused('ted-version-invalid') from error
    files = python_files(root, trusted=True)
    proof = {'version': version, 'marker_digest': hashlib.sha256(raw).hexdigest(),
             'payload_digest': expected, 'files': files, 'web_digest': web}
    if verify_web:
        served = tree_files(root / 'web', trusted=True)
        proof['observed_web'] = payload_digest(served) if 'index.html' in served else None
    return proof


def require_installed_payload(proof):
    if not proof['files'] or payload_digest(proof['files']) != proof['payload_digest']:
        raise FileRefused('ted-package-payload-divergent')
    if 'observed_web' in proof and proof['observed_web'] != proof['web_digest']:
        raise FileRefused('ted-package-web-payload-divergent')
    return proof


def installed(root=ROOT, *, verify_web=False):
    return require_installed_payload(observe_installed(root, verify_web=verify_web))


def reported_payload_matches(proof, record):
    if (record.get('state') != 'REPORTED' or record.get('version') != proof['version']
            or record.get('marker_digest') != proof['marker_digest']):
        return False
    if record.get('root') == str(ROOT / 'web'):
        if (record.get('web_baseline') != proof['web_digest']
                or record.get('web_active') != proof['observed_web']):
            return False
    elif (record.get('root') != str(ROOT) or record.get('active_package') is not True
          or proof['observed_web'] != proof['web_digest']):
        return False
    baseline = dict(proof['files'])
    for source, item in record['files'].items():
        if not source.startswith(SOURCE_PREFIX):
            continue
        relative = source.removeprefix('src/')
        if baseline.get(relative) != item['current']:
            return False
        if item['baseline'] is None:
            baseline.pop(relative, None)
        else:
            baseline[relative] = item['baseline']
    return bool(baseline) and payload_digest(baseline) == proof['payload_digest']


def worker(packet):
    operation = packet['operation']
    if operation in ('installed', 'prepare'):
        observed = installed()
        if packet.get('frontend'):
            live = tree_files(ROOT / 'web', trusted=True)
            if not live or payload_digest(live) != observed['web_digest']:
                raise FileRefused('ted-package-web-payload-divergent')
        if operation == 'installed':
            return observed
    target = Path(packet['directory'])
    if target.name != CANDIDATE or not target.is_relative_to('/tmp/cab'):
        raise FileRefused('ted-package-workshop-invalid')
    validate_path(target.parent, trusted=False, directory=True)
    if operation == 'prepare':
        if observed['marker_digest'] != packet['marker_digest']:
            raise FileRefused('ted-package-base-changed')
        if os.path.lexists(target):
            raise FileRefused('ted-package-workshop-occupied')
        with tempfile.TemporaryDirectory(prefix='.ted-package-', dir=target.parent) as scratch:
            candidate = Path(scratch) / CANDIDATE
            candidate.mkdir(mode=0o700)
            shutil.copytree(ROOT / 'python', candidate / 'python', symlinks=True,
                            copy_function=shutil.copyfile, ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copyfile(ROOT / MARKER, candidate / MARKER, follow_symlinks=False)
            frontend = None
            if packet.get('frontend'):
                source = Path(packet['source_root']) / 'frontend'
                frontend = copy_frontend(source, candidate / 'frontend')
            verify_candidate(candidate, observed, {}, frontend)
            candidate.rename(target)
        return {'verified': True, 'payload_digest': observed['payload_digest'], 'frontend_files': frontend}
    elif operation == 'verify':
        verify_candidate(target, packet, packet['overrides'], packet.get('frontend_files'),
                         packet.get('build_digest'), baselines=packet['baselines'])
    elif operation == 'adopt-web':
        return adopt_web(target, packet)
    elif operation == 'preview':
        if digest(target / MARKER, trusted=False) != packet['marker_digest']:
            raise FileRefused('ted-package-candidate-divergent')
        return read_preview(target, packet['request_id'], packet.get('preview_digest'),
                            packet.get('content', False))
    else:
        raise FileRefused('ted-package-operation-invalid')
    return {'verified': True, 'payload_digest': packet['payload_digest']}


def verify_candidate(target, reference, overrides, frontend=None, build=None, *, baselines=None):
    validate_path(target, trusted=False, directory=True)
    allowed = {'python', MARKER}
    if frontend is not None:
        allowed.add('frontend')
        if (target / 'web').exists():
            allowed.add('web')
    if ({item.name for item in target.iterdir()} != allowed
            or digest(target / MARKER, trusted=False) != reference['marker_digest']):
        raise FileRefused('ted-package-candidate-divergent')
    observed = python_files(target, trusted=False)
    if baselines is None:
        baseline = reference['files']
        valid = set(overrides) <= baseline.keys() and observed == {**baseline, **overrides}
    else:
        # Le dossier TED atteste le payload initial et les deux états des fichiers éditables.
        valid = (overrides.keys() == baselines.keys()
                 and all(observed.get(name) == value for name, value in overrides.items())
                 and payload_digest({**observed, **baselines}) == reference['payload_digest'])
    if not valid:
        raise FileRefused('ted-package-candidate-divergent')
    if frontend is not None and frontend_files(target / 'frontend') != frontend:
        raise FileRefused('ted-package-frontend-candidate-divergent')
    if build is not None and web_digest(target / 'web') != build:
        raise FileRefused('ted-package-web-build-divergent')


def adopt_web(target, packet):
    verify_candidate(target, packet, packet['overrides'], packet['frontend_files'],
                     baselines=packet['baselines'])
    identifier = packet['build_id']
    if not isinstance(identifier, str) or not re.fullmatch(r'[0-9a-f]{32}', identifier):
        raise FileRefused('ted-package-web-build-invalid')
    source = target.parent / ('.ted-build-' + identifier)
    current = web_digest(source)
    if packet.get('baseline') and current != packet['installed_web_digest']:
        raise FileRefused('ted-package-web-source-divergent')
    destination = target / 'web'
    with tempfile.TemporaryDirectory(prefix='.ted-previous-web-', dir=target.parent) as scratch:
        previous = Path(scratch) / 'web'
        if destination.exists():
            destination.rename(previous)
        try:
            source.rename(destination)
        except OSError:
            if previous.exists():
                previous.rename(destination)
            raise
    return {'web_digest': current}


def read_preview(target, request_id, expected, include_content):
    import base64
    if not isinstance(request_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,199}', request_id):
        raise FileRefused('ted-preview-invalid')
    path = target.parent / ('ted-preview-' + request_id + '.png')
    validate_path(path, trusted=False)
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_PREVIEW:
            raise FileRefused('ted-preview-invalid')
        raw = stream.read(MAX_PREVIEW + 1)
    if not raw.startswith(b'\x89PNG\r\n\x1a\n') or len(raw) != info.st_size:
        raise FileRefused('ted-preview-invalid')
    observed = hashlib.sha256(raw).hexdigest()
    if expected is not None and observed != expected:
        raise FileRefused('ted-preview-changed')
    result = {'sha256': observed, 'modified': info.st_mtime}
    if include_content:
        result['content'] = base64.b64encode(raw).decode('ascii')
    return result
