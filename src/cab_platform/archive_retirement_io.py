"""Contrôle et retrait d’une archive OpenSpec sous son compte POSIX."""
from contextlib import ExitStack
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys


FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
ARCHIVE = re.compile(r'openspec/changes/archive/(\d{4}-\d{2}-\d{2})-([A-Za-z0-9][A-Za-z0-9_.:-]{0,199})')


def archive_slug(relative):
    match = ARCHIVE.fullmatch(relative) if isinstance(relative, str) else None
    if not match:
        raise ValueError('archive-path-invalid')
    date.fromisoformat(match[1])
    return match[2]


def mount_id(fd):
    with open(f'/proc/self/fdinfo/{fd}') as info:
        return next(line for line in info if line.startswith('mnt_id:'))


def identity(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns, info.st_uid, info.st_gid]


def fingerprint(fd, mount, *, writable=False):
    items = []
    def visit(directory, prefix):
        if len(items) >= 20_000 or len(prefix) > 40 or mount_id(directory) != mount:
            raise ValueError('archive-tree-unsafe')
        if writable and not os.access('.', os.W_OK | os.X_OK, dir_fd=directory):
            raise ValueError('archive-tree-unsafe')
        with os.scandir(directory) as entries:
            names = sorted(entry.name for entry in entries)
        for name in names:
            info = os.stat(name, dir_fd=directory, follow_symlinks=False)
            path = prefix + [name]
            items.append([path, identity(info)])
            if len(items) > 20_000:
                raise ValueError('archive-tree-unsafe')
            if stat.S_ISDIR(info.st_mode):
                child = os.open(name, FLAGS, dir_fd=directory)
                try:
                    if not os.path.samestat(info, os.fstat(child)):
                        raise ValueError('archive-tree-changed')
                    visit(child, path)
                finally:
                    os.close(child)
            elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('archive-tree-unsafe')
    visit(fd, [])
    raw = json.dumps([identity(os.fstat(fd)), items], ensure_ascii=True).encode()
    return hashlib.sha256(raw).hexdigest()


def run(root, relative, remove=None):
    archive_slug(relative)
    path = Path(root) / relative
    if not path.is_absolute():
        raise ValueError('archive-path-invalid')
    with ExitStack() as stack:
        parent = os.open('/', FLAGS)
        stack.callback(os.close, parent)
        for component in path.parent.parts[1:]:
            parent = os.open(component, FLAGS, dir_fd=parent)
            stack.callback(os.close, parent)
        archive = os.open(path.name, FLAGS, dir_fd=parent)
        stack.callback(os.close, archive)
        mount = mount_id(parent)
        with open('/proc/self/mountinfo') as mounts:
            for line in mounts:
                mounted = re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), line.split()[4])
                if Path(mounted).is_relative_to(path):
                    raise ValueError('archive-tree-unsafe')
        digest = fingerprint(archive, mount, writable=remove is not None)
        if remove is None:
            return {'digest': digest}
        if digest != remove['expected'] or not os.path.samestat(
                os.fstat(archive), os.stat(path.name, dir_fd=parent, follow_symlinks=False)):
            raise ValueError('archive-preview-stale')
        if not os.access('.', os.W_OK | os.X_OK, dir_fd=parent) or not shutil.rmtree.avoids_symlink_attacks:
            raise ValueError('archive-tree-unsafe')
        quarantine = '.cab-archive-retirement-' + remove['slot']
        os.mkdir(quarantine, mode=0o700, dir_fd=parent)
        temporary = os.open(quarantine, FLAGS, dir_fd=parent)
        stack.callback(os.close, temporary)
        os.rename(path.name, 'archive', src_dir_fd=parent, dst_dir_fd=temporary)
        if not os.path.samestat(os.fstat(archive), os.stat('archive', dir_fd=temporary, follow_symlinks=False)):
            raise RuntimeError('archive-retirement-uncertain')
        os.fsync(parent)
        shutil.rmtree('archive', dir_fd=temporary)
        os.rmdir(quarantine, dir_fd=parent)
        os.fsync(parent)
        return {'removed': not path.exists()}


if __name__ == '__main__':
    data = json.load(sys.stdin)
    try:
        print(json.dumps(run(*data)))
    except (ValueError, StopIteration):
        sys.exit(2)
    except OSError:
        sys.exit(3)
