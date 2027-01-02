"""Confirmed adoption of the known Compose and Dive host installations."""

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile

from django.db import connection

from . import apt_packages as apt, apt_sources as source, github_packages as github

DIVE = 'wagoodman/dive'
DIVE_LOCAL = Path('/usr/local/bin/dive')
DIVE_SYSTEM = Path('/usr/bin/dive')
DIVE_DEB_ASSET = 'dive_{version}_linux_{debian_arch}.deb'
REPOSITORIES = frozenset((github.COMPOSE_REPOSITORY, DIVE))


def package_owner(path):
    result = subprocess.run(['/usr/bin/dpkg-query', '-S', '--', str(path)],
                            capture_output=True, text=True, timeout=5, check=False,
                            env={'LC_ALL': 'C.UTF-8', 'PATH': '/usr/bin:/bin'})
    if (result.returncode == 1 and not result.stdout
            and result.stderr.strip() == f'dpkg-query: no path found matching pattern {path}'):
        return None
    lines = result.stdout.splitlines()
    if result.returncode or len(lines) != 1:
        raise github.GithubPackageError('github-package-local-conflict')
    owner, separator, destination = lines[0].partition(': ')
    if not separator or destination != str(path):
        raise github.GithubPackageError('github-package-local-conflict')
    return owner


def identity(path):
    info = path.lstat()
    return [info.st_dev, info.st_ino, info.st_uid, info.st_gid, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns, info.st_nlink]


def trusted_binary(path):
    path_info = path.lstat()
    parent = path.parent.stat()
    if (path.parent.resolve() != path.parent or parent.st_uid != os.geteuid()
            or parent.st_mode & 0o022 or not stat.S_ISREG(path_info.st_mode)
            or path_info.st_uid != os.geteuid() or path_info.st_mode & 0o7002
            or (path_info.st_mode & 0o020 and (path_info.st_uid, path_info.st_gid) != (0, 0))
            or path_info.st_nlink != 1 or not path_info.st_mode & 0o111):
        raise github.GithubPackageError('github-package-local-conflict')
    return identity(path)


def observe(repo, binary):
    if repo not in REPOSITORIES:
        return None
    locations = ((github.COMPOSE_LOCAL, github.COMPOSE_SYSTEM)
                 if repo == github.COMPOSE_REPOSITORY else (DIVE_LOCAL, DIVE_SYSTEM))
    if binary not in locations:
        return None
    owner = package_owner(binary)
    if owner:
        if repo == DIVE and binary == DIVE_SYSTEM and apt.normalized(owner) == 'dive':
            version = apt.installed().get('dive')
            if version:
                return {'kind': 'debian', 'path': str(binary), 'package': 'dive',
                        'version': version, 'owner': owner, 'identity': trusted_binary(binary)}
        raise github.GithubPackageError('github-package-local-conflict')
    snapshot = {'kind': 'binary', 'path': str(binary), 'identity': trusted_binary(binary)}
    if repo == github.COMPOSE_REPOSITORY and binary == github.COMPOSE_LOCAL:
        alias = github.COMPOSE_SYSTEM
        parent = alias.parent.stat()
        if (alias.parent.resolve() != alias.parent or parent.st_uid != os.geteuid()
                or parent.st_mode & 0o022 or package_owner(alias)):
            raise github.GithubPackageError('github-package-local-conflict')
        if os.path.lexists(alias):
            if (not github.link_points_to(alias, binary)
                    or alias.lstat().st_uid != os.geteuid()):
                raise github.GithubPackageError('github-package-local-conflict')
            snapshot['alias'] = identity(alias)
        else:
            snapshot['alias'] = None
    return snapshot


def fingerprint(snapshot, asset=None):
    if not snapshot:
        return asset
    value = json.dumps([snapshot, asset], sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(value.encode()).hexdigest()


def require_current(repo, snapshot):
    try:
        current = observe(repo, Path(snapshot['path']))
    except (OSError, apt.AptError, subprocess.SubprocessError) as error:
        raise github.GithubPackageError('github-package-local-changed') from error
    if current != snapshot:
        raise github.GithubPackageError('github-package-local-changed')


def change_binary(repo, snapshot, replacement=None, version=None):
    """Apply a confirmed local change and restore it if validation fails."""
    path = Path(snapshot['path'])
    alias = github.COMPOSE_SYSTEM if 'alias' in snapshot else None
    alias_changed = binary_changed = False
    with tempfile.TemporaryDirectory(prefix='.cab-adopt-', dir=path.parent) as scratch:
        backup = Path(scratch) / 'previous'
        candidate = Path(scratch) / 'candidate'
        if replacement is not None:
            shutil.copyfile(replacement, candidate)
            os.chmod(candidate, stat.S_IMODE(path.stat().st_mode))
            os.chown(candidate, path.stat().st_uid, path.stat().st_gid)
        require_current(repo, snapshot)
        try:
            if replacement is None:
                if alias and snapshot['alias']:
                    alias.unlink()
                    alias_changed = True
                os.replace(path, backup)
                binary_changed = True
                if os.path.lexists(path) or alias and os.path.lexists(alias):
                    raise github.GithubPackageError('github-package-local-changed')
            else:
                shutil.copy2(path, backup)
                os.chown(backup, path.stat().st_uid, path.stat().st_gid)
                require_current(repo, snapshot)
                os.replace(candidate, path)
                binary_changed = True
                if alias and not snapshot['alias']:
                    alias.symlink_to(path)
                    alias_changed = True
                command = alias or path
                observed = github.probe_version(command)
                if observed != version:
                    raise github.GithubPackageError('github-package-adopted-version-unverified')
        except (OSError, ValueError):
            if binary_changed:
                os.replace(backup, path)
            if alias_changed:
                if replacement is None:
                    alias.symlink_to(path)
                elif github.link_points_to(alias, path):
                    alias.unlink()
            raise


@contextmanager
def apt_worker_lock():
    """Serialize with the CAB APT worker; a busy worker leaves this receipt queued."""
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_try_advisory_lock(%s)', [apt.WORKER_LOCK])
        acquired, = cursor.fetchone()
        try:
            yield acquired
        finally:
            if acquired:
                cursor.execute('SELECT pg_advisory_unlock(%s)', [apt.WORKER_LOCK])


def require_dive_absent():
    if apt.installed().get('dive') or any(os.path.lexists(path) for path in (DIVE_LOCAL, DIVE_SYSTEM)):
        raise github.GithubPackageError('github-package-local-changed')


def debian_operation(snapshot, action, artifact=None, asset=None):
    if action == 'install':
        require_dive_absent()
    else:
        require_current(DIVE, snapshot)
    if action == 'uninstall':
        targets = ['dive']
        expected = [{'action': 'Remv', 'package': 'dive', 'version': None}]
        expected_version = None
    else:
        arch = source.run(['/usr/bin/dpkg', '--print-architecture']).strip()
        fields = source.run(['/usr/bin/dpkg-deb', '--show',
                             '--showformat=${Package}\t${Version}\t${Architecture}', str(artifact)])
        name, separator, rest = fields.partition('\t')
        expected_version, separator2, package_arch = rest.partition('\t')
        upstream = expected_version.split(':')[-1].split('-')[0]
        if (not separator or not separator2 or name != 'dive' or package_arch != arch
                or not apt.VERSION.fullmatch(expected_version)
                or github.stable_version(upstream) != github.stable_version(asset['version'])):
            raise github.GithubPackageError('github-package-debian-asset-invalid')
        if action == 'update':
            try:
                source.run(['/usr/bin/dpkg', '--compare-versions', expected_version, 'gt', snapshot['version']])
            except apt.AptError as error:
                raise github.GithubPackageError('github-package-debian-version-not-newer') from error
        targets = [str(artifact)]
        expected = [{'action': 'Inst', 'package': 'dive', 'version': expected_version}]
    changes = apt.simulate(action, targets)
    normalized = [{**change, 'package': apt.normalized(change['package'])} for change in changes]
    if normalized != expected:
        raise github.GithubPackageError('github-package-debian-plan-changed')
    if action == 'install':
        require_dive_absent()
    else:
        require_current(DIVE, snapshot)
    apt.execute_package({'action': action, 'targets': targets, 'changes': changes})
    if apt.installed().get('dive') != expected_version:
        raise github.GithubPackageError('github-package-debian-effect-unconfirmed')
    if action != 'uninstall' and (apt.normalized(package_owner(DIVE_SYSTEM) or '') != 'dive'
                                 or github.probe_version(DIVE_SYSTEM) != asset['version']):
        raise github.GithubPackageError('github-package-debian-effect-unconfirmed')
