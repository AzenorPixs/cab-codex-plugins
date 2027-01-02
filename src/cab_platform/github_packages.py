"""Catalogue et opérations des paquets publiés dans Github Releases."""

from datetime import timedelta
import fcntl
import gzip
import hashlib
import json
import logging
import os
from pathlib import Path, PurePosixPath
import platform
import pwd
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
import zipfile

from django.db import close_old_connections, transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .core.models import GithubPackage, Run
from .paths import STATE

log = logging.getLogger(__name__)
ROOT = STATE / 'github-packages'
DOWNLOAD_ROOT = Path('/tmp/cab-github-downloads')
INSTALLATIONS = Path('/usr/local/lib/cab-github-packages')
COMPOSE_REPOSITORY = 'docker/compose'
COMPOSE_LOCAL = Path('/usr/local/bin/docker-compose')
COMPOSE_SYSTEM = Path('/usr/bin/docker-compose')
MIGRATION_FILE = 'src/cab_platform/core/migrations/0096_github_packages.py'
REPOSITORY = re.compile(r'https://github\.com/([A-Za-z0-9][A-Za-z0-9-]{0,38})/([A-Za-z0-9_.-]{1,100})/?')
TAG = re.compile(r'(?:[A-Za-z][A-Za-z0-9._-]{0,40}-)?v?([0-9]{1,8})\.([0-9]{1,8})\.([0-9]{1,8})')
ASSET = re.compile(r'[A-Za-z0-9._+-]{1,240}')
BINARY_MAX = 256 * 1024 * 1024
DOWNLOAD_MAX = 512 * 1024 * 1024
LOOKUP_REVISION = 4
PENDING = {'pending', 'downloading', 'verifying', 'installing', 'removing'}
PROTECTED = PENDING | {'unknown'}
ARCHITECTURES = {
    'x86_64': ('x86_64', 'x64', 62),
    'aarch64': ('aarch64', 'arm64', 183),
}
DEFAULTS = {
    'openai/codex': {'name': 'Codex CLI', 'binary': 'codex', 'major': None,
                    'asset': 'codex-package-{arch}-unknown-linux-musl.tar.gz', 'member': 'bin/codex',
                    'companions': ['codex-path/rg']},
    'anomalyco/opencode': {'name': 'OpenCode CLI', 'binary': 'opencode', 'major': 2,
                           'asset': 'opencode-linux-{github_arch}.tar.gz', 'member': 'opencode'},
    'wagoodman/dive': {'name': 'Dive', 'binary': 'dive', 'major': None,
                      'asset': 'dive_{version}_linux_{debian_arch}.tar.gz', 'member': 'dive'},
    COMPOSE_REPOSITORY: {'name': 'Docker Compose', 'binary': 'docker-compose', 'major': None,
                       'asset': 'docker-compose-linux-{arch}', 'member': 'docker-compose'},
}
# SHA-256 values from the upstream v0.13.1 release's dive_0.13.1_checksums.txt.
DIVE_0131_DIGESTS = {
    'dive_0.13.1_linux_amd64.deb': '0c20d18f0cc87e6e982a3289712ac3aa9fc364ba973109d1da3a473232640571',
    'dive_0.13.1_linux_arm64.deb': '80203401b3d7c4feffd13575755a07834a2d2f35f49e8612f0749b318c3f2fa5',
    'dive_0.13.1_linux_amd64.tar.gz': '0970549eb4a306f8825a84145a2534153badb4d7dcf3febd1967c706367c3d0e',
    'dive_0.13.1_linux_arm64.tar.gz': '2fcd2cf20f634ccdb41efac44048b204bfc867c115641f37a7420693ed480a18',
}


class GithubPackageError(ValueError):
    """Diagnostic public, indépendant des URL de téléchargement et des sorties système."""


def repository_key(url):
    match = REPOSITORY.fullmatch(url.strip())
    if not match or match[2].lower().endswith('.git') or match[2] in {'.', '..'}:
        raise GithubPackageError('github-package-url-invalid')
    return '/'.join(match.groups()).lower()


def stable_version(tag):
    match = TAG.fullmatch(tag or '') if isinstance(tag, str) else None
    return tuple(map(int, match.groups())) if match else None


def require_member(value):
    if (not value or len(value) > 240 or not all(ASSET.fullmatch(part) and part not in {'.', '..'}
                                                  for part in value.split('/'))):
        raise GithubPackageError('github-package-member-invalid')
    return value


class GithubRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        api = urlsplit(req.full_url).hostname == 'api.github.com'
        allowed = {'api.github.com'} if api else {'github.com', 'release-assets.githubusercontent.com',
                                                  'objects.githubusercontent.com'}
        if (target.scheme != 'https' or target.netloc not in allowed
                or target.hostname not in allowed):
            raise GithubPackageError('github-package-redirect-refused')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


HTTP = build_opener(ProxyHandler({}), GithubRedirect())


def read_release(repository, tag=None):
    endpoint = 'latest' if tag is None else 'tags/' + quote(tag, safe='')
    url = f'https://api.github.com/repos/{repository}/releases/{endpoint}'
    request = Request(url, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'CAB'})
    try:
        with HTTP.open(request, timeout=8) as response:
            payload = response.read(4 * 1024 * 1024 + 1)
    except HTTPError as error:
        if error.code == 404:
            return None
        raise
    if len(payload) > 4 * 1024 * 1024:
        raise GithubPackageError('github-package-release-too-large')
    release = json.loads(payload)
    if not isinstance(release, dict):
        raise GithubPackageError('github-package-releases-invalid')
    return release


def remote_tags(repository, major):
    command = ['/usr/bin/git', '-c', 'protocol.version=2', 'ls-remote', '--tags', '--refs',
               'https://github.com/' + repository]
    if major is not None:
        command.extend((f'refs/tags/{major}.*', f'refs/tags/v{major}.*',
                        f'refs/tags/*-{major}.*', f'refs/tags/*-v{major}.*'))
    try:
        result = subprocess.run(
            command, check=True, capture_output=True, timeout=10, text=True, cwd='/',
            env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'GIT_TERMINAL_PROMPT': '0',
                 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null'},
        )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise GithubPackageError('github-package-refresh-unavailable') from error
    refs = (line.partition('\t')[2].removeprefix('refs/tags/') for line in result.stdout.splitlines())
    versions = ((stable_version(tag), tag) for tag in refs)
    candidates = ((version, tag) for version, tag in versions
                  if version is not None and (major is None or version[0] == major))
    return (tag for _, tag in sorted(candidates, reverse=True))


def eligible_releases(repository, major=None):
    latest = read_release(repository)
    if latest is not None:
        yield latest
    latest_tag = latest.get('tag_name') if latest else None
    tags = (tag for tag in remote_tags(repository, major) if tag != latest_tag)
    for count, tag in enumerate(tags):
        if count == 12:
            raise GithubPackageError('github-package-release-search-limit')
        release = read_release(repository, tag)
        if release is not None:
            yield release


def release_options(releases, major=None, *, repository=None):
    if major is not None and not 0 <= major <= 99999999:
        raise GithubPackageError('github-package-major-invalid')
    options = []
    for release in releases:
        if not isinstance(release, dict) or release.get('draft') or release.get('prerelease'):
            continue
        tag = release.get('tag_name')
        version = stable_version(tag)
        if version is None or major is not None and version[0] != major:
            continue
        if not isinstance(release.get('assets'), list):
            continue
        for asset in release['assets']:
            if not isinstance(asset, dict):
                continue
            name = asset.get('name')
            digest = asset.get('digest')
            if digest is None and repository == 'wagoodman/dive' and tag == 'v0.13.1' and isinstance(name, str):
                checksum = DIVE_0131_DIGESTS.get(name)
                if checksum:
                    digest = 'sha256:' + checksum
            size = asset.get('size')
            if (not isinstance(name, str) or not ASSET.fullmatch(name) or name in {'.', '..'}
                    or not isinstance(digest, str) or not re.fullmatch('sha256:[0-9a-f]{64}', digest)
                    or type(size) is not int or not 0 < size <= DOWNLOAD_MAX):
                continue
            options.append({'tag': tag, 'version': '.'.join(map(str, version)), 'name': name,
                            'sha256': digest[7:], 'size': size})
    return sorted(options, key=lambda item: stable_version(item['version']), reverse=True)


def discover(url, major=None):
    repo = repository_key(url)
    for release in eligible_releases(repo, major):
        options = release_options([release], major, repository=repo)
        if options:
            return {'repository': repo, 'assets': options[:100]}
    return {'repository': repo, 'assets': []}


def asset_name(template, release):
    arch = ARCHITECTURES.get(platform.machine())
    if arch is None:
        raise GithubPackageError('github-package-platform-unsupported')
    debian_arch = 'amd64' if arch[0] == 'x86_64' else arch[1]
    name = template.replace('{arch}', arch[0]).replace('{github_arch}', arch[1])
    name = name.replace('{debian_arch}', debian_arch)
    return name.replace('{version}', release['version']).replace('{tag}', release['tag'])


def selected_release(config, releases, *, repository=None):
    return next((asset for asset in release_options(releases, config.get('major'), repository=repository)
                 if asset['name'] == asset_name(config['asset'], asset)), None)


def remote_release(repository, config):
    for release in eligible_releases(repository, config.get('major')):
        selected = selected_release(config, [release], repository=repository)
        if selected is not None:
            return selected
    return None


def origin(row):
    return INSTALLATIONS / row.repository


def local_state(row):
    root = origin(row)
    link = root / 'current'
    if link.is_symlink():
        target = os.readlink(link)
        if not re.fullmatch(r'releases/[0-9a-f]{64}', target):
            raise GithubPackageError('github-package-installation-invalid')
        folder = root / target
        metadata = json.loads((folder / 'receipt.json').read_text(encoding='utf-8'))
        binary = folder / require_member(metadata['member'])
        if (metadata['repository'] != row.repository or metadata['asset']['sha256'] != folder.name
                or not binary.is_file() or binary.is_symlink() or not os.access(binary, os.X_OK)
                or file_digest(binary) != metadata['executable_sha256']):
            raise GithubPackageError('github-package-installation-invalid')
        return {'managed': True, 'version': metadata['asset']['version'], 'path': str(link / metadata['member'])}
    if link.exists():
        raise GithubPackageError('github-package-installation-invalid')
    default = DEFAULTS.get(row.repository)
    if default is None:
        return None
    binary = Path('/usr/local/bin') / default['binary']
    if row.repository in ('wagoodman/dive', COMPOSE_REPOSITORY) and not binary.is_file():
        binary = Path('/usr/bin') / default['binary']
    if not binary.is_file():
        return None
    result = {'managed': False, 'version': probe_version(binary), 'path': str(binary)}
    from . import docker_package_adoption as adoption
    if row.repository in adoption.REPOSITORIES:
        try:
            snapshot = adoption.observe(row.repository, binary)
        except (GithubPackageError, OSError, ValueError, subprocess.SubprocessError) as error:
            result['adoption_error'] = (str(error) if isinstance(error, GithubPackageError)
                                        else 'github-package-local-conflict')
        else:
            if snapshot:
                result['adoption'] = snapshot
    return result


def probe_version(binary):
    try:
        user = pwd.getpwnam('nobody')
        identity = {'user': user.pw_uid, 'group': user.pw_gid, 'extra_groups': []} if os.geteuid() == 0 else {}
        with tempfile.TemporaryDirectory(prefix='cab-package-probe-') as scratch:
            if identity:
                os.chown(scratch, user.pw_uid, user.pw_gid)
            output = subprocess.run(
                [str(binary), '--version'], check=True, timeout=3, capture_output=True,
                text=True, cwd=scratch, env={'LANG': 'C.UTF-8', 'PATH': '/usr/bin:/bin',
                                             'HOME': scratch, 'TMPDIR': scratch}, **identity,
            ).stdout.strip().split()
    except (OSError, ValueError, subprocess.SubprocessError):
        output = []
    version = stable_version(output[-1]) if output else None
    return '.'.join(map(str, version)) if version else None


def file_digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def writes_allowed():
    return not Run.objects.filter(configuration__ted__state__in=['ACTIVE', 'REVIEWED', 'RESTORE_PENDING'],
                                  configuration__ted__files__has_key=MIGRATION_FILE).exists()


def seed():
    for repo, default in DEFAULTS.items():
        GithubPackage.objects.get_or_create(repository=repo, defaults={'data': {'config': default}})


def package_metadata(name, asset, member, major, previous_asset=None):
    name = name.strip()
    if not name or len(name) > 120 or not name.isprintable():
        raise GithubPackageError('github-package-name-invalid')
    if asset != previous_asset and (not ASSET.fullmatch(asset) or asset in {'.', '..'}):
        raise GithubPackageError('github-package-asset-invalid')
    if major is not None and not 0 <= major <= 99999999:
        raise GithubPackageError('github-package-major-invalid')
    return {'name': name, 'asset': asset, 'member': require_member(member) if member else '',
            'major': major}


def add_package(name, url, asset, member, major):
    repo = repository_key(url)
    config = package_metadata(name, asset, member, major)
    remote = remote_release(repo, config)
    if remote is None:
        raise GithubPackageError('github-package-asset-unavailable')
    seed()
    _, created = GithubPackage.objects.get_or_create(repository=repo, defaults={'data': {
        'config': config, 'remote': remote, 'checked_at': timezone.now().isoformat(),
    }})
    if not created:
        raise GithubPackageError('github-package-already-registered')
    return repo


def editable_metadata(row, expected_revision):
    if not row.data:
        raise GithubPackage.DoesNotExist()
    config = row.data['config']
    if config.get('metadata_revision', 0) != expected_revision:
        raise GithubPackageError('github-package-metadata-changed')
    if any(item['state'] in PENDING for item in row.data.get('operations', [])):
        raise GithubPackageError('github-package-operation-pending')
    return config


def update_metadata(repo, name, asset, member, major, expected_revision):
    row = GithubPackage.objects.get(pk=repo)
    config = editable_metadata(row, expected_revision)
    metadata = package_metadata(name, asset, member, major, config['asset'])
    changes_release = (metadata['asset'], metadata['member'], metadata['major']) != (
        config['asset'], config.get('member') or '', config.get('major'),
    )
    remote = remote_release(repo, metadata) if changes_release else None
    if changes_release and remote is None:
        raise GithubPackageError('github-package-asset-unavailable')

    with transaction.atomic():
        row = GithubPackage.objects.select_for_update().get(pk=repo)
        config = editable_metadata(row, expected_revision)
        if changes_release or metadata['name'] != config['name']:
            updated = {**config, **metadata, 'metadata_revision': expected_revision + 1}
            row.data = {**row.data, 'config': updated}
            if changes_release:
                row.data.update(remote=remote, refresh_pending=True)
            row.save(update_fields=['data'])
    return public_row(row)


def effective_remote(data, local, repository=None):
    if (repository == 'wagoodman/dive' and not local
            or (local or {}).get('adoption', {}).get('kind') == 'debian'):
        return data.get('debian_remote')
    return data.get('remote')


def public_row(row):
    from .docker_package_adoption import fingerprint

    data = row.data or {}
    local = data.get('local')
    remote = effective_remote(data, local, row.repository)
    snapshot = (local or {}).get('adoption')
    error = data.get('error')
    config = data.get('config', {})
    outdated = bool(local and remote and stable_version(local.get('version'))
                    and stable_version(local['version']) < stable_version(remote['version']))
    return {'repository': row.repository, 'url': 'https://github.com/' + row.repository,
            'name': config['name'], 'major': config.get('major'), 'asset': config['asset'],
            'member': config.get('member'), 'metadata_revision': config.get('metadata_revision', 0),
            'local': local, 'remote': remote, 'outdated': outdated,
            'update_digest': fingerprint(snapshot, remote['sha256']) if remote else None,
            'remove_digest': fingerprint(snapshot),
            'error': error, 'checked_at': data.get('checked_at'),
            'refresh_pending': bool(data.get('refresh_pending')), 'operations': data.get('operations', [])}


@transaction.atomic
def queue_refresh(repository):
    row = GithubPackage.objects.select_for_update().get(repository=repository)
    if not row.data.get('refresh_pending'):
        row.data = {**row.data, 'refresh_pending': True}
        row.save(update_fields=['data'])
    return {'refresh_pending': True}


@transaction.atomic
def queue_operation(repo, action, request_id, confirmed, expected_digest):
    if (action not in {'install', 'update', 'uninstall'} or not confirmed
            or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', request_id)):
        raise GithubPackageError('github-package-confirmation-required')
    row = GithubPackage.objects.select_for_update().get(repository=repo)
    data = row.data
    operations = data.get('operations', [])
    intent = {'action': action, 'expected_digest': expected_digest}
    for previous in operations:
        if previous['id'] == request_id:
            if previous['intent'] != intent:
                raise GithubPackageError('github-package-operation-conflict')
            return previous
        if previous['state'] in PROTECTED:
            raise GithubPackageError('github-package-operation-pending')
    from . import docker_package_adoption as adoption

    local = local_state(row) if repo in adoption.REPOSITORIES else data.get('local')
    snapshot = (local or {}).get('adoption')
    debian_install = repo == adoption.DIVE and action == 'install'
    if debian_install:
        if local:
            raise GithubPackageError('github-package-action-invalid')
        adoption.require_dive_absent()
    remote = effective_remote(data, local, repo)
    if action == 'uninstall':
        if not local or not local['managed'] and not snapshot:
            raise GithubPackageError((local or {}).get('adoption_error', 'github-package-unmanaged'))
        if snapshot and expected_digest != adoption.fingerprint(snapshot):
            raise GithubPackageError('github-package-local-changed')
    else:
        if remote is None:
            raise GithubPackageError('github-package-release-changed')
        expected = adoption.fingerprint(snapshot, remote['sha256'])
        batch = request_id.startswith('catalog-') and expected_digest == remote['sha256']
        if expected_digest != expected and not batch:
            raise GithubPackageError('github-package-release-changed')
        if action == 'install' and local and (local['managed'] or snapshot):
            raise GithubPackageError('github-package-action-invalid')
        if action == 'update':
            version = stable_version((local or {}).get('version'))
            if not version or version >= stable_version(remote['version']):
                raise GithubPackageError('github-package-action-invalid')
            if repo in adoption.REPOSITORIES and not (local['managed'] or snapshot):
                raise GithubPackageError(local.get('adoption_error', 'github-package-unmanaged'))
    operation = {'id': request_id, 'intent': intent, 'state': 'pending', 'release': remote,
                 'created_at': timezone.now().isoformat(), 'history': ['pending']}
    if debian_install:
        operation['debian_install'] = True
    if snapshot and action != 'install':
        operation['adoption'] = snapshot
    row.data = {**data, 'operations': [operation, *operations]}
    row.save(update_fields=['data'])
    return operation


@transaction.atomic
def progress(repo, request_id, state, *, error=None, local=None):
    row = GithubPackage.objects.select_for_update().get(repository=repo)
    data = row.data
    current, *past = data['operations']
    if current['id'] != request_id or current['state'] not in PROTECTED:
        raise GithubPackageError('github-package-operation-changed')
    stamp = timezone.now().isoformat()
    history = current['history']
    next_history = history if history[-1] == state else [*history, state]
    receipt = {**current, 'state': state, 'updated_at': stamp, 'history': next_history}
    if state == 'completed':
        data = {**data, 'local': local, 'checked_at': stamp, 'error': None}
    elif state in {'failed', 'unknown'}:
        receipt['error'] = error
        data = {**data, 'error': error, 'checked_at': stamp}
    row.data = {**data, 'operations': [receipt, *past]}
    row.save(update_fields=['data'])


def download_root():
    try:
        DOWNLOAD_ROOT.mkdir(mode=0o711)
    except FileExistsError:
        pass
    else:
        DOWNLOAD_ROOT.chmod(0o711)
    info = DOWNLOAD_ROOT.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_mode & 0o066):
        raise GithubPackageError('github-package-download-directory-invalid')
    return DOWNLOAD_ROOT


def download_workspace():
    return tempfile.TemporaryDirectory(prefix='asset-', dir=download_root())


def cleanup_downloads():
    # Called only by the worker holding the GitHub package lock.
    for folder in download_root().iterdir():
        if re.fullmatch(r'asset-[a-z0-9_]{8}', folder.name):
            info = folder.lstat()
            if stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid():
                shutil.rmtree(folder)


def download(repository, asset, target):
    tag = asset['tag']
    if stable_version(tag) is None or not ASSET.fullmatch(asset['name']):
        raise GithubPackageError('github-package-asset-invalid')
    request = Request(f"https://github.com/{repository}/releases/download/{tag}/{asset['name']}",
                      headers={'User-Agent': 'CAB'})
    with HTTP.open(request, timeout=15) as result, target.open('xb') as output:
        remaining = asset['size']
        deadline = time.monotonic() + 120
        while chunk := result.read(min(1024 * 1024, remaining + 1)):
            if time.monotonic() > deadline:
                raise GithubPackageError('github-package-download-timeout')
            remaining -= len(chunk)
            if remaining < 0:
                raise GithubPackageError('github-package-size-invalid')
            output.write(chunk)
    if remaining or file_digest(target) != asset['sha256']:
        raise GithubPackageError('github-package-digest-invalid')


def write_member(source, size, target):
    if not 0 < size <= BINARY_MAX:
        raise GithubPackageError('github-package-size-invalid')
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as output:
        shutil.copyfileobj(source, output, length=1024 * 1024)
    if target.stat().st_size != size:
        raise GithubPackageError('github-package-size-invalid')
    target.chmod(0o755)


class BoundedArchive:
    def __init__(self, stream):
        self.stream = stream
        self.remaining = DOWNLOAD_MAX * 2

    def read(self, size):
        if size > self.remaining:
            raise GithubPackageError('github-package-archive-too-large')
        chunk = self.stream.read(size)
        self.remaining -= len(chunk)
        return chunk


def extract_executables(artifact, name, output, members):
    if name.endswith(('.tar.gz', '.tgz')):
        with gzip.open(artifact, 'rb') as stream, tarfile.open(mode='r|', fileobj=BoundedArchive(stream)) as archive:
            pending = set(members)
            for entry in archive:
                located = PurePosixPath(entry.name).as_posix()
                if located in pending:
                    if not entry.isfile():
                        raise GithubPackageError('github-package-member-invalid')
                    with archive.extractfile(entry) as stream:
                        write_member(stream, entry.size, output / located)
                    pending.remove(located)
                    if not pending:
                        return
    elif name.endswith('.zip'):
        with zipfile.ZipFile(artifact) as archive:
            for member in members:
                entry = archive.getinfo(member)
                mode = entry.external_attr >> 16
                if entry.is_dir() or stat.S_ISLNK(mode):
                    raise GithubPackageError('github-package-member-invalid')
                with archive.open(entry) as stream:
                    write_member(stream, entry.file_size, output / member)
        return
    elif len(members) == 1:
        with artifact.open('rb') as stream:
            write_member(stream, artifact.stat().st_size, output / members[0])
        return
    raise GithubPackageError('github-package-member-invalid')


def confirm_binary(binary):
    arch = ARCHITECTURES.get(platform.machine())
    with binary.open('rb') as stream:
        header = stream.read(20)
    if (arch is None or len(header) != 20 or header[:6] != b'\x7fELF\x02\x01'
            or int.from_bytes(header[18:20], 'little') != arch[2]):
        raise GithubPackageError('github-package-platform-mismatch')


def installation_dirs(root):
    releases = root / 'releases'
    for folder in (INSTALLATIONS, root.parent, root, releases):
        try:
            folder.mkdir(mode=0o755)
        except FileExistsError:
            pass
        else:
            folder.chmod(0o755)
        info = folder.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
                or info.st_mode & 0o022):
            raise GithubPackageError('github-package-installation-invalid')
    return releases


def switch_release(root, destination):
    with tempfile.TemporaryDirectory(dir=root) as scratch:
        link = Path(scratch) / 'current'
        link.symlink_to(destination)
        os.replace(link, root / 'current')


def link_points_to(link, destination):
    return link.is_symlink() and os.readlink(link) == str(destination)


def compose_links(binary):
    return ((COMPOSE_LOCAL, binary), (COMPOSE_SYSTEM, COMPOSE_LOCAL))


def check_compose_paths(links):
    local, system = links
    for link, destination in links:
        if os.path.lexists(link) and not link_points_to(link, destination):
            raise GithubPackageError('github-package-compose-command-conflict')
    if os.path.lexists(system[0]) and not link_points_to(*local):
        raise GithubPackageError('github-package-compose-command-conflict')


def verify_compose_version(version):
    identity = {}
    if os.geteuid() == 0:
        user = pwd.getpwnam('nobody')
        identity = {'user': user.pw_uid, 'group': user.pw_gid, 'extra_groups': []}
    try:
        with tempfile.TemporaryDirectory(prefix='cab-compose-probe-') as scratch:
            if identity:
                os.chown(scratch, identity['user'], identity['group'])
            result = subprocess.run(
                [str(COMPOSE_SYSTEM), '--version'], check=True, timeout=5, capture_output=True,
                text=True, cwd=scratch, env={'LANG': 'C.UTF-8', 'PATH': '/usr/bin:/bin',
                                             'HOME': scratch, 'TMPDIR': scratch}, **identity,
            )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise GithubPackageError('github-package-compose-version-unverified') from error
    words = result.stdout.split()
    if not words or stable_version(words[-1]) != stable_version(version):
        raise GithubPackageError('github-package-compose-version-unverified')


def activate_compose(root, destination, member, version):
    current = root / 'current'
    links = compose_links(current / member)
    check_compose_paths(links)
    previous = os.readlink(current) if current.is_symlink() else None
    if previous is None and current.exists():
        raise GithubPackageError('github-package-installation-invalid')
    created = []
    switch_release(root, destination)
    try:
        for link, target in links:
            if not link_points_to(link, target):
                link.symlink_to(target)
                created.append((link, target))
        verify_compose_version(version)
    except (OSError, ValueError):
        for link, target in reversed(created):
            if link_points_to(link, target):
                link.unlink()
        if previous is None:
            current.unlink()
        else:
            switch_release(root, previous)
        raise


def remove_compose_links(binary):
    local, system = compose_links(binary)
    if link_points_to(*local):
        if link_points_to(*system):
            COMPOSE_SYSTEM.unlink()
        COMPOSE_LOCAL.unlink()


def install_release(row, operation):
    repo, identifier, asset = row.repository, operation['id'], operation['release']
    root = origin(row)
    config = row.data['config']
    member = config.get('member') or 'bin/' + config.get('binary', 'application')
    members = [require_member(value) for value in [member, *config.get('companions', [])]]
    snapshot = operation.get('adoption')
    if repo == COMPOSE_REPOSITORY and not snapshot:
        check_compose_paths(compose_links(root / 'current' / member))
    releases = installation_dirs(root)
    target = releases / asset['sha256']
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=root) as scratch:
            extracted = Path(scratch) / 'release'
            with download_workspace() as transfer:
                artifact = Path(transfer) / 'asset'
                progress(repo, identifier, 'downloading')
                download(repo, asset, artifact)
                progress(repo, identifier, 'verifying')
                extract_executables(artifact, asset['name'], extracted, members)
            extracted.chmod(0o755)
            for selected in members:
                binary = extracted / selected
                confirm_binary(binary)
                for folder in binary.parents:
                    if folder == extracted:
                        break
                    folder.chmod(0o755)
            record = {'repository': repo, 'asset': asset, 'member': member,
                      'executable_sha256': file_digest(extracted / member)}
            manifest = extracted / 'receipt.json'
            manifest.write_text(json.dumps(record), encoding='utf-8')
            manifest.chmod(0o644)
            extracted.rename(target)
    else:
        metadata = json.loads((target / 'receipt.json').read_text(encoding='utf-8'))
        if metadata['member'] != member:
            raise GithubPackageError('github-package-cached-member-conflict')
    progress(repo, identifier, 'installing')
    destination = target.relative_to(root)
    if snapshot:
        from .docker_package_adoption import change_binary

        binary = target / member
        metadata = json.loads((target / 'receipt.json').read_text(encoding='utf-8'))
        if (metadata.get('asset') != asset or metadata.get('repository') != repo
                or binary.is_symlink() or file_digest(binary) != metadata.get('executable_sha256')):
            raise GithubPackageError('github-package-installation-invalid')
        change_binary(repo, snapshot, replacement=binary, version=asset['version'])
    elif repo == COMPOSE_REPOSITORY:
        activate_compose(root, destination, member, asset['version'])
    else:
        switch_release(root, destination)
    return local_state(row)


def perform_debian(row, operation):
    from . import docker_package_adoption as adoption

    repo, identifier = row.repository, operation['id']
    snapshot, action = operation.get('adoption'), operation['intent']['action']
    with adoption.apt_worker_lock() as acquired:
        if not acquired:
            return
        try:
            if action == 'uninstall':
                progress(repo, identifier, 'removing')
                adoption.debian_operation(snapshot, action)
            else:
                asset = operation['release']
                if asset['name'] != asset_name(adoption.DIVE_DEB_ASSET, asset):
                    raise GithubPackageError('github-package-debian-asset-invalid')
                with download_workspace() as scratch:
                    folder = Path(scratch)
                    artifact = folder / asset['name']
                    progress(repo, identifier, 'downloading')
                    download(repo, asset, artifact)
                    folder.chmod(0o755)
                    artifact.chmod(0o644)
                    progress(repo, identifier, 'installing')
                    adoption.debian_operation(snapshot, action, artifact, asset)
        except adoption.apt.AptError:
            progress(repo, identifier, 'unknown', error='github-package-debian-effect-unconfirmed')
            return
        except GithubPackageError as error:
            if str(error) == 'github-package-debian-effect-unconfirmed':
                progress(repo, identifier, 'unknown', error=str(error))
                return
            raise
    progress(repo, identifier, 'completed', local=local_state(row))


def perform_adoption(row, operation):
    from . import docker_package_adoption as adoption

    repo, identifier = row.repository, operation['id']
    snapshot, action = operation['adoption'], operation['intent']['action']
    if snapshot['kind'] == 'debian':
        return perform_debian(row, operation)
    adoption.require_current(repo, snapshot)
    if action == 'uninstall':
        progress(repo, identifier, 'removing')
        adoption.change_binary(repo, snapshot)
    else:
        install_release(row, operation)
    progress(repo, identifier, 'completed', local=local_state(row))


def perform(row, operation):
    repo, identifier = row.repository, operation['id']
    try:
        if operation.get('debian_install'):
            return perform_debian(row, operation)
        if operation.get('adoption'):
            return perform_adoption(row, operation)
        if operation['intent']['action'] == 'uninstall':
            progress(repo, identifier, 'removing')
            link = origin(row) / 'current'
            if not link.is_symlink() and link.exists():
                raise GithubPackageError('github-package-installation-invalid')
            if repo == COMPOSE_REPOSITORY and link.is_symlink():
                installed = local_state(row)
                remove_compose_links(Path(installed['path']))
            link.unlink(missing_ok=True)
            local = local_state(row)
        else:
            if identifier.startswith('catalog-'):
                local = local_state(row)
                current = remote_release(repo, row.data['config'])
                if (not local or not stable_version(local.get('version')) or not current
                        or current['sha256'] != operation['release']['sha256']
                        or stable_version(local['version']) >= stable_version(current['version'])):
                    raise GithubPackageError('github-package-release-changed')
            local = install_release(row, operation)
        progress(repo, identifier, 'completed', local=local)
    except GithubPackageError as error:
        progress(repo, identifier, 'failed', error=str(error))
    except (OSError, ValueError, KeyError, URLError, tarfile.TarError, zipfile.BadZipFile):
        progress(repo, identifier, 'failed', error='github-package-operation-failed')


def reconcile_catalog_install(row, operation):
    identifier = operation['id']
    try:
        local = local_state(row)
        link = origin(row) / 'current'
        if local and local['managed'] and os.readlink(link) == 'releases/' + operation['release']['sha256']:
            if row.repository == COMPOSE_REPOSITORY:
                links = compose_links(Path(local['path']))
                if not all(link_points_to(*entry) for entry in links):
                    raise GithubPackageError('github-package-compose-command-conflict')
                verify_compose_version(operation['release']['version'])
            progress(row.repository, identifier, 'completed', local=local)
            return
    except (GithubPackageError, OSError, ValueError, KeyError):
        pass
    if operation['state'] != 'unknown':
        progress(row.repository, identifier, 'unknown', error='github-package-operation-unconfirmed')


def refresh_row(row, *, force=False):
    data = row.data
    checked = parse_datetime(data['checked_at']) if data.get('checked_at') else None
    if (not force and not data.get('refresh_pending') and data.get('lookup_revision') == LOOKUP_REVISION
            and checked and checked > timezone.now() - timedelta(minutes=15)):
        return
    updated = {'checked_at': timezone.now().isoformat(), 'lookup_revision': LOOKUP_REVISION,
               'refresh_pending': False, 'error': None}
    try:
        updated['local'] = local_state(row)
        if updated['local'] and not updated['local']['version']:
            updated['error'] = 'github-package-version-unavailable'
    except GithubPackageError as error:
        updated['error'] = str(error)
    except (OSError, ValueError, KeyError):
        updated['error'] = 'github-package-installation-invalid'
    try:
        remote = remote_release(row.repository, data['config'])
        if remote is None:
            raise GithubPackageError('github-package-asset-unavailable')
        updated['remote'] = remote
        if row.repository == 'wagoodman/dive':
            from .docker_package_adoption import DIVE_DEB_ASSET

            debian = read_release(row.repository, remote['tag'])
            updated['debian_remote'] = selected_release(
                {**data['config'], 'asset': DIVE_DEB_ASSET}, [debian], repository=row.repository)
        else:
            updated['debian_remote'] = None
    except GithubPackageError as error:
        updated['error'] = str(error)
    except (OSError, ValueError, KeyError, URLError):
        updated['error'] = 'github-package-refresh-unavailable'
    with transaction.atomic():
        current = GithubPackage.objects.select_for_update().get(pk=row.pk)
        if current.data == data:
            current.data = {**data, **updated}
            current.save(update_fields=['data'])
            return not updated['error']
    return False


def cycle(*, refresh_all=False):
    close_old_connections()
    try:
        if not writes_allowed():
            return
        ROOT.mkdir(mode=0o755, exist_ok=True)
        with (ROOT / 'worker.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return
            cleanup_downloads()
            seed()
            idle = []
            rows = list(GithubPackage.objects.exclude(data=None).order_by('repository'))
            for row in rows:
                operations = row.data.get('operations', [])
                if (operations and (operations[0].get('adoption') or operations[0].get('debian_install'))
                        and operations[0]['state'] in {'installing', 'removing'}):
                    progress(row.repository, operations[0]['id'], 'unknown',
                             error='github-package-operation-unconfirmed')
                elif operations and operations[0]['id'].startswith('catalog-') and operations[0]['state'] in {'installing', 'unknown'} and not operations[0].get('adoption'):
                    reconcile_catalog_install(row, operations[0])
                    idle.append(row)
                elif operations and operations[0]['state'] in PENDING:
                    perform(row, operations[0])
                else:
                    idle.append(row)
            if refresh_all and len(idle) == len(rows):
                return all([refresh_row(row, force=True) for row in idle])
            for row in sorted(idle, key=lambda row: not row.data.get('refresh_pending')):
                refresh_row(row)
    finally:
        close_old_connections()
