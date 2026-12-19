"""Raccorde les changements de documents et d’inventaires locaux à PostgreSQL."""
import ctypes
import errno
import logging
import os
from pathlib import Path
import struct
from subprocess import TimeoutExpired
import time

from django.db import DatabaseError, close_old_connections

from .core.commands import Refused
from .core.models import Project
from .project_template_sync import generic_names, generic_revisions, reconcile_project
from .statistics_watch import STRUCTURE, WATCH_EVENTS

LOG = logging.getLogger(__name__)
EVENT = struct.Struct('iIII')
DIRECTORY = 0x40000000
IGNORED = 0x8000
OVERFLOW = 0x4000
ONLY_DIRECTORY = 0x01000000
NO_FOLLOW = 0x02000000
EXCLUDED = frozenset({
    '.git', '.hg', '.svn', '.cache', '.npm', 'logs', 'tmp', 'output', 'reports', 'dist', 'build',
    'openspec', 'PROMPTS', 'secrets', 'credentials', '.agents', '.opencode', '__pycache__',
    '.idea', '.vscode', '.stfolder',
})
INVENTORY_FILES = frozenset({
    'project.env', 'pyproject.toml', 'pyvenv.cfg', 'package.json', 'package-lock.json',
    'npm-shrinkwrap.json', 'pnpm-lock.yaml', 'yarn.lock', 'bun.lock', 'bun.lockb', 'METADATA',
})


def inventory_directories(root):
    for directory, children, files in os.walk(root, followlinks=False):
        path = Path(directory)
        parts = path.relative_to(root).parts
        yield path
        children[:] = [name for name in children if name not in EXCLUDED]
        if 'node_modules' in parts:
            index = parts.index('node_modules')
            library = parts[index + 1:]
            if library and (len(library) != 1 or not library[0].startswith('@')):
                children.clear()
        if 'pyvenv.cfg' in files:
            children[:] = [name for name in children if name in ('lib', 'lib64')]
        if path.name.endswith(('.dist-info', '.egg-info')):
            children.clear()


class Watcher:
    def __init__(self):
        self.lib = ctypes.CDLL(None, use_errno=True)
        self.fd = self.lib.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
        if self.fd < 0:
            raise OSError(ctypes.get_errno(), 'project-model-inotify-unavailable')
        self.watches = {}
        self.paths = {}
        self.projects = {}
        self.pending = {}
        self.names = {}
        self.revisions = None
        self.next_inventory = 0
        self.next_catchup = 0

    def close(self):
        os.close(self.fd)

    def schedule(self, project_id, now, inventory=False):
        previous = self.pending.get(project_id)
        self.pending[project_id] = (now + .25, inventory or bool(previous and previous[1]))

    def rebuild(self, now):
        projects = {key: Path(root) for key, root in Project.objects.filter(creation_state='READY')
                    .values_list('pk', 'root')}
        new = projects.keys() - self.projects.keys()
        removed = self.projects.keys() - projects.keys()
        self.projects = projects
        for key in new:
            self.schedule(key, now)
        for key in removed:
            self.pending.pop(key, None)
        desired = {}
        for key, root in projects.items():
            if not root.is_dir() or root.resolve() != root:
                continue
            for path in inventory_directories(root):
                desired[path] = (key, path == root)
        for path in self.paths.keys() - desired.keys():
            descriptor = self.paths.pop(path)
            self.watches.pop(descriptor, None)
            self.lib.inotify_rm_watch(self.fd, descriptor)
        for path in desired.keys() - self.paths.keys():
            wd = self.lib.inotify_add_watch(self.fd, os.fsencode(path),
                                           WATCH_EVENTS | ONLY_DIRECTORY | NO_FOLLOW)
            if wd < 0:
                code = ctypes.get_errno()
                if code in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP, errno.EACCES):
                    continue
                raise OSError(code, 'project-model-watch-unavailable')
            self.paths[path] = wd
            self.watches[wd] = (path, *desired[path])

    def observe_event(self, descriptor, mask, name, now):
        if mask & OVERFLOW:
            self.next_inventory = 0
            for project_id in self.projects:
                self.schedule(project_id, now, inventory=True)
            return
        if descriptor not in self.watches:
            return
        path, project_id, is_root = self.watches[descriptor]
        if mask & (IGNORED | 0x400 | 0x800):
            self.watches.pop(descriptor)
            self.paths.pop(path, None)
            if not mask & IGNORED:
                self.lib.inotify_rm_watch(self.fd, descriptor)
            self.next_inventory = 0
            self.schedule(project_id, now, inventory=True)
            return
        if name in INVENTORY_FILES or name == 'PKG-INFO':
            if name != 'project.env' or is_root:
                self.schedule(project_id, now, inventory=True)
        elif is_root and name in self.names:
            self.schedule(project_id, now)
        elif mask & DIRECTORY and mask & STRUCTURE and name not in EXCLUDED:
            self.next_inventory = 0
            if (name in ('node_modules', 'site-packages', 'dist-packages')
                    or name.endswith(('.dist-info', '.egg-info'))
                    or path.name == 'node_modules' or 'node_modules' in path.parts):
                self.schedule(project_id, now, inventory=True)

    def read_events(self, now):
        while True:
            try:
                data = os.read(self.fd, 262144)
            except BlockingIOError:
                return
            offset = 0
            while offset < len(data):
                descriptor, mask, _, size = EVENT.unpack_from(data, offset)
                offset += EVENT.size
                name = os.fsdecode(data[offset:offset + size].split(b'\0', 1)[0])
                offset += size
                self.observe_event(descriptor, mask, name, now)

    def tick(self):
        now = time.monotonic()
        if now >= self.next_inventory:
            self.rebuild(now)
            self.next_inventory = now + 30
        self.names = frozenset(generic_names().values())
        revisions = generic_revisions()
        if revisions != self.revisions or now >= self.next_catchup:
            for project_id in self.projects:
                if project_id not in self.pending:
                    self.schedule(project_id, now)
            self.revisions = revisions
            self.next_catchup = now + 60
        self.read_events(now)
        due = [(project_id, local) for project_id, (deadline, local) in self.pending.items()
               if deadline <= now]
        if not due:
            return
        # Un projet lent ne bloque pas la lecture de tous les événements en attente.
        project_id, local_changed = due[0]
        self.pending.pop(project_id)
        try:
            reconcile_project(project_id, revisions, local_changed=local_changed)
        except (DatabaseError, OSError, ValueError, Refused, RuntimeError, TimeoutExpired) as error:
            LOG.warning('Catalogue des modèles du projet indisponible', extra={'code': type(error).__name__})
            self.pending[project_id] = (now + 5, local_changed)


def run(stop):
    from .service_recovery import InotifyMonitor

    monitor = InotifyMonitor(Watcher, 'inotify-project-templates', 'Surveillance inotify Modèles de projet')
    try:
        while not stop.wait(.25):
            try:
                monitor.tick()
            except (DatabaseError, OSError, ValueError, Refused, RuntimeError, TimeoutExpired) as error:
                LOG.warning('Surveillance des modèles indisponible', extra={'code': type(error).__name__})
                close_old_connections()
                stop.wait(2)
    finally:
        monitor.close()
        close_old_connections()
