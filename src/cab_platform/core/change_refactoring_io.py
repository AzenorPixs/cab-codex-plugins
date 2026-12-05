"""Vérification et remise à zéro sous le compte propriétaire du projet."""

from contextlib import ExitStack
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

# Le service lance ce fichier en mode isolé.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from archive_retirement_io import FLAGS, fingerprint, mount_id


def directory(stack, parent, parts):
    for name in parts:
        parent = os.open(name, FLAGS, dir_fd=parent)
        stack.callback(os.close, parent)
    return parent


def move(source_parent, source, target_parent, target):
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    if rename(source_parent, os.fsencode(source), target_parent, os.fsencode(target), 1):
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


def snapshot(path, fd, task_lines):
    tasks = os.open('tasks.md', os.O_RDONLY | os.O_NOFOLLOW, dir_fd=fd)
    with os.fdopen(tasks, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 1024 * 1024:
            raise ValueError('refactoring-tasks-unsafe')
        raw = stream.read(1024 * 1024 + 1)
    lines = raw.decode('utf-8').splitlines(keepends=True)
    for number in task_lines:
        lines[number - 1], count = re.subn(r'^([ \t]*[-*+][ \t]+\[)[xX](\])', r'\g<1> \2',
                                           lines[number - 1], count=1)
        if count != 1:
            raise ValueError('refactoring-tasks-divergent')
    updated = ''.join(lines).encode()
    files = sorted((Path(base) / name).relative_to(path).as_posix()
                   for base, _, names in os.walk(path, followlinks=False) for name in names)
    return {'files': files, 'tasks_before': hashlib.sha256(raw).hexdigest(),
            'tasks_after': hashlib.sha256(updated).hexdigest()}, updated, info


def replace_tasks(fd, updated, info):
    with tempfile.NamedTemporaryFile(dir=f'/proc/self/fd/{fd}', prefix='.cab-tasks-', delete=False) as stream:
        name = Path(stream.name).name
        try:
            os.fchown(stream.fileno(), -1, info.st_gid)
            os.fchmod(stream.fileno(), stat.S_IMODE(info.st_mode) & 0o777)
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(name, 'tasks.md', src_dir_fd=fd, dst_dir_fd=fd)
        finally:
            try:
                os.unlink(name, dir_fd=fd)
            except FileNotFoundError:
                pass


def run(root, relative, target, task_lines, expected=None, remove=()):
    source = Path(root) / relative
    destination = Path(root) / target
    with ExitStack() as stack:
        root_fd = os.open('/', FLAGS)
        stack.callback(os.close, root_fd)
        parent = directory(stack, root_fd, source.parent.parts[1:])
        fd = directory(stack, parent, [source.name])
        tree = fingerprint(fd, mount_id(parent), writable=expected is not None)
        result, updated, info = snapshot(source, fd, task_lines)
        result['tree'] = tree
        if expected is None:
            return result
        if expected != result or not set(remove) <= set(result['files']):
            raise ValueError('refactoring-preview-stale')
        if source != destination and os.path.lexists(destination):
            raise ValueError('refactoring-target-present')
        for path in remove:
            parts = Path(path).parts
            if not parts or Path(path).is_absolute() or '..' in parts or '.' in parts:
                raise ValueError('refactoring-path-invalid')
            with ExitStack() as leaf:
                holder = directory(leaf, fd, parts[:-1])
                file_info = os.stat(parts[-1], dir_fd=holder, follow_symlinks=False)
                if not stat.S_ISREG(file_info.st_mode) or file_info.st_nlink != 1:
                    raise ValueError('refactoring-path-unsafe')
                os.unlink(parts[-1], dir_fd=holder)
                os.fsync(holder)
        replace_tasks(fd, updated, info)
        os.fsync(fd)
        if source != destination:
            target_parent = directory(stack, root_fd, destination.parent.parts[1:])
            move(parent, source.name, target_parent, destination.name)
            os.fsync(parent)
            os.fsync(target_parent)
        return {'reset': True}


if __name__ == '__main__':
    try:
        print(json.dumps(run(*json.load(sys.stdin))))
    except (OSError, ValueError, IndexError, StopIteration):
        sys.exit(2)
