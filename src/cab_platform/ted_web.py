"""Contrat des répertoires Web générés servis sur l’hôte."""

from hashlib import file_digest
import os
from pathlib import Path
import shutil
import stat

from .package_install import swap_web
from .paths import atomic_json, read_json
from .ted_package import payload_digest
from .transports.sandbox import SECRET


PROFILE = 'active-web'
ADAPTERS = Path('/etc/cab/ted-web.d')
MAX_FILES = 16384
MAX_BYTES = 512 * 1024 * 1024


class WebDeploymentError(ValueError):
    """Le déploiement ne satisfait pas le contrat Web actif."""


def trusted(path: Path, *, directory: bool = True):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (path.resolve() != path or not kind(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_mode & 0o022 or not directory and info.st_nlink != 1):
        raise WebDeploymentError('ted-web-host-path-untrusted')
    return info


def adapter(project_id: str) -> dict:
    """Charge une définition installée par l’administrateur de l’hôte."""
    from . import ted_live_evidence

    if len(project_id) != 64 or not ted_live_evidence.DIGEST.fullmatch(project_id):
        raise WebDeploymentError('ted-web-adapter-invalid')
    definition = ADAPTERS / (project_id + '.json')
    try:
        trusted(ADAPTERS)
        trusted(definition, directory=False)
        data = read_json(definition)
    except FileNotFoundError as error:
        raise WebDeploymentError('ted-web-adapter-unavailable') from error
    return validate_adapter(data)


def validate_adapter(data: dict) -> dict:
    from . import ted_live_evidence

    if (
        not isinstance(data, dict)
        or set(data) != {'root', 'version_file', 'source_dir', 'inputs', 'argv', 'consumer', 'routes', 'dependencies'}
        or not all(isinstance(data[key], str) for key in ('root', 'version_file', 'source_dir'))
        or not isinstance(data['consumer'], dict)
        or set(data['consumer']) != {'name', 'origin', 'witness_path'}
        or not all(isinstance(item, str) for item in data['consumer'].values())
        or not isinstance(data['routes'], dict) or not 1 <= len(data['routes']) <= 16
        or not isinstance(data['argv'], list) or not 1 <= len(data['argv']) <= 128
        or not all(isinstance(arg, str) and arg and '\0' not in arg for arg in data['argv'])
        or '{output}' not in data['argv']
        or not isinstance(data['inputs'], list) or not 1 <= len(data['inputs']) <= 64
        or not all(isinstance(item, str) for item in data['inputs'])
        or not isinstance(data['dependencies'], dict) or len(data['dependencies']) > 16
        or not all(isinstance(key, str) and Path(key).name == key and not key.startswith('.')
                   and isinstance(value, str) for key, value in data['dependencies'].items())
    ):
        raise WebDeploymentError('ted-web-adapter-invalid')
    root = Path(data['root'])
    if not root.is_absolute() or len(root.parts) < 3:
        raise WebDeploymentError('ted-web-adapter-root-invalid')
    for parent in root.parents:
        trusted(parent)
    trusted(root)
    ted_live_evidence.local_origin(data['consumer']['origin'])
    witness = ted_live_evidence.absolute_route(data['consumer']['witness_path'])
    for route, relative in data['routes'].items():
        if ted_live_evidence.absolute_route(route) == witness or not isinstance(relative, str):
            raise WebDeploymentError('ted-web-adapter-route-invalid')
        path = Path(relative)
        if path.is_absolute() or '..' in path.parts or path.as_posix() != relative or relative == '.':
            raise WebDeploymentError('ted-web-adapter-route-invalid')
    return data


def inventory(root: Path, *, owner: int, output: Path | None = None, protected: bool = False) -> dict[str, str]:
    """Lit les fichiers réguliers via leurs descripteurs sans suivre de lien."""
    if root.resolve() != root or root.lstat().st_uid != owner or not stat.S_ISDIR(root.lstat().st_mode):
        raise WebDeploymentError('ted-web-build-tree-unsafe')
    files = {}
    total = 0

    def unreadable(error):
        raise error

    for folder, directories, names, descriptor in os.fwalk(root, onerror=unreadable):
        if protected and os.fstat(descriptor).st_mode & 0o022:
            raise WebDeploymentError('ted-web-host-path-untrusted')
        for name in directories:
            info = os.stat(name, dir_fd=descriptor, follow_symlinks=False)
            if info.st_uid != owner or not stat.S_ISDIR(info.st_mode) or name.startswith('.') or SECRET.search(name):
                raise WebDeploymentError('ted-web-build-tree-unsafe')
        for name in names:
            relative = (Path(folder) / name).relative_to(root)
            if name.startswith('.') or SECRET.search(name):
                raise WebDeploymentError('ted-web-build-entry-private')
            with os.fdopen(os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW,
                                  dir_fd=descriptor), 'rb') as stream:
                info = os.fstat(stream.fileno())
                total += info.st_size
                if (
                    not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != owner
                    or protected and info.st_mode & 0o022 or total > MAX_BYTES or len(files) >= MAX_FILES
                ):
                    raise WebDeploymentError('ted-web-build-entry-unsafe')
                if output is None:
                    digest = file_digest(stream, 'sha256').hexdigest()
                else:
                    target = output / relative
                    target.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
                    for parent in target.parents:
                        if parent == output:
                            break
                        parent.chmod(0o755)
                    with target.open('xb') as destination:
                        remaining = info.st_size
                        while remaining:
                            chunk = stream.read(min(remaining, 1024 * 1024))
                            if not chunk:
                                raise WebDeploymentError('ted-web-build-entry-changed')
                            destination.write(chunk)
                            remaining -= len(chunk)
                        destination.flush()
                        os.fsync(destination.fileno())
                    target.chmod(0o644)
                    with target.open('rb') as copy:
                        digest = file_digest(copy, 'sha256').hexdigest()
                if os.fstat(stream.fileno()).st_ctime_ns != info.st_ctime_ns:
                    raise WebDeploymentError('ted-web-build-entry-changed')
            files[relative.as_posix()] = digest
    if not files:
        raise WebDeploymentError('ted-web-build-empty')
    return files


def revision(root: Path) -> str:
    trusted(root)
    return payload_digest(inventory(root, owner=os.geteuid(), protected=True))


def routes(definition: dict, files: dict[str, str]) -> dict[str, str]:
    try:
        return {route: files[path] for route, path in definition['routes'].items()}
    except KeyError as error:
        raise WebDeploymentError('ted-web-build-probe-missing') from error


def observed_pair(root: Path, saved: Path) -> tuple[str, str]:
    return revision(root), revision(saved)


def exchange(root: Path, saved: Path, expected: tuple[str, str]):
    if observed_pair(root, saved) != expected:
        raise WebDeploymentError('ted-web-deployment-drift')
    swap_web(saved, root)
    for directory in (root.parent, saved.parent):
        parent = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(parent)
        finally:
            os.close(parent)
    if observed_pair(root, saved) != expected[::-1]:
        raise WebDeploymentError('ted-web-switch-uncertain')


def prepare(root: Path, built: Path, slot: Path, *, owner: int, expected: str,
            definition: dict, source_revision: str):
    """Conserve une intention durable avant la première écriture active."""
    trusted(root.parent)
    if revision(root) != expected:
        raise WebDeploymentError('ted-web-deployment-drift')
    slot.mkdir(mode=0o700)
    saved = slot / 'resources'
    saved.mkdir(mode=0o755)
    saved.chmod(0o755)
    try:
        files = inventory(built, owner=owner, output=saved)
        if files != inventory(saved, owner=os.geteuid()):
            raise WebDeploymentError('ted-web-build-copy-divergent')
        record = {'root': str(root), 'baseline': expected, 'candidate': payload_digest(files),
                  'source_revision': source_revision, 'checks': routes(definition, files)}
        atomic_json(slot / 'intent.json', record)
    except BaseException:
        shutil.rmtree(slot)
        raise
    return record


def activate(root: Path, slot: Path, record: dict):
    expected = (record['baseline'], record['candidate'])
    saved = slot / 'resources'
    found = observed_pair(root, saved)
    if found != expected[::-1]:
        exchange(root, saved, expected)


def restore(root: Path, slot: Path, record: dict):
    expected = (record['baseline'], record['candidate'])
    saved = slot / 'resources'
    found = observed_pair(root, saved)
    if found != expected:
        exchange(root, saved, expected[::-1])


def snapshot(source: Path, target: Path, inputs: list[str], dependencies: dict[str, str]):
    def safe_path(root, name):
        relative = Path(name)
        if (relative.is_absolute() or not relative.parts
                or any(part.startswith('.') or part in {'node_modules', 'env', 'logs'}
                       or SECRET.search(part) for part in relative.parts)):
            raise WebDeploymentError('ted-web-source-path-unsafe')
        path = root / relative
        if path.resolve(strict=True) != path:
            raise WebDeploymentError('ted-web-source-path-unsafe')
        return path

    target.mkdir(mode=0o700)
    for name in inputs:
        file = safe_path(source, name)
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        if file.is_dir():
            for folder, directories, names in os.walk(file, followlinks=False):
                for entry in (*directories, *names):
                    current = Path(folder) / entry
                    safe_path(source, current.relative_to(source).as_posix())
            shutil.copytree(file, destination, symlinks=True)
        else:
            shutil.copyfile(file, destination, follow_symlinks=False)
    for name, dependency in dependencies.items():
        path = Path(dependency)
        if path.resolve(strict=True) != path or not path.is_dir():
            raise WebDeploymentError('ted-web-dependency-outside-adapter')
        (target / name).symlink_to(path, target_is_directory=True)


def version(definition: dict) -> tuple[str, str]:
    from .ted_package import digest
    from .versioning import numeric_parts

    name = Path(definition['version_file'])
    if not name.is_absolute() or name.is_relative_to(Path(definition['root'])):
        raise WebDeploymentError('ted-web-version-file-invalid')
    trusted(name.parent)
    trusted(name, directory=False)
    before = digest(name, trusted=True)
    raw = name.read_text(encoding='utf-8').strip()
    try:
        if raw.startswith('{'):
            import json
            raw = json.loads(raw)['version']
        numeric_parts(raw)
    except (ValueError, KeyError, TypeError) as error:
        raise WebDeploymentError('ted-web-version-file-invalid') from error
    if before != digest(name, trusted=True):
        raise WebDeploymentError('ted-web-version-changed')
    return raw, before


def slot(root: Path, reference: str) -> Path:
    return root.parent / ('.cab-ted-web-' + reference)


def prune(root: Path, slot: Path, expected_active: str):
    trusted(slot)
    if revision(root) != expected_active:
        raise WebDeploymentError('ted-web-deployment-drift')
    shutil.rmtree(slot)


def installed_cab_adapter(project_id: str) -> dict:
    """Associe le portail au projet dont le paquet a été installé et attesté."""
    from . import __version__
    from .core.models import Event, SystemUpdate
    from .paths import runtime_config

    activation = Event.objects.filter(
        project_id=project_id, kind='post-close-cabu-queued', data__version=__version__,
    ).order_by('-created', '-pk').values_list('data', flat=True).first()
    if not activation or not SystemUpdate.objects.filter(
        pk=activation['request_id'], state='OK', result__verified=True,
        result__version=__version__, result__package_sha256=activation['package_sha256'],
    ).exists():
        raise WebDeploymentError('ted-web-adapter-unavailable')
    port = runtime_config().get('web_listen_port', 8790)
    return validate_adapter({
        'root': '/usr/lib/cab/web',
        'version_file': '/usr/lib/cab/runtime-manifest.json',
        'source_dir': 'frontend',
        'inputs': ['index.html', 'package.json', 'package-lock.json', 'tsconfig.json', 'src'],
        'dependencies': {'node_modules': 'frontend/node_modules'},
        'argv': ['/usr/bin/node', '{project}/frontend/node_modules/vite/bin/vite.js', 'build',
                 '{source}', '--outDir', '{output}'],
        'consumer': {'name': 'cab', 'origin': f'http://127.0.0.1:{port}',
                     'witness_path': '/ted-actif/empreinte-web/'},
        'routes': {'/': 'index.html'},
    })


def resolve_adapter(project_id: str) -> dict:
    try:
        return adapter(project_id)
    except WebDeploymentError as error:
        if str(error) != 'ted-web-adapter-unavailable':
            raise
        return installed_cab_adapter(project_id)
