"""Nettoyage ciblé d'un worktree de RUN dans un dépôt Git jetable."""
from contextlib import nullcontext
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Lock
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform.core import session_git_cleanup as cleanup
from cab_platform.core.commands import Refused


class PrivateGitCleanupTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.base / 'project'
        self.root.mkdir()
        self.env = {**os.environ, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
                    'GIT_OPTIONAL_LOCKS': '0'}
        self.git(self.root, 'init', '-q', '-b', 'main')
        (self.root / 'file.txt').write_text('tracked\n')
        self.git(self.root, 'add', '--', 'file.txt')
        self.commit(self.root, 'initial')
        self.branch = 'cab/change/' + 'a' * 32
        self.sibling = 'cab/change/' + 'b' * 32
        self.private = self.worktree(self.branch)
        self.other = self.worktree(self.sibling)
        self.project = SimpleNamespace(root=str(self.root))
        info = self.private.stat()
        self.run = SimpleNamespace(pk=11, project=self.project, configuration={'git_worktree': {
            'root': str(self.private),
            'branch': self.branch,
            'target': 'refs/heads/main',
            'identity': {'device': info.st_dev, 'inode': info.st_ino},
        }})
        self.enterContext(patch.object(cleanup, 'context', return_value=({}, self.env)))
        self.scope = self.enterContext(patch.object(cleanup, 'require_unshared'))

    def git(self, root, *args):
        return subprocess.run(['/usr/bin/git', '-C', str(root), *args], env=self.env, cwd='/',
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout

    def commit(self, root, message):
        self.git(root, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 'commit', '-qm', message)

    def worktree(self, branch):
        path = self.root / '.git' / 'cab-change-worktrees' / branch.rsplit('/', 1)[-1]
        self.git(self.root, 'worktree', 'add', '-q', '-b', branch, str(path))
        return path

    def plan(self):
        plan = cleanup.preview(self.run)
        self.assertEqual(plan['state'], 'eligible')
        return plan

    def assert_removed(self):
        self.assertFalse(self.private.exists())
        self.assertNotIn(self.branch.encode(), self.git(self.root, 'for-each-ref', 'refs/heads'))
        self.assertNotIn(str(self.private).encode(), self.git(self.root, 'worktree', 'list', '--porcelain'))
        self.assertTrue(self.other.is_dir())
        self.assertIn(self.sibling.encode(), self.git(self.root, 'for-each-ref', 'refs/heads'))
        self.assertEqual((self.root / 'file.txt').read_text(), 'tracked\n')

    def test_removes_only_the_clean_integrated_private_copy(self):
        cleanup.remove_private_git(self.project, self.plan())
        self.assert_removed()

    def test_resumes_after_partial_retirement_and_accepts_exact_completion(self):
        plan = self.plan()
        self.git(self.root, 'worktree', 'remove', '--', str(self.private))
        self.assertIn(self.branch.encode(), self.git(self.root, 'for-each-ref', 'refs/heads'))
        cleanup.remove_private_git(self.project, plan)
        cleanup.remove_private_git(self.project, plan)
        self.assert_removed()

    def test_preserves_an_ignored_file_and_refuses_a_stale_plan(self):
        plan = self.plan()
        (self.root / '.git' / 'info' / 'exclude').write_text('local-cache\n')
        (self.private / 'local-cache').write_text('unexpected data\n')
        self.assertEqual(cleanup.preview(self.run)['reason'], 'session-private-git-dirty')
        with self.assertRaisesRegex(Refused, 'session-private-git-dirty'):
            cleanup.remove_private_git(self.project, plan)
        self.assertEqual((self.private / 'local-cache').read_text(), 'unexpected data\n')

    def test_preserves_clean_branch_with_unintegrated_commit(self):
        (self.private / 'new.txt').write_text('private commit\n')
        self.git(self.private, 'add', '--', 'new.txt')
        self.commit(self.private, 'private change')
        self.assertEqual(cleanup.preview(self.run)['reason'], 'session-private-git-not-integrated')
        self.assertTrue(self.private.exists())

    def test_preserves_copy_reassigned_after_the_preview(self):
        plan = self.plan()
        self.scope.side_effect = Refused('session-private-git-shared')
        with self.assertRaisesRegex(Refused, 'session-private-git-shared'):
            cleanup.remove_private_git(self.project, plan)
        self.assertTrue(self.private.exists())

    def test_unrecognized_old_worktree_metadata_preserves_it(self):
        self.run.configuration['git_worktree']['root'] = 7
        self.assertEqual(cleanup.preview(self.run)['reason'], 'session-private-git-identity-changed')
        self.assertTrue(self.private.exists())

    def test_refuses_branch_that_was_recreated_with_a_new_tip(self):
        plan = self.plan()
        self.git(self.root, 'worktree', 'remove', '--', str(self.private))
        (self.root / 'file.txt').write_text('published advance\n')
        self.git(self.root, 'add', '--', 'file.txt')
        self.commit(self.root, 'main advanced')
        self.git(self.root, 'update-ref', 'refs/heads/' + self.branch, 'HEAD', plan['tip'])
        with self.assertRaisesRegex(Refused, 'session-private-git-not-integrated'):
            cleanup.remove_private_git(self.project, plan)
        self.assertEqual(self.git(self.root, 'rev-parse', self.branch), self.git(self.root, 'rev-parse', 'main'))


class CleanupReceiptTests(unittest.TestCase):
    def test_concurrent_recovery_reuses_terminal_result(self):
        scope = {'state': 'eligible', 'branch': 'cab/change/scope'}
        event = SimpleNamespace(project=object(), save=Mock(), data={
            'receipt': {'deleted': True, 'files_deleted': False}, 'private_git': scope,
        })
        result = Mock()
        result.exclude.return_value.first.side_effect = lambda: (
            None if 'git_cleanup_result' in event.data else event
        )
        self.assertEqual(cleanup.receipt(event)['private_git']['state'], 'pending')
        with patch.object(cleanup.Event.objects, 'select_for_update') as selected, \
             patch.object(cleanup, 'git_guard', return_value=Lock()), \
             patch.object(cleanup.transaction, 'atomic', side_effect=nullcontext), \
             patch.object(cleanup, 'resource_guard'), \
             patch.object(cleanup.Maintenance.objects, 'filter') as maintenance, \
             patch.object(cleanup, 'remove_private_git') as removal, \
             ThreadPoolExecutor(max_workers=2) as workers:
            selected.return_value.filter.return_value = result
            maintenance.return_value.exists.return_value = False
            list(workers.map(lambda _attempt: cleanup.settle('project', 'same-receipt'), range(2)))
        removal.assert_called_once_with(event.project, scope)
        self.assertTrue(cleanup.receipt(event)['deleted'])
        self.assertEqual(cleanup.receipt(event)['private_git']['state'], 'removed')
        self.assertFalse(cleanup.receipt(event)['files_deleted'])


    def test_pending_cleanup_yields_to_active_maintenance(self):
        with patch.object(cleanup, 'git_guard', side_effect=nullcontext), \
             patch.object(cleanup.transaction, 'atomic', side_effect=nullcontext), \
             patch.object(cleanup, 'resource_guard'), \
             patch.object(cleanup.Maintenance.objects, 'filter') as maintenance, \
             patch.object(cleanup.Event.objects, 'select_for_update') as selected:
            maintenance.return_value.exists.return_value = True
            cleanup.settle('project', 'same-receipt')
        selected.assert_not_called()
