"""Recette des réglages et du moteur de maintenance POSIX."""
from contextlib import nullcontext
from dataclasses import replace
from datetime import datetime, timezone
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
from threading import Event
import time
import unittest
from unittest.mock import Mock, patch

SOURCE = Path(__file__).resolve().parents[1]
# TED qualifie le runtime effectivement déployé, même après le report des sources.
sys.path.insert(0, '/usr/lib/cab/python' if os.environ.get('CAB_TEST_DEPLOYMENT') else str(SOURCE))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import administration, project_posix as posix, projects
from cab_platform.core.commands import Refused


class ProjectPosixSettingsTests(unittest.TestCase):
    def test_defaults_are_compatible_with_old_json(self):
        values = projects.project_values({})
        self.assertEqual({key: values[key] for key in posix.DEFAULTS}, {
            'projects_directory_mode': '2770',
            'projects_executable_mode': '0770',
            'projects_file_mode': '0660',
            'projects_executable_extensions': '.sh,.bash',
        })
        self.assertIsNone(posix.policy_from_config({
            'initialized': True, 'development_tools_root': '/home/devops',
        }))

    def test_save_maintains_revision_and_projects_effective_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            user = __import__('pwd').getpwuid(os.getuid()).pw_name
            group = __import__('grp').getgrgid(os.getgid()).gr_name
            current = {'initialized': True, 'development_tools_root': directory,
                       'projects_root': directory, 'projects_user': user, 'projects_group': group}
            original_revision = administration.project_snapshot(current)[1]
            data = {**posix.DEFAULTS, 'projects_directory_mode': '2750',
                    'projects_executable_extensions': ' .sh, .bash,.sh '}
            saved = dict(current)

            def write(path, value):
                if path == administration.CONFIG:
                    saved.update(value)

            project = Mock(side_effect=lambda values, revision: {
                'configuration': values, 'revision': revision,
            })
            with patch.object(administration, 'configuration_lock', side_effect=nullcontext), \
                 patch.object(administration, 'read_json', side_effect=lambda _path: dict(saved)), \
                 patch.object(administration, 'config', side_effect=lambda: dict(saved)), \
                 patch.object(administration, 'private_dir', return_value=Path(directory)), \
                 patch.object(administration, 'atomic_json', side_effect=write), \
                 patch.object(administration, 'project_projection_update', project), \
                 patch('cab_platform.os_access.accessible', return_value=True):
                result = administration.save(original_revision, data, projects_only=True)

            self.assertEqual(saved['projects_executable_extensions'], '.sh,.bash')
            self.assertEqual(result['configuration']['projects_directory_mode'], '2750')
            self.assertNotEqual(result['revision'], original_revision)
            project.assert_called_once_with(*administration.project_snapshot(saved))
            policy = posix.policy_from_config(saved)
            self.assertEqual(policy.roots, (Path(directory),))
            self.assertEqual(policy.directory_mode, 0o2750)

    def test_empty_extensions_and_invalid_modes(self):
        self.assertEqual(posix.settings({'projects_executable_extensions': ''})
                         ['projects_executable_extensions'], '')
        for values in [
            {'projects_executable_mode': '0660'},
            {'projects_file_mode': '0770'},
            {'projects_directory_mode': '2780'},
            {'projects_file_mode': '4660'},
            {'projects_executable_extensions': 'sh,.bash'},
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                posix.settings(values)


class ProjectPosixRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.base = Path(self.tmp)
        self.root = self.base / 'tools'
        self.root.mkdir()
        self.projects = self.root / 'projects'
        self.projects.mkdir()
        self.repo = self.projects / 'app'
        self.repo.mkdir()
        self.policy = posix.Policy((self.root,), os.getuid(), os.getgid(), 0o2770,
                                   0o0750, 0o0660, ('.sh', '.bash'))
        self.watcher = posix.Watcher(self.policy, Event())
        self.addCleanup(self.watcher.close)

    def fixture(self, path, mode=0o644):
        path.write_text('fixture\n')
        path.chmod(mode)
        return path

    def git(self, *args):
        return subprocess.run(['/usr/bin/git', '-C', str(self.repo), *args],
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)

    def permissions(self, path):
        return stat.S_IMODE(path.stat().st_mode)

    def test_reconciles_nested_roots_once_with_index_priority(self):
        self.assertEqual(posix.independent_roots((self.projects, self.root, self.root)), (self.root,))
        self.assertEqual(posix.independent_roots((self.root, self.base / 'elsewhere')),
                         (self.base / 'elsewhere', self.root))
        self.git('init', '-q')
        tracked = self.fixture(self.repo / 'launch', 0o600)
        non_executable = self.fixture(self.repo / 'readme', 0o755)
        extension = self.fixture(self.repo / 'start.sh', 0o600)
        untracked = self.fixture(self.repo / 'local', 0o711)
        self.git('add', '--', 'launch', 'readme', 'start.sh')
        self.git('update-index', '--chmod=+x', 'launch')
        self.git('update-index', '--chmod=-x', 'readme')
        original_index = self.permissions(self.repo / '.git/index')

        self.watcher.reconcile(repair=True)
        self.assertEqual(self.permissions(self.projects), 0o2770)
        self.assertEqual(self.permissions(tracked), 0o0750)
        self.assertEqual(self.permissions(non_executable), 0o0660)
        self.assertEqual(self.permissions(extension), 0o0770)
        self.assertEqual(self.permissions(untracked), 0o0750)
        self.assertEqual(self.permissions(self.repo / '.git/index'), original_index)

        self.git('update-index', '--chmod=-x', 'launch')
        self.watcher.index_changes()
        self.assertEqual(self.permissions(tracked), 0o0660)

    def test_repairs_arrivals_and_attribute_changes_from_real_inotify(self):
        self.watcher.reconcile(repair=False)
        new_file = self.fixture(self.repo / 'new.bash')
        deadline = time.monotonic() + 2
        while self.permissions(new_file) != 0o770 and time.monotonic() < deadline:
            self.watcher.read_events(0.1)
        self.assertEqual(self.permissions(new_file), 0o770)
        new_file.chmod(0o600)
        deadline = time.monotonic() + 2
        while self.permissions(new_file) != 0o770 and time.monotonic() < deadline:
            self.watcher.read_events(0.1)
        self.assertEqual(self.permissions(new_file), 0o770)

    def test_preserves_links_mount_boundaries_and_private_files(self):
        outside = self.fixture(self.base / 'outside', 0o600)
        (self.repo / 'symlink').symlink_to(outside)
        os.link(outside, self.repo / 'hardlink')
        secret = self.fixture(self.repo / 'project.env', 0o600)
        mount = self.repo / 'mounted'
        mount.mkdir()
        other_mount = self.fixture(mount / 'outside-mount', 0o600)
        original_mount_id = posix.mount_id

        def mounts(fd):
            if os.readlink(posix.fd_path(fd)) == str(mount):
                return -1
            return original_mount_id(fd)

        with patch.object(posix, 'mount_id', side_effect=mounts):
            self.watcher.reconcile(repair=True)
        self.assertEqual(self.permissions(outside), 0o600)
        self.assertEqual(self.permissions(other_mount), 0o600)
        self.assertEqual(self.permissions(secret), 0o600)

    def test_unavailable_index_defers_mode_and_recovers(self):
        self.git('init', '-q')
        tracked = self.fixture(self.repo / 'tracked', 0o600)
        self.git('add', '--', 'tracked')
        self.git('update-index', '--chmod=+x', 'tracked')

        with patch.object(posix, 'git', side_effect=subprocess.TimeoutExpired('git', 1)):
            self.watcher.reconcile(repair=True)
        self.assertEqual(self.permissions(tracked), 0o600)
        self.watcher.index_changes()
        self.assertEqual(self.permissions(tracked), 0o0750)

    def isolated_maintenance(self):
        self.enterContext(patch('cab_platform.paths.STATE', self.base))
        self.enterContext(patch.object(administration, 'configuration_lock', side_effect=nullcontext))
        self.enterContext(patch.object(posix, 'configured_policy', return_value=self.policy))

    def test_daily_random_slot_survives_restart_and_is_redrawn_next_day(self):
        self.isolated_maintenance()
        draw = self.enterContext(patch.object(posix, 'randbelow', side_effect=[12 * 3600, 2 * 3600]))

        def start(day, hour):
            stop = Event()
            watcher = Mock(policy=self.policy, paths=set(self.policy.roots),
                           rescan=False, errors=set())
            watcher.read_events.side_effect = lambda _timeout: stop.set()
            with patch.object(posix, 'Watcher', return_value=watcher), \
                 patch.object(posix, 'datetime') as clock:
                clock.now.return_value = datetime(2026, 12, day, hour, 0, tzinfo=timezone.utc)
                posix.run(stop)
            return watcher

        start(20, 3).reconcile.assert_called_once_with(False)
        start(20, 6).reconcile.assert_called_once_with(False)
        start(20, 12).reconcile.assert_called_once_with(True)
        start(20, 15).reconcile.assert_called_once_with(False)
        start(21, 3).reconcile.assert_called_once_with(True)
        self.assertEqual(draw.call_count, 2)

    def test_manual_request_runs_before_slot_and_preserves_daily_pass(self):
        self.isolated_maintenance()
        self.enterContext(patch.object(posix, 'randbelow', return_value=12 * 3600))
        manual_id = '16ef5280-ae80-4c8f-a476-f48a3ab2fd90'
        another_id = 'd90bf525-c660-4d4a-8fb0-2ea74ff02a84'
        now = datetime(2026, 12, 20, 7, tzinfo=timezone.utc)
        path = self.fixture(self.repo / 'launch.sh', 0o600)
        queued = posix.request_refresh(manual_id)['job']
        self.assertEqual(queued['state'], 'queued')
        self.assertEqual(posix.request_refresh(another_id)['job'], queued)
        job = posix.claim_pass(self.policy, now)
        self.assertEqual(job['request_id'], manual_id)
        self.assertEqual(job['state'], 'running')
        self.assertIsNone(job['daily'])
        self.assertEqual(posix.claim_pass(self.policy, now), job)
        self.watcher.reconcile(repair=True)
        posix.finish_pass(job, partial=False)
        self.assertEqual(posix.refresh_status()['job']['state'], 'completed')
        self.assertEqual(posix.request_refresh(manual_id)['job']['state'], 'completed')
        self.assertEqual(self.permissions(path), 0o770)
        self.assertIsNone(posix.claim_pass(self.policy, now))
        self.assertEqual(posix.claim_pass(self.policy, now.replace(hour=12))['origin'], 'automatic')

    def test_manual_request_joins_automatic_pass_in_progress(self):
        self.isolated_maintenance()
        self.enterContext(patch.object(posix, 'randbelow', return_value=0))
        now = datetime(2026, 12, 20, 0, tzinfo=timezone.utc)
        job = posix.claim_pass(self.policy, now)
        request_id = 'd90bf525-c660-4d4a-8fb0-2ea74ff02a84'
        self.assertEqual(posix.request_refresh(request_id)['job']['request_id'], job['request_id'])
        posix.finish_pass(job, partial=True)
        self.assertEqual(posix.refresh_status()['job']['state'], 'partial')
        self.assertIsNone(posix.claim_pass(self.policy, now))

    def test_requires_saved_policy_and_refuses_a_stale_queued_policy(self):
        self.isolated_maintenance()
        self.enterContext(patch.object(posix, 'randbelow', return_value=86400 - 1))
        request_id = 'd90bf525-c660-4d4a-8fb0-2ea74ff02a84'
        with patch.object(posix, 'configured_policy', return_value=None):
            with self.assertRaisesRegex(Refused, 'projects-posix-policy-required'):
                posix.request_refresh(request_id)
        posix.request_refresh(request_id)
        changed = replace(self.policy, directory_mode=0o2750)
        self.assertIsNone(posix.claim_pass(changed, datetime(2026, 12, 20, 12, tzinfo=timezone.utc)))
        self.assertEqual(posix.refresh_status()['job']['state'], 'superseded')

    def test_conflicted_index_entries_have_no_mode(self):
        entries = posix.index_entries(
            b'100755 object 1\tconflict\x00100644 object 2\tconflict\x00'
            b'100755 object 0\tlaunch\x00'
        )
        self.assertIsNone(entries['conflict'])
        self.assertEqual(entries['launch'], '100755')


if __name__ == "__main__":
    unittest.main()
