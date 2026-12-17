"""Stockage privé et vérification des sauvegardes de l’alignement."""
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile
from pathlib import Path
from types import SimpleNamespace

from .core import commands as c
from .paths import STATE, private_dir
from .session_delivery import _git

MAX_BYTES = 1024 ** 3
MAX_FILES = 20000


def _checksum(stream):
    stream.seek(0)
    return hashlib.file_digest(stream, 'sha256').hexdigest()


def _file_checksum(path):
    with path.open('rb') as stream:
        return _checksum(stream)


def _stream(command, options, env, output, data=None):
    completed = subprocess.run(command, cwd='/', env=env, input=data, stdout=output,
                               stderr=subprocess.PIPE, timeout=180, **options)
    c.require(completed.returncode == 0 and not completed.stderr and output.tell() <= MAX_BYTES,
              'git-alignment-recovery-capture-refused')
    output.flush()


def worktree_archive(checkout, options, env, output):
    _stream(['/usr/bin/tar', '--create', '--file=-', '--format=pax', '--sort=name',
             '--pax-option=delete=atime,delete=ctime', '--mtime=@0', '--one-file-system',
             '--hard-dereference', '--exclude=./.git', '--directory', checkout, '.'],
            options, env, output)
    return _checksum(output)


def index_path(source, options, env):
    result = _git(source, options, env, 'rev-parse', '--path-format=absolute', '--git-path', 'index')
    c.require(result.returncode == 0, 'git-alignment-recovery-index-unavailable')
    return os.fsdecode(result.stdout.rstrip(b'\n'))


def worktree_fingerprint(checkout, options, env):
    if not checkout:
        return None
    with tempfile.TemporaryFile() as archive, tempfile.TemporaryFile() as index:
        files = worktree_archive(checkout, options, env, archive)
        _stream(['/usr/bin/cat', '--', index_path(SimpleNamespace(root=checkout), options, env)],
                options, env, index)
        return {'files': files, 'index': _checksum(index)}


def _verify_files(archive, root):
    for member in archive:
        path = root / member.name
        info = path.lstat()
        if member.isdir():
            checked = stat.S_ISDIR(info.st_mode)
        elif member.issym():
            checked = stat.S_ISLNK(info.st_mode) and os.readlink(path) == member.linkname
        elif member.isfile():
            with archive.extractfile(member) as expected:
                checked = stat.S_ISREG(info.st_mode) and _file_checksum(path) == hashlib.file_digest(
                    expected, 'sha256').hexdigest()
        else:
            checked = False
        c.require(checked and (member.issym() or (info.st_mode & 0o777) == (member.mode & 0o777)),
                  'git-alignment-restore-files-unverified')


def _safe_member(member, destination):
    c.require('.git' not in Path(member.name).parts and
              (member.isdir() or member.issym() or (member.isfile() and not member.mode & 0o7000)),
              'git-alignment-recovery-file-unsupported')
    filtered = tarfile.data_filter(member, destination)
    return filtered.replace(mode=member.mode & 0o777) if not member.issym() else filtered


def _reconstruct(backup, restored, tip, env, has_worktree):
    restored.mkdir()
    target = SimpleNamespace(root=str(restored))
    bare = _git(target, {}, env, 'init', '--template=', '--object-format=' + ('sha256' if len(tip) == 64 else 'sha1'))
    c.require(bare.returncode == 0, 'git-alignment-restore-init-refused')
    with (backup / 'objects.pack').open('rb') as pack:
        verified = subprocess.run(['/usr/bin/git', '-C', target.root, 'index-pack', '--stdin', '--strict'],
                                  env=env, stdin=pack, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, timeout=180)
    c.require(verified.returncode == 0, 'git-alignment-restore-objects-unverified')
    c.require(_git(target, {}, env, 'update-ref', 'HEAD', tip).returncode == 0,
              'git-alignment-restore-reference-unverified')
    c.require(_git(target, {}, env, 'cat-file', '-e', tip + '^{commit}').returncode == 0,
              'git-alignment-restore-commit-unverified')
    if has_worktree:
        with tarfile.open(backup / 'files.tar') as archive:
            c.require(len(archive.getmembers()) <= MAX_FILES, 'git-alignment-recovery-file-limit')
            archive.extractall(restored, filter=_safe_member)
            _verify_files(archive, restored)
        shutil.copyfile(backup / 'index', restored / '.git' / 'index')
        index = _git(target, {}, env, 'ls-files', '--stage', '-z')
        c.require(index.returncode == 0 and hashlib.sha256(index.stdout).hexdigest() ==
                  (backup / 'index.sha256').read_text(encoding='ascii'),
                  'git-alignment-restore-index-unverified')
        objects = set()
        for entry in index.stdout.split(b'\0'):
            if entry:
                mode, oid, _ = entry.split(b'\t', 1)[0].split()
                c.require(mode != b'160000', 'git-alignment-restore-index-unverified')
                objects.add(oid)
        proof = _git(target, {}, env, 'cat-file', '--batch-check=%(objecttype)',
                     data=b''.join(oid + b'\n' for oid in sorted(objects)))
        c.require(proof.returncode == 0 and proof.stdout.splitlines() == [b'blob'] * len(objects),
                  'git-alignment-restore-index-unverified')
    else:
        c.require(_git(target, {}, env, 'reset', '--hard', tip).returncode == 0,
                  'git-alignment-restore-tree-unverified')


def _flush(directory):
    for root, dirs, files in os.walk(directory, topdown=False, followlinks=False):
        for file in files:
            path = Path(root) / file
            if not path.is_symlink():
                with path.open('rb') as stream:
                    os.fsync(stream.fileno())
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def storage(project):
    return private_dir(private_dir(STATE / 'alignment-recovery') / str(project.pk))


def capture(project, plan, options, env, backup_id):
    """Sauvegarde autonome incluant les blobs indexés absents des commits."""
    directory = storage(project)
    destination = directory / backup_id
    if destination.exists():
        return verify(project, backup_id, env)
    checkout, tip = plan['checkout'], plan['tip']
    source = SimpleNamespace(root=checkout or project.root)
    with tempfile.TemporaryDirectory(dir=directory, prefix='capture-') as name:
        backup = Path(name) / 'backup'
        backup.mkdir()
        objects = {tip}
        if checkout:
            listed = _git(source, options, env, 'ls-files', '--stage', '-z')
            c.require(listed.returncode == 0 and listed.stdout.count(b'\0') <= MAX_FILES,
                      'git-alignment-recovery-index-unavailable')
            for entry in listed.stdout.split(b'\0'):
                if entry:
                    mode, oid, _ = entry.split(b'\t', 1)[0].split()
                    c.require(mode != b'160000', 'git-alignment-recovery-submodule-protected')
                    objects.add(oid.decode('ascii'))
            for filename, produce in (
                    ('files.tar', lambda out: worktree_archive(checkout, options, env, out)),
                    ('index', lambda out: _stream(['/usr/bin/cat', '--', index_path(source, options, env)],
                                                  options, env, out))):
                with (backup / filename).open('w+b') as out:
                    produce(out)
            fingerprints = {'files': _file_checksum(backup / 'files.tar'), 'index': _file_checksum(backup / 'index')}
            c.require(fingerprints == plan['fingerprint'], 'git-alignment-guided-stale')
            (backup / 'index.sha256').write_text(hashlib.sha256(listed.stdout).hexdigest(), encoding='ascii')
        with (backup / 'objects.pack').open('wb') as out:
            _stream(['/usr/bin/git', '-C', source.root, 'pack-objects', '--stdout', '--revs', '--quiet'],
                    options, env, out, ('\n'.join(sorted(objects)) + '\n').encode('ascii'))
        restored = Path(name) / 'verification'
        _reconstruct(backup, restored, tip, env, bool(checkout))
        files = {path.name: _file_checksum(path) for path in backup.iterdir()}
        manifest = {'id': backup_id, 'tip': tip, 'checkout': bool(checkout), 'sha256': files}
        (backup / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
        _flush(backup)
        backup.rename(destination)
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return {'id': backup_id, 'verified': True, 'sha256': c.digest(manifest)}


def verify(project, backup_id, env, *, restore=False):
    directory = storage(project)
    backup = directory / backup_id
    c.require(backup.is_dir() and not backup.is_symlink(), 'git-alignment-recovery-unavailable')
    manifest = json.loads((backup / 'manifest.json').read_text(encoding='utf-8'))
    c.require(backup_id == manifest['id'] and
              all('/' not in name and _file_checksum(backup / name) == digest
                  for name, digest in manifest['sha256'].items()), 'git-alignment-recovery-unverified')
    result = {'id': backup_id, 'verified': True, 'sha256': c.digest(manifest)}
    if restore:
        destination = directory / (backup_id + '-restored')
        if not os.path.lexists(destination):
            with tempfile.TemporaryDirectory(dir=directory, prefix='restore-') as name:
                restored = Path(name) / 'worktree'
                _reconstruct(backup, restored, manifest['tip'], env, manifest['checkout'])
                _flush(restored)
                restored.rename(destination)
        c.require(destination.is_dir() and not destination.is_symlink(),
                  'git-alignment-recovery-unverified')
        result['worktree'] = str(destination)
    return result


def _purge_identity(path):
    info = path.lstat()
    c.require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid(),
              'git-alignment-recovery-purge-divergent')
    return {'device': info.st_dev, 'inode': info.st_ino}


def plan_purge(project, backup, env):
    backup_id = backup['id']
    c.require(re.fullmatch('[a-f0-9]{64}', backup_id), 'git-alignment-recovery-purge-divergent')
    path = storage(project) / backup_id
    identity = _purge_identity(path)
    c.require(verify(project, backup_id, env) == backup and _purge_identity(path) == identity,
              'git-alignment-recovery-purge-divergent')
    manifest_path = path / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    c.require(c.digest(manifest) == backup['sha256'], 'git-alignment-recovery-purge-divergent')
    return {**identity, 'files': {**manifest['sha256'], 'manifest.json': _file_checksum(manifest_path)}}


def _verify_purge_target(path, proof, *, partial):
    identity = {key: proof[key] for key in ('device', 'inode')}
    c.require(_purge_identity(path) == identity, 'git-alignment-recovery-purge-divergent')
    expected = proof['files']
    actual = {file.name: file for file in path.iterdir()}
    c.require(actual.keys() <= expected.keys() and (partial or actual.keys() == expected.keys())
              and all(stat.S_ISREG(file.lstat().st_mode) and _file_checksum(file) == expected[name]
                      for name, file in actual.items()), 'git-alignment-recovery-purge-divergent')


def purge(project, backup_id, proof):
    """Met de côté le seul dossier attesté pour pouvoir reprendre un effacement incomplet."""
    c.require(re.fullmatch('[a-f0-9]{64}', backup_id), 'git-alignment-recovery-purge-divergent')
    directory = storage(project)
    source = directory / backup_id
    pending = directory / (backup_id + '-purging')
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        c.require(shutil.rmtree.avoids_symlink_attacks, 'git-alignment-recovery-purge-unsupported')
        if os.path.lexists(source):
            c.require(not os.path.lexists(pending), 'git-alignment-recovery-purge-divergent')
            _verify_purge_target(source, proof, partial=False)
            source.rename(pending)
            os.fsync(fd)
        if os.path.lexists(pending):
            _verify_purge_target(pending, proof, partial=True)
            shutil.rmtree(pending.name, dir_fd=fd)
        os.fsync(fd)
        c.require(not os.path.lexists(source) and not os.path.lexists(pending),
                  'git-alignment-recovery-purge-unconfirmed')
    finally:
        os.close(fd)
