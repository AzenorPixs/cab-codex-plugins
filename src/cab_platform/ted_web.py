"""Contrat des répertoires Web générés servis sur l’hôte."""

from contextlib import ExitStack
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tarfile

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


def stateful_config(definition):
    """Le contrôleur est déclaré sur l’hôte et ne reçoit aucune commande libre."""
    from .ted_live_evidence import IDENTITY

    if (not isinstance(definition, dict) or set(definition) - {'managed', 'adapter'} != {'socket', 'target'}
            or ('adapter' in definition and definition['adapter'] != 'cab-postgresql')
            or type(definition.get('managed', False)) is not bool
            or not isinstance(definition['socket'], str)
            or not isinstance(definition['target'], str)
            or not IDENTITY.fullmatch(definition['target'])):
        raise WebDeploymentError('ted-stateful-adapter-invalid')
    path = Path(definition['socket'])
    if not path.is_absolute() or path.as_posix() != definition['socket'] or len(os.fsencode(path)) >= 108:
        raise WebDeploymentError('ted-stateful-socket-invalid')
    try:
        for parent in path.parents:
            trusted(parent)
        info = path.lstat()
    except OSError as error:
        raise WebDeploymentError('ted-stateful-socket-unavailable') from error
    if (path.resolve() != path or not stat.S_ISSOCK(info.st_mode)
            or info.st_uid != os.geteuid() or info.st_mode & 0o077):
        raise WebDeploymentError('ted-stateful-socket-untrusted')
    return definition


def stateful_request(definition, phase, **payload):
    import httpx

    from .ted_live_evidence import DIGEST, MAX_PAYLOAD

    stateful_config(definition)
    target = definition['target']
    adapter = {'adapter': definition['adapter']} if 'adapter' in definition else {}
    body = json.dumps({**payload, **adapter, 'target': target}, ensure_ascii=False).encode('utf-8')
    if len(body) > MAX_PAYLOAD:
        raise WebDeploymentError('ted-stateful-request-too-large')
    transport = httpx.HTTPTransport(uds=definition['socket'], retries=0)
    try:
        with httpx.Client(transport=transport, timeout=5, trust_env=False) as client:
            with client.stream('POST', 'http://localhost/v1/' + phase,
                               content=body, headers={'Content-Type': 'application/json'}) as response:
                if response.status_code not in (200, 409):
                    response.raise_for_status()
                result = bytearray()
                for chunk in response.iter_bytes():
                    if len(chunk) + len(result) > MAX_PAYLOAD:
                        raise WebDeploymentError('ted-stateful-receipt-too-large')
                    result.extend(chunk)
                try:
                    receipt = json.loads(result)
                except ValueError:
                    response.raise_for_status()
                    raise
                if response.status_code == 409:
                    from .ted_stateful import PUBLIC_REFUSALS

                    code = receipt.get('error') if isinstance(receipt, dict) else None
                    if isinstance(code, str) and code in PUBLIC_REFUSALS:
                        raise WebDeploymentError(code)
                    raise WebDeploymentError('ted-stateful-controller-unavailable')
    except (httpx.HTTPError, ValueError) as error:
        if isinstance(error, WebDeploymentError):
            raise
        raise WebDeploymentError('ted-stateful-controller-unavailable') from error

    states = {
        'preflight': {'BASELINE'},
        'prepare': {'PREPARED'},
        'apply': {'APPLIED', 'PENDING'},
        'restore': {'RESTORED', 'PENDING'},
        'status': {'PREPARED', 'APPLIED', 'RESTORED', 'PENDING'},
        'complete': {'APPLIED', 'RESTORED'},
    }
    if (not isinstance(receipt, dict)
            or set(receipt) != {'target', 'operation', 'state', 'runtime', 'schema', 'migration'}
            or receipt['target'] != target or receipt['operation'] != payload.get('operation')
            or not isinstance(receipt['state'], str) or receipt['state'] not in states[phase]
            or receipt['migration'] != 'postgresql-additive-reversible'
            or any(not isinstance(receipt[key], str) or not DIGEST.fullmatch(receipt[key])
                   for key in ('runtime', 'schema'))):
        raise WebDeploymentError('ted-stateful-receipt-invalid')
    return receipt


def stateful_revision(receipt):
    return {key: receipt[key] for key in ('runtime', 'schema')}


def stateful_transition(definition, slot, journal, phase, state, expected):
    """Après émission, seul le statut de la même opération permet la reprise."""
    key = 'stateful_' + phase + '_issued'
    operation = journal['stateful_operation']
    if not journal.get(key):
        observed = stateful_request(definition, 'status', operation=operation)
        origin = 'PREPARED' if phase == 'apply' else 'APPLIED'
        if observed['state'] != origin or stateful_revision(observed) != journal['stateful_candidate']:
            raise WebDeploymentError('ted-stateful-effect-unconfirmed')
        journal[key] = True
        atomic_json(slot / 'intent.json', journal)
        stateful_request(definition, phase, operation=operation)
    observed = stateful_request(definition, 'status', operation=operation)
    if observed['state'] != state or stateful_revision(observed) != expected:
        raise WebDeploymentError('ted-stateful-effect-unconfirmed')
    return observed


def validate_adapter(data: dict) -> dict:
    from . import ted_live_evidence

    if (
        not isinstance(data, dict)
        or set(data) - {'stateful'} != {'root', 'version_file', 'source_dir', 'inputs', 'argv', 'consumer', 'routes', 'dependencies'}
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
    if 'stateful' in data:
        stateful_config(data['stateful'])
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
            definition: dict, source_revision: str, template_assets=None):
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
        from .ted_template_assets import PRIVATE_WEB, copy_snapshot

        if (saved / PRIVATE_WEB).exists():
            raise WebDeploymentError('ted-template-assets-invalid')
        if template_assets is not None:
            assets_root, manifest = template_assets
            files.update(copy_snapshot(assets_root, saved / PRIVATE_WEB, manifest, owner))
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


def public_input(name: str) -> Path:
    relative = Path(name)
    if (relative.is_absolute() or not relative.parts or relative.as_posix() != name
            or '\\' in name or any(ord(char) < 32 or ord(char) == 127 for char in name)
            or any(part.startswith('.') or part in {'node_modules', 'env', 'logs'}
                   or SECRET.search(part) for part in relative.parts)):
        raise WebDeploymentError('ted-web-source-path-unsafe')
    return relative


def pack_inputs(source: Path, inputs: list[str], output):
    """Lit les entrées déclarées via des descripteurs sans suivre de lien."""
    if not source.is_absolute():
        raise WebDeploymentError('ted-web-source-path-unsafe')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    files, total = set(), 0

    with ExitStack() as stack, tarfile.open(fileobj=output, mode='w|') as archive:
        def opened(name, mode, parent=None):
            handle = os.open(name, mode, dir_fd=parent)
            stack.callback(os.close, handle)
            return handle

        root = opened(source.anchor, flags)
        for part in source.parts[1:]:
            root = opened(part, flags, root)

        def append(parent, relative):
            nonlocal total
            public_input(relative.as_posix())
            if relative in files or len(files) >= MAX_FILES:
                raise WebDeploymentError('ted-web-source-inventory-invalid')
            files.add(relative)
            metadata = os.stat(relative.name, dir_fd=parent, follow_symlinks=False)
            if not (stat.S_ISDIR(metadata.st_mode) or stat.S_ISREG(metadata.st_mode)):
                raise WebDeploymentError('ted-web-source-entry-unsafe')
            descriptor = os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                                 dir_fd=parent)
            try:
                before = os.fstat(descriptor)
                if (before.st_dev, before.st_ino, before.st_mode) != (
                    metadata.st_dev, metadata.st_ino, metadata.st_mode
                ):
                    raise WebDeploymentError('ted-web-source-entry-changed')
                entry = tarfile.TarInfo(relative.as_posix())
                if stat.S_ISDIR(before.st_mode):
                    entry.type = tarfile.DIRTYPE
                    archive.addfile(entry)
                    for name in sorted(os.listdir(descriptor)):
                        append(descriptor, relative / name)
                elif stat.S_ISREG(before.st_mode) and before.st_nlink == 1:
                    total += before.st_size
                    if total > MAX_BYTES:
                        raise WebDeploymentError('ted-web-source-inventory-invalid')
                    entry.size = before.st_size
                    entry.mode = 0o700 if before.st_mode & stat.S_IXUSR else 0o600
                    with os.fdopen(os.dup(descriptor), 'rb') as stream:
                        archive.addfile(entry, stream)
                else:
                    raise WebDeploymentError('ted-web-source-entry-unsafe')
                if os.fstat(descriptor).st_ctime_ns != before.st_ctime_ns:
                    raise WebDeploymentError('ted-web-source-entry-changed')
            finally:
                os.close(descriptor)

        for name in inputs:
            relative = public_input(name)
            with ExitStack() as parents:
                parent = root
                for part in relative.parts[:-1]:
                    parent = os.open(part, flags, dir_fd=parent)
                    parents.callback(os.close, parent)
                append(parent, relative)


def unpack_inputs(target: Path, inputs: list[str], dependencies: dict[str, str], stream):
    """Installe les entrées validées dans l’atelier sous l’UID du RUN."""
    expected = {public_input(name) for name in inputs}
    seen, total = set(), 0
    target.mkdir(mode=0o700)
    try:
        with tarfile.open(fileobj=stream, mode='r|') as archive:
            for entry in archive:
                relative = public_input(entry.name)
                total += entry.size
                if (relative in seen or len(seen) >= MAX_FILES or not 0 <= total <= MAX_BYTES
                        or not any(relative.is_relative_to(base) for base in expected)):
                    raise WebDeploymentError('ted-web-source-inventory-invalid')
                seen.add(relative)
                path = target / relative
                if entry.isdir() and entry.size == 0:
                    path.mkdir(parents=True, exist_ok=True, mode=0o700)
                elif entry.type == tarfile.REGTYPE and entry.size >= 0:
                    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                    with archive.extractfile(entry) as source, path.open('xb') as output:
                        shutil.copyfileobj(source, output)
                    path.chmod(0o700 if entry.mode & stat.S_IXUSR else 0o600)
                else:
                    raise WebDeploymentError('ted-web-source-entry-unsafe')
        if not expected <= seen:
            raise WebDeploymentError('ted-web-source-inventory-invalid')
        for name, dependency in dependencies.items():
            path = Path(dependency)
            if path.resolve(strict=True) != path or not path.is_dir() or not public_input_name(name):
                raise WebDeploymentError('ted-web-dependency-outside-adapter')
            (target / name).symlink_to(path, target_is_directory=True)
    except BaseException:
        shutil.rmtree(target)
        raise


def public_input_name(name: str) -> bool:
    return bool(name) and Path(name).name == name and not name.startswith('.') and not SECRET.search(name)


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


def installed_cab_adapter(project_id: str, *, stateful=False) -> dict:
    """Associe le portail au projet dont le paquet a été installé et attesté."""
    from . import __version__
    from .client import ClientError
    from .core.models import GitDeliveryStep
    from .paths import runtime_config
    from .system_updates import verified_local_installation

    try:
        installation = verified_local_installation(__version__)
    except (ClientError, OSError, subprocess.SubprocessError, ValueError) as error:
        raise WebDeploymentError('ted-web-installation-unverifiable') from error
    if installation is None:
        raise WebDeploymentError('ted-web-installation-unverified')

    projects = list(GitDeliveryStep.objects.filter(
        key='verify:package', state='COMPLETED', receipt__verified=True,
        receipt__package_sha256=installation['package_sha256'],
        delivery__version=__version__, delivery__state='COMPLETED',
    ).order_by().values_list('delivery__project_id', flat=True).distinct()[:2])
    if not projects:
        raise WebDeploymentError('ted-web-package-delivery-unverified')
    if len(projects) > 1:
        raise WebDeploymentError('ted-web-package-project-ambiguous')
    if projects[0] != project_id:
        raise WebDeploymentError('ted-web-package-project-mismatch')

    port = runtime_config().get('web_listen_port', 8790)
    definition = {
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
    }
    if stateful:
        from .ted_stateful import SOCKET

        definition.update(
            stateful={'socket': str(SOCKET), 'target': 'cab', 'managed': True,
                      'adapter': 'cab-postgresql'},
            source_dir='.',
            inputs=['frontend/' + name for name in definition['inputs']] + ['src/cab_platform'],
        )
        definition['argv'][3] = '{source}/frontend'
        definition['consumer']['witness_path'] = '/ted-actif/empreinte-migration/'
    return validate_adapter(definition)


def resolve_adapter(project_id: str, *, stateful=False) -> dict:
    try:
        return adapter(project_id)
    except WebDeploymentError as error:
        if str(error) != 'ted-web-adapter-unavailable':
            raise
        return installed_cab_adapter(project_id, stateful=True) if stateful else installed_cab_adapter(project_id)
