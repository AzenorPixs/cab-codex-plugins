"""Reprise d'un nettoyage Git interrompu après le retrait physique."""
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

SOURCE = Path(__file__).resolve().parents[2]
sys.path.insert(0, '/usr/lib/cab/python' if os.environ.get('CAB_TEST_DEPLOYMENT') else str(SOURCE))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings
from django.db import OperationalError

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import branch_alignment, git_workspaces, postcommit_delivery_recovery as recovery
from cab_platform import session_delivery
from cab_platform.core.commands import Refused


class InterruptedWorktreeTests(unittest.TestCase):
    def setUp(self):
        self.commit = 'e' * 40
        self.branch = 'cab/change/' + 'a' * 32
        self.root = '/test/project/.git/cab-change-worktrees/' + 'a' * 32
        self.workspace = {'root': self.root, 'branch': self.branch, 'target': 'refs/heads/main'}
        self.projection = {'state': 'SYNCHRONIZED', 'commit': self.commit, 'head': self.commit}
        self.run = SimpleNamespace(configuration={'git_worktree': self.workspace}, save=Mock())
        self.delivery = SimpleNamespace(
            pk=42, run=self.run, project=object(), state='UNKNOWN', commit_oid=self.commit,
            executor={'pid': 38}, created=1,
            plan={
                'scope': 'change', 'git_only': True, 'preserve_version': True,
                'git': {'branch': 'refs/heads/main'},
                'worktree_cleanup': {'state': 'RUNNING', 'worktree': self.root,
                                     'branch': self.branch, 'commit': self.commit},
                'workspace_projection': self.projection, 'source_revision': 'source-before-removal',
            },
        )
        self.interruption = SimpleNamespace(
            pk=7, created=2,
            data={'sqlstate': '40P01', 'code': 'OperationalError', 'delivery_id': 42,
                  'active_steps': [], 'executor': self.delivery.executor,
                  'plan_digest': recovery.c.digest(self.delivery.plan)},
        )
        self.enterContext(patch.object(recovery, 'context', return_value=({}, {})))
        self.events = self.enterContext(patch.object(recovery.Event.objects, 'filter'))
        self.events.return_value.exists.return_value = True
        self.reservations = self.enterContext(
            patch.object(recovery.GitDeliveryReservation.objects, 'filter'))
        self.reservations.return_value.exclude.return_value.exists.return_value = False
        self.enterContext(patch.object(branch_alignment, '_shared_workspace', return_value=False))
        self.exists = self.enterContext(patch.object(recovery.os.path, 'lexists', return_value=False))
        self.trees = self.enterContext(patch.object(branch_alignment, '_worktrees', return_value={}))
        self.heads = self.enterContext(patch.object(branch_alignment, 'local_heads', return_value={}))
        self.observed = self.enterContext(
            patch.object(git_workspaces, 'projection_for_delivery', return_value=self.projection))
        self.revision = self.enterContext(
            patch.object(recovery.c, 'revision', return_value='source-before-removal'))

    def boundary(self):
        return recovery.interrupted_worktree_boundary(self.delivery, self.interruption)

    def test_reconciles_the_original_retirement_without_mutating_the_preview(self):
        self.assertTrue(recovery.interrupted_worktree_candidate(self.delivery))
        proof = self.boundary()
        self.assertEqual(self.workspace, self.run.configuration['git_worktree'])
        self.run.save.assert_not_called()
        self.assertEqual(proof['retired']['retirement'], 42)
        self.assertEqual(proof['retired']['commit'], self.commit)
        self.assertEqual(proof['retired']['state'], 'RETIRED')
        with patch.object(branch_alignment, '_record_cleanup') as record:
            recovery.attest_interrupted_worktree(self.delivery, proof)
        self.assertEqual(self.run.configuration['git_worktree'], proof['retired'])
        result = self.delivery.plan['worktree_cleanup']
        self.assertEqual(result['state'], 'COMPLETED')
        record.assert_called_once_with(self.delivery, 'COMPLETED', result)

    def test_versioned_delivery_uses_the_same_retirement_proof(self):
        self.delivery.plan.update(git_only=False, preserve_version=False, project_version_after_commit=True)
        self.interruption.data['plan_digest'] = recovery.c.digest(self.delivery.plan)
        self.assertTrue(recovery.interrupted_worktree_candidate(self.delivery))
        self.assertEqual(self.boundary()['retired']['commit'], self.commit)

    def test_refuses_a_remaining_path_registration_or_branch(self):
        cases = [
            (self.exists, True),
            (self.trees, {self.root: {'branch': 'refs/heads/' + self.branch}}),
            (self.heads, {'refs/heads/' + self.branch: (self.commit, '')}),
        ]
        for mocked, present in cases:
            with self.subTest(present=present):
                prior = mocked.return_value
                mocked.return_value = present
                with self.assertRaisesRegex(Refused, 'postcommit-cleanup-retirement-incomplete'):
                    self.boundary()
                mocked.return_value = prior
        self.run.save.assert_not_called()

    def test_refuses_dispatch_or_source_drift(self):
        self.reservations.return_value.exclude.return_value.exists.return_value = True
        with self.assertRaisesRegex(Refused, 'postcommit-downstream-dispatched'):
            self.boundary()
        self.reservations.return_value.exclude.return_value.exists.return_value = False
        self.revision.return_value = 'foreign-source'
        with self.assertRaisesRegex(Refused, 'postcommit-cleanup-source-divergent'):
            self.boundary()

    def test_refuses_unrelated_interruption_and_missing_provenance(self):
        self.interruption.data['sqlstate'] = '23505'
        with self.assertRaisesRegex(Refused, 'postcommit-cleanup-interruption-unproven'):
            self.boundary()
        self.interruption.data['sqlstate'] = '40P01'
        self.events.return_value.exists.return_value = False
        with self.assertRaisesRegex(Refused, 'postcommit-cleanup-provenance-unavailable'):
            self.boundary()


class RetryRetirementTests(unittest.TestCase):
    def test_retries_deadlock_with_the_same_cleanup_parameters(self):
        failure = OperationalError('deadlock')
        failure.sqlstate = '40P01'
        cleanup = Mock(side_effect=[failure, True])
        with patch('time.sleep'):
            self.assertTrue(session_delivery._retry_initial_delivery_transaction(
                cleanup, 42, 'commit', retention=None))
        self.assertEqual(cleanup.call_count, 2)
        self.assertEqual(cleanup.call_args_list[0], cleanup.call_args_list[1])

    def test_does_not_repeat_an_unrelated_failure(self):
        failure = OperationalError('unavailable')
        failure.sqlstate = '08006'
        cleanup = Mock(side_effect=failure)
        with self.assertRaises(OperationalError):
            session_delivery._retry_initial_delivery_transaction(cleanup, 42)
        cleanup.assert_called_once_with(42)


if __name__ == '__main__':
    unittest.main()
