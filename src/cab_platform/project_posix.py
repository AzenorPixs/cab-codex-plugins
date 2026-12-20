"""Maintain POSIX attributes inside the explicitly administered roots."""
from contextlib import contextmanager, ExitStack
import ctypes
from dataclasses import dataclass
from datetime import datetime, timezone
import errno
import logging
import os
from pathlib import Path
import re
import select
from secrets import randbelow
import stat
import struct
import subprocess
import time
from uuid import UUID, uuid4

LOG = logging.getLogger(__name__)
DEFAULTS = {
    'projects_directory_mode': '2770',
    'projects_executable_mode': '0770',
    'projects_file_mode': '0660',
    'projects_executable_extensions': '.sh,.bash',
}
ROOTS = ('development_tools_root', 'projects_root')
ENTRY = struct.Struct('iIII')
ATTRIBUTES = 0x004 | 0x008
ARRIVAL = 0x080 | 0x100
DEPARTURE = 0x040 | 0x200
SELF = 0x400 | 0x800 | 0x2000
OVERFLOW = 0x4000
IGNORED = 0x8000
DIRECTORY = 0x40000000
ONLY_DIRECTORY = 0x01000000
WATCH_MASK = ATTRIBUTES | ARRIVAL | DEPARTURE | SELF | ONLY_DIRECTORY
PATH_FLAGS = os.O_PATH | os.O_CLOEXEC | os.O_NOFOLLOW
MISSING = {errno.ENOENT, errno.ENOTDIR, errno.ELOOP, errno.ESTALE}
PRIVATE = {
    '.git', '.ssh', '.gnupg', '.codex', '.opencode', '.pki', '.password-store',
    'secrets', 'credentials',
}
SENSITIVE = re.compile(
    r'(?:.*\.env(?:\..*)?|id_rsa|id_ed25519|credentials\.(?:json|yaml)|'
    r'secrets\.(?:json|yaml)|.*\.(?:pem|key|p12|pfx))\Z', re.IGNORECASE,
)


def settings(values):
    """Validate octal text and normalize the comma-separated suffixes."""
    result = {key: values.get(key, default) for key, default in DEFAULTS.items()}
    for key in ('projects_directory_mode', 'projects_executable_mode', 'projects_file_mode'):
        if not isinstance(result[key], str) or not re.fullmatch('[0-7]{4}', result[key]):
            raise ValueError('projects-posix-mode-invalid')
    directory = int(result['projects_directory_mode'], 8)
    executable = int(result['projects_executable_mode'], 8)
    regular = int(result['projects_file_mode'], 8)
    if directory & 0o4000 or executable & 0o7000 or regular & 0o7000:
        raise ValueError('projects-posix-special-mode-invalid')
    if not executable & 0o111 or regular & 0o111:
        raise ValueError('projects-posix-execution-mode-invalid')
    extensions = result['projects_executable_extensions']
    if not isinstance(extensions, str) or len(extensions) > 4096:
        raise ValueError('projects-posix-extensions-invalid')
    parts = [part.strip() for part in extensions.split(',')] if extensions.strip() else []
    if any(not re.fullmatch(r'\.[A-Za-z0-9][A-Za-z0-9_.+-]{0,62}', part) for part in parts):
        raise ValueError('projects-posix-extensions-invalid')
    result['projects_executable_extensions'] = ','.join(dict.fromkeys(parts))
    return result


def independent_roots(paths):
    candidates = sorted(set(paths), key=lambda path: (len(path.parts), path))
    roots = []
    for path in candidates:
        if path.parts[0:1] != ('/',) or len(path.parts) < 2 or '..' in path.parts:
            raise ValueError('projects-posix-root-invalid')
        if not any(path.is_relative_to(root) for root in roots):
            roots.append(path)
    return tuple(roots)


@dataclass(frozen=True)
class Policy:
    roots: tuple[Path, ...]
    uid: int
    gid: int
    directory_mode: int
    executable_mode: int
    file_mode: int
    extensions: tuple[str, ...]

    def identity(self):
        return [list(map(str, self.roots)), self.uid, self.gid, self.directory_mode,
                self.executable_mode, self.file_mode, list(self.extensions)]


def policy_from_config(cfg):
    # Existing paths were configured for creation, before recursive maintenance existed.
    if not isinstance(cfg, dict) or not cfg.get('initialized') or not DEFAULTS.keys() <= cfg.keys():
        return None
    from .projects import project_accounts, project_values

    values = project_values(cfg)
    roots = independent_roots(Path(values[key]) for key in ROOTS if key in cfg)
    if not roots:
        return None
    user, group = project_accounts(values)
    extensions = values['projects_executable_extensions']
    return Policy(roots, user.pw_uid, group.gr_gid, int(values['projects_directory_mode'], 8),
                  int(values['projects_executable_mode'], 8), int(values['projects_file_mode'], 8),
                  tuple(extensions.split(',')) if extensions else ())


def private_name(name):
    return name in PRIVATE or SENSITIVE.fullmatch(name) is not None


def fd_path(fd):
    return f'/proc/self/fd/{fd}'


def mount_id(fd):
    with open(f'/proc/self/fdinfo/{fd}', encoding='ascii') as info:
        for line in info:
            if line.startswith('mnt_id:'):
                return int(line.split()[1])
    raise OSError(errno.ENOTSUP, 'mount identity unavailable')


@contextmanager
def entry_at(root, path):
    """Open by directory descriptor, keeping final links opaque."""
    with ExitStack() as stack:
        def opened(name, parent=None, *, directory=False):
            flags = PATH_FLAGS | (os.O_DIRECTORY if directory else 0)
            descriptor = os.open(name, flags, dir_fd=parent)
            stack.callback(os.close, descriptor)
            return descriptor

        fd = opened('/', directory=True)
        for part in root.parts[1:]:
            fd = opened(part, fd, directory=True)
        root_mount = mount_id(fd)
        for part in path.relative_to(root).parts:
            if private_name(part):
                yield None
                return
            fd = opened(part, fd)
            if mount_id(fd) != root_mount:
                yield None
                return
        yield fd


def file_mode(policy, name, current, tracked):
    if name.endswith(policy.extensions):
        return 0o770
    if tracked is None:
        return None
    executable = bool(current & 0o111) if tracked is False else tracked == '100755'
    return policy.executable_mode if executable else policy.file_mode


def apply_mode(fd, path, info, policy, mode):
    if os.readlink(fd_path(fd)) != os.fspath(path):
        return
    if (info.st_uid, info.st_gid) != (policy.uid, policy.gid):
        os.chown(fd_path(fd), policy.uid, policy.gid)
        info = os.fstat(fd)
    if mode is not None and stat.S_IMODE(info.st_mode) != mode:
        os.chmod(fd_path(fd), mode)


def git(repo, policy, *args):
    env = {
        'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'GIT_OPTIONAL_LOCKS': '0',
        'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
        'GIT_TERMINAL_PROMPT': '0',
    }
    identity = {}
    if os.geteuid() == 0:
        uid = policy.uid
        gid = policy.gid
        if uid == 0:
            owner = repo.stat(follow_symlinks=False)
            uid, gid = owner.st_uid, owner.st_gid
        identity = {'user': uid, 'group': gid, 'extra_groups': ()}
    return subprocess.run(
        ['/usr/bin/git', '-c', f'safe.directory={repo}', '-c', 'core.fsmonitor=false',
         '-C', os.fspath(repo), *args],
        env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        check=True, timeout=10, **identity,
    ).stdout


def index_signature(path):
    try:
        info = path.stat()
        return (info.st_dev, info.st_ino, info.st_ctime_ns, info.st_size)
    except FileNotFoundError:
        return None


def index_entries(output):
    entries = {}
    for entry in output.split(b'\0'):
        if entry:
            header, name = entry.split(b'\t', 1)
            mode, _, stage = header.split()
            entries[os.fsdecode(name)] = (
                mode.decode('ascii') if stage == b'0' and mode in (b'100644', b'100755')
                else None
            )
    return entries


class Index:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy
        self.path = None
        self.signature = None
        self.entries = None

    def refresh(self):
        previous = self.entries
        try:
            if self.path is None:
                root = git(self.repo, self.policy, 'rev-parse', '--show-toplevel')
                if Path(os.fsdecode(root.removesuffix(b'\n'))) != self.repo:
                    raise ValueError('wrong Git worktree')
                raw = git(self.repo, self.policy, 'rev-parse', '--path-format=absolute', '--git-path', 'index')
                self.path = Path(os.fsdecode(raw.removesuffix(b'\n')))
            signature = index_signature(self.path)
            if previous is not None and signature == self.signature:
                return ()
            entries = index_entries(git(self.repo, self.policy, 'ls-files', '--stage', '-z'))
            if index_signature(self.path) != signature:
                raise ValueError('Git index changed while reading')
            self.entries, self.signature = entries, signature
        except (OSError, ValueError, subprocess.SubprocessError):
            self.path = None
            self.entries = None
            return ()
        if previous is None:
            return None
        return tuple(name for name in previous.keys() | entries.keys()
                     if previous.get(name, False) != entries.get(name, False))

    def mode(self, path):
        return None if self.entries is None else self.entries.get(path.relative_to(self.repo).as_posix(), False)


class Watcher:
    def __init__(self, policy, stop):
        self.policy = policy
        self.stop = stop
        self.lib = ctypes.CDLL(None, use_errno=True)
        self.fd = self.lib.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
        if self.fd < 0:
            raise OSError(ctypes.get_errno(), 'project POSIX watch unavailable')
        self.watches = {}
        self.paths = {}
        self.indexes = {}
        self.rescan = False
        self.errors = set()

    def close(self):
        os.close(self.fd)

    def root_for(self, path):
        return next((root for root in self.policy.roots if path.is_relative_to(root)), None)

    def watch(self, path, fd):
        if path in self.paths:
            return
        descriptor = self.lib.inotify_add_watch(self.fd, os.fsencode(fd_path(fd)), WATCH_MASK)
        if descriptor < 0:
            self.errors.add(ctypes.get_errno())
            return
        old = self.watches.get(descriptor)
        if old is not None:
            self.paths.pop(old, None)
        self.paths[path] = descriptor
        self.watches[descriptor] = path

    def forget(self, path):
        for watched, descriptor in tuple(self.paths.items()):
            if watched.is_relative_to(path):
                self.paths.pop(watched)
                self.watches.pop(descriptor, None)
                self.lib.inotify_rm_watch(self.fd, descriptor)
        for repo in tuple(self.indexes):
            if repo.is_relative_to(path):
                del self.indexes[repo]

    def repo_at(self, path, fd):
        try:
            marker = os.stat('.git', dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            self.indexes.pop(path, None)
            return
        if stat.S_ISDIR(marker.st_mode) or stat.S_ISREG(marker.st_mode):
            if path not in self.indexes:
                index = self.indexes[path] = Index(path, self.policy)
                index.refresh()

    def tracked_mode(self, root, path):
        for parent in path.parents:
            if not parent.is_relative_to(root):
                break
            if parent in self.indexes:
                return self.indexes[parent].mode(path)
        return False

    def handle(self, root, path, *, repair, descend):
        with entry_at(root, path) as fd:
            if fd is None:
                return ()
            info = os.fstat(fd)
            if stat.S_ISDIR(info.st_mode):
                self.watch(path, fd)
                self.repo_at(path, fd)
                if repair:
                    apply_mode(fd, path, info, self.policy, self.policy.directory_mode)
                if descend:
                    with os.scandir(fd_path(fd)) as entries:
                        return tuple(path / entry.name for entry in entries
                                     if not private_name(entry.name)
                                     and (repair or entry.is_dir(follow_symlinks=False)))
            elif repair and stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                tracked = self.tracked_mode(root, path)
                apply_mode(fd, path, info, self.policy,
                           file_mode(self.policy, path.name, info.st_mode, tracked))
        return ()

    def scan(self, root, path, *, repair, descend):
        pending = [path]
        while pending and not self.stop.is_set():
            item = pending.pop()
            try:
                pending.extend(self.handle(root, item, repair=repair, descend=descend))
            except OSError as error:
                if error.errno not in MISSING:
                    self.errors.add(error.errno)

    def index_changes(self):
        for repo, index in tuple(self.indexes.items()):
            root = self.root_for(repo)
            if root is None:
                continue
            changes = index.refresh()
            if changes is None:
                self.scan(root, repo, repair=True, descend=True)
                continue
            for name in changes:
                path = Path(name)
                if path.is_absolute() or '..' in path.parts:
                    continue
                self.scan(root, repo / path, repair=True, descend=False)

    def observe(self, wd, mask, name):
        if mask & OVERFLOW:
            self.rescan = True
            return
        parent = self.watches.get(wd)
        if parent is None:
            return
        if mask & (SELF | IGNORED):
            self.forget(parent)
            self.rescan = True
            return
        root = self.root_for(parent)
        path = parent / name if name else parent
        if name == '.git':
            if mask & (ARRIVAL | DEPARTURE):
                self.forget(parent)
                self.scan(root, parent, repair=True, descend=True)
            return
        if private_name(name):
            return
        if mask & DEPARTURE and mask & DIRECTORY:
            self.forget(path)
        if mask & (ARRIVAL | ATTRIBUTES):
            self.scan(root, path, repair=True, descend=bool(mask & ARRIVAL and mask & DIRECTORY))

    def read_events(self, timeout):
        if not select.select([self.fd], [], [], timeout)[0]:
            return
        try:
            data = os.read(self.fd, 262144)
        except BlockingIOError:
            return
        offset = 0
        while offset < len(data) and not self.stop.is_set():
            wd, mask, _, size = ENTRY.unpack_from(data, offset)
            offset += ENTRY.size
            name = os.fsdecode(data[offset:offset + size].partition(b'\0')[0])
            offset += size
            self.observe(wd, mask, name)

    def reconcile(self, repair):
        for root in self.policy.roots:
            self.scan(root, root, repair=repair, descend=True)


def daily_key(policy, now):
    return {'date': now.date().isoformat(), 'policy': policy.identity()}


ACTIVE_PASSES = {'queued', 'running'}


def maintenance_state():
    from .paths import STATE, read_json

    journal = STATE / 'project-posix-maintenance.json'
    return journal, read_json(journal, {})


def configured_policy():
    from .paths import config

    return policy_from_config(config())


def refresh_view(policy, state):
    job = state.get('job')
    public_job = {key: job[key] for key in ('request_id', 'state', 'origin')} if job else None
    return {'available': policy is not None, 'job': public_job}


def refresh_status():
    return refresh_view(configured_policy(), maintenance_state()[1])


def request_refresh(request_id):
    from .administration import configuration_lock
    from .core.commands import Refused, require
    from .paths import atomic_json

    try:
        request_id = str(UUID(request_id))
    except (ValueError, TypeError, AttributeError):
        raise Refused('projects-posix-request-invalid', 400) from None
    with configuration_lock():
        policy = configured_policy()
        require(policy is not None, 'projects-posix-policy-required', 409)
        journal, state = maintenance_state()
        job = state.get('job')
        if not job or (job['state'] not in ACTIVE_PASSES and job['request_id'] != request_id):
            job = {'request_id': request_id, 'state': 'queued', 'origin': 'manual',
                   'policy': policy.identity(), 'daily': None}
            state = {**state, 'job': job}
            atomic_json(journal, state)
        return refresh_view(policy, state)


def claim_pass(policy, now):
    from .administration import configuration_lock
    from .paths import atomic_json

    with configuration_lock():
        journal, previous = maintenance_state()
        state = dict(previous)
        job = state.get('job')
        active = job is not None and job['state'] in ACTIVE_PASSES
        if active and (policy is None or job['policy'] != policy.identity()):
            state['job'] = {**job, 'state': 'superseded'}
            active = False
        if policy is not None:
            key = daily_key(policy, now)
            slot = state.get('schedule', {})
            if slot.get('date') != key['date']:
                slot = {'date': key['date'], 'second': randbelow(86400)}
                state['schedule'] = slot
            elapsed = now.hour * 3600 + now.minute * 60 + now.second
            due = elapsed >= slot['second'] and any(state.get(field) != value for field, value in key.items())
            if active or due:
                if not active:
                    job = {'request_id': str(uuid4()), 'origin': 'automatic',
                           'policy': policy.identity(), 'daily': None}
                state['job'] = {**job, 'state': 'running', 'daily': key if due else job['daily']}
                atomic_json(journal, state)
                return state['job']
        if previous != state:
            atomic_json(journal, state)
    return None


def finish_pass(job, *, partial):
    from .administration import configuration_lock
    from .paths import atomic_json

    with configuration_lock():
        journal, state = maintenance_state()
        if state.get('job') != job:
            return
        if job['daily'] is not None:
            state.update(job['daily'])
        state['job'] = {**job, 'state': 'partial' if partial else 'completed'}
        atomic_json(journal, state)


def run(stop):
    from .core.commands import Refused

    watcher = None
    next_tick = 0
    try:
        while not stop.is_set():
            if time.monotonic() >= next_tick:
                next_tick = time.monotonic() + 1
                try:
                    policy = configured_policy()
                except (OSError, ValueError, Refused, TypeError) as error:
                    LOG.warning('project POSIX policy unavailable', extra={'code': type(error).__name__})
                    policy = None
                if watcher is not None and watcher.policy != policy:
                    watcher.close()
                    watcher = None
                created = watcher is None and policy is not None
                if created:
                    watcher = Watcher(policy, stop)
                job = claim_pass(policy, datetime.now(timezone.utc))
                if watcher is not None:
                    missing_root = any(root not in watcher.paths and root.is_dir() for root in policy.roots)
                    watcher.index_changes()
                    if created or job or watcher.rescan or missing_root:
                        repair = bool(job) or watcher.rescan or (missing_root and not created)
                        watcher.rescan = False
                        watcher.reconcile(repair)
                        if job and not stop.is_set():
                            unavailable = any(root not in watcher.paths for root in policy.roots)
                            finish_pass(job, partial=bool(watcher.errors) or unavailable)
                    if watcher.errors:
                        LOG.warning('project POSIX entries unavailable',
                                    extra={'code': ','.join(map(str, sorted(watcher.errors)))})
                        watcher.errors.clear()
            if watcher is None:
                stop.wait(1)
            else:
                watcher.read_events(max(0, next_tick - time.monotonic()))
    finally:
        if watcher is not None:
            watcher.close()
