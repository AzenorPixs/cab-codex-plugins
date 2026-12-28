"""Reprise d'un nettoyage Git interrompu après le retrait physique."""
from contextlib import nullcontext
from inspect import unwrap
import os
from pathlib import Path
import subprocess
import sys
import tempfile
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
from cab_platform import git_commit_remove, session_delivery
from cab_platform import system_updates
from cab_platform.core import run_lifecycle
from cab_platform.core.commands import Refused
from cab_platform.core.models import GitFileReservation, GitSessionEffect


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


class DeferredWorktreeGitTests(unittest.TestCase):
    def setUp(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory(prefix='cab-deferred-retirement-')))
        self.root = directory / 'project'
        self.root.mkdir()
        self.checkout = directory / 'worktree'
        self.branch = 'cab/change/' + 'a' * 32
        self.ref = 'refs/heads/' + self.branch
        self.target = 'refs/heads/main'
        self.env = {**os.environ, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
                    'GIT_OPTIONAL_LOCKS': '0'}
        self.git('init', '-b', 'main')
        self.git('config', 'user.name', 'CAB recette')
        self.git('config', 'user.email', 'cab-test@example.invalid')
        (self.root / 'STATISTICS.md').write_text('Rapport avant publication\n')
        (self.root / 'code.txt').write_text('Source initiale\n')
        self.git('add', '.')
        self.git('commit', '-m', 'Base')
        self.base = self.git('rev-parse', 'HEAD')
        self.git('worktree', 'add', '-b', self.branch, str(self.checkout))
        self.project = SimpleNamespace(root=str(self.root), owner_uid=os.getuid(), owner_gid=os.getgid())
        self.source = SimpleNamespace(root=str(self.checkout), owner_uid=os.getuid(), owner_gid=os.getgid())
        self.workspace = {'branch': self.branch, 'root': str(self.checkout), 'target': self.target,
                          'identity': {'device': self.checkout.stat().st_dev, 'inode': self.checkout.stat().st_ino}}
        self.run = SimpleNamespace(pk=11, stage=12, state='CLOSED', suspension='', change='recette',
                                   project=self.project, configuration={'git_worktree': self.workspace},
                                   save=Mock(), refresh_from_db=Mock())
        self.delivery = SimpleNamespace(pk=42, run=self.run, run_id=11, project=self.project,
                                        git_index_id=51, git_index=SimpleNamespace(origin={}),
                                        commit_oid=self.base, save=Mock(), plan={
                                            'git': {'branch': self.target},
                                            'workspace_projection': self.projection('SYNCHRONIZED', self.base),
                                        })
        self.enterContext(patch.object(branch_alignment, 'context', return_value=({}, self.env)))
        self.enterContext(patch.object(git_commit_remove, 'context', return_value=({}, self.env)))
        self.enterContext(patch.object(branch_alignment, 'git_guard', side_effect=nullcontext))
        self.enterContext(patch.object(branch_alignment, '_shared_workspace', return_value=False))
        self.enterContext(patch.object(branch_alignment, '_archived', return_value=True))
        self.enterContext(patch.object(branch_alignment.c, 'no_pending', return_value=True))
        self.enterContext(patch.object(branch_alignment.c, 'event'))
        self.enterContext(patch.object(git_workspaces, 'source_project', return_value=self.source))
        self.enterContext(patch.object(git_workspaces, 'source_projection_delivery', return_value=self.delivery))
        self.delivery_query = self.enterContext(patch.object(branch_alignment.GitDelivery.objects, 'filter'))
        queryset = self.delivery_query.return_value
        queryset.filter.return_value = queryset
        queryset.order_by.return_value.values_list.return_value.iterator.return_value = [self.delivery.pk]
        queryset.select_related.return_value.filter.return_value.first.return_value = self.delivery

    def git(self, *args, root=None):
        completed = subprocess.run(['/usr/bin/git', '-C', str(root or self.root), *args],
                                   env=self.env, check=True, capture_output=True, text=True)
        return completed.stdout.strip()

    def projection(self, state, commit, **details):
        return {'state': state, 'commit': commit, 'head': commit, **details}

    def defer(self, reason):
        branch_alignment._defer_publication_retirement(self.delivery, {
            'state': 'DEFERRED', 'branch': self.branch, 'worktree': str(self.checkout),
            'commit': self.delivery.commit_oid, 'reason': reason,
        })

    def assert_retired(self):
        self.assertFalse(self.checkout.exists(), self.delivery.plan[branch_alignment.RETIREMENT])
        self.assertNotIn(str(self.checkout), self.git('worktree', 'list', '--porcelain'))
        self.assertEqual(self.git('for-each-ref', '--format=%(refname)', 'refs/heads'), self.target)
        self.assertEqual(self.run.configuration['git_worktree']['state'], 'RETIRED')
        self.assertEqual(self.delivery.plan[branch_alignment.RETIREMENT]['state'], 'COMPLETED')

    def evaluate_archive(self):
        self.run.project_id = 'project'
        self.run.run_id = 'run'
        self.run.mode = 'direct'
        self.run.cycle_steps = 12
        self.run.stage = 12
        with patch.object(run_lifecycle, 'guard'), \
                patch.object(run_lifecycle, 'closed_change_issue', return_value=None), \
                patch.object(run_lifecycle, 'archive_index', return_value=None), \
                patch.object(run_lifecycle.SessionArchive.objects, 'filter') as archives, \
                patch('cab_platform.core.models.FinalizationPlan.objects.filter') as plans, \
                patch.object(run_lifecycle, 'terminal_proof', return_value={'kind': 'legacy-technical-retirement'}), \
                patch.object(run_lifecycle, 'blocked_archive_proof', return_value={'kind': 'blocked'}):
            archives.return_value.exists.return_value = False
            plans.return_value.first.return_value = None
            return run_lifecycle.evaluate(self.run)

    def test_archive_waits_for_checkout_branch_and_residual_directory(self):
        evaluation = self.evaluate_archive()
        self.assertEqual(evaluation['reasons'], [run_lifecycle.ARCHIVE_WORKTREE_PENDING])
        self.assertFalse(evaluation['archive_allowed'])
        self.assertTrue(evaluation['archive_worktree']['registered'])

        self.git('worktree', 'remove', '--', str(self.checkout))
        self.assertTrue(self.evaluate_archive()['archive_worktree']['private_ref'])
        self.git('branch', '-d', self.branch)
        self.checkout.mkdir()
        evaluation = self.evaluate_archive()
        self.assertTrue(evaluation['archive_worktree']['on_disk'])
        self.assertFalse(evaluation['archive_allowed'])
        self.checkout.rmdir()
        self.assertTrue(self.evaluate_archive()['archive_allowed'])

    def test_archive_preserves_worktree_of_open_change(self):
        self.run.state = 'BLOCKED'
        (self.checkout / 'openspec' / 'changes' / self.run.change).mkdir(parents=True)
        evaluation = self.evaluate_archive()
        self.assertTrue(evaluation['archive_allowed'])
        self.assertEqual(evaluation['archive_worktree']['state'], 'CHANGE_OPEN')
        self.assertTrue(self.checkout.exists())

    def prepare_orphan(self):
        from cab_platform import branch_alignment_recovery

        private_parent = self.root / '.git' / 'cab-change-worktrees'
        private_parent.mkdir()
        private_checkout = private_parent / self.branch.rsplit('/', 1)[-1]
        self.git('worktree', 'move', str(self.checkout), str(private_checkout))
        self.checkout = private_checkout
        self.project.public_metadata = {'values': {'LOCAL_DEFAULT_BRANCH': 'main'}}
        task = "- [x] Travail vérifié.\n"
        spec = "## MODIFIED Requirements\n\n### Requirement: Exemple\n\nCAB MUST vérifier.\n"
        archive = 'openspec/changes/archive/2026-12-28-batch'
        published = self.root / archive
        (published / 'specs' / 'system-platform').mkdir(parents=True)
        (published / 'specs' / 'system-platform' / 'spec.md').write_text(
            spec + "\n### Requirement: Autre lot\n\nCAB MUST conserver.\n")
        (published / 'tasks.md').write_text(task)
        self.git('add', '.')
        self.git('commit', '-m', 'Livraison groupée')
        commit = self.git('rev-parse', 'HEAD')
        local = self.checkout / 'openspec' / 'changes' / 'ancien'
        (local / 'specs' / 'system-platform').mkdir(parents=True)
        (local / 'tasks.md').write_text(task)
        (local / 'specs' / 'system-platform' / 'spec.md').write_text(spec)
        (self.checkout / 'code.txt').write_text('Octets locaux à conserver.\n')
        (self.checkout / 'staged.txt').write_text('Index à conserver.\n')
        self.git('add', 'staged.txt', root=self.checkout)
        self.enterContext(patch.object(branch_alignment, '_owners', return_value=({}, {})))
        self.enterContext(patch.object(branch_alignment.Run.objects, 'filter')).return_value.filter.return_value.exists.return_value = False
        self.enterContext(patch.object(run_lifecycle.SessionArchive.objects, 'filter')).return_value.exists.return_value = True
        receipt = {'delivered': True, 'source_revision': 'source'}
        self.enterContext(patch.object(run_lifecycle, 'terminal_proof', return_value={'receipt': receipt}))
        self.enterContext(patch.object(run_lifecycle, 'archive_state', return_value=(archive, {})))
        self.delivery.plan.update(source_revision='source', forges=[{'name': 'FORGEJO', 'branch': 'main'}])
        self.delivery.commit_oid = commit
        self.delivery.steps = Mock()
        self.delivery.steps.filter.return_value = [SimpleNamespace(
            key='verify:FORGEJO', receipt={'verified': True, 'commit': commit, 'branch': 'main'})]
        self.delivery_query.return_value.select_related.return_value.__iter__.return_value = [self.delivery]
        storage = self.root.parent / 'backups'
        storage.mkdir()
        self.enterContext(patch.object(branch_alignment_recovery, 'storage', return_value=storage))
        receipts = {}
        self.enterContext(patch.object(branch_alignment, 'guided_status',
                                      side_effect=lambda project, request: list(receipts.values())))
        self.enterContext(patch.object(branch_alignment.Event.objects, 'filter')).return_value.order_by.return_value.first.return_value = None

        def checkpoint(project, request, plan, **fields):
            row = {'request_id': request, 'branch': plan['branch'], 'plan': plan, **fields}
            receipts[plan['branch']] = row
            return row

        self.enterContext(patch.object(branch_alignment, '_guided_evidence', side_effect=checkpoint))
        return local

    def orphan_preview(self):
        return branch_alignment.guided_preview(self.project, self.branch, orphan_change='ancien',
                                               successor_run='RUN-SUCCESSEUR')

    def test_orphan_retires_after_backup_and_resumes_after_move(self):
        self.prepare_orphan()
        plan = self.orphan_preview()
        self.assertEqual(plan['orphan']['delivery'], self.delivery.pk)
        with self.assertRaisesRegex(Refused, 'git-alignment-orphan-backup-required'):
            branch_alignment.guided_apply(self.project, 'request', self.branch, plan['digest'], 'REMOVE_PURGE',
                                          orphan_change='ancien', successor_run='RUN-SUCCESSEUR')
        original_git = session_delivery._git

        def interrupt_after_move(*args, **kwargs):
            result = original_git(*args, **kwargs)
            if args[3:5] == ('worktree', 'move'):
                raise OSError('fixture-interrupted')
            return result

        with patch.object(session_delivery, '_git', side_effect=interrupt_after_move):
            first = branch_alignment.guided_apply(self.project, 'request', self.branch, plan['digest'], 'REMOVE',
                                                  orphan_change='ancien', successor_run='RUN-SUCCESSEUR')
        self.assertEqual(first['state'], 'PROTECTED')
        self.assertTrue(first['backup']['verified'])
        self.assertFalse(self.checkout.exists())
        self.assertTrue(Path(first['staging']).exists())
        saved_tar = self.root.parent / 'backups' / first['backup']['id'] / 'files.tar'
        payload = saved_tar.read_bytes()
        saved_tar.write_bytes(payload + b'corruption')
        blocked = branch_alignment.guided_apply(self.project, 'request', self.branch, plan['digest'], 'REMOVE')
        self.assertEqual(blocked.get('error'), 'git-alignment-recovery-unverified')
        self.assertTrue(Path(first['staging']).exists())
        saved_tar.write_bytes(payload)
        result = branch_alignment.guided_apply(self.project, 'request', self.branch, plan['digest'], 'REMOVE')
        self.assertEqual(result['state'], 'COMPLETED', result.get('error'))
        self.assertEqual(result['backup'], first['backup'])
        self.assertEqual(branch_alignment.guided_apply(self.project, 'request', self.branch, plan['digest'], 'REMOVE'),
                         result)
        recovery = branch_alignment.guided_restore(self.project, 'request', self.branch)
        restored = Path(recovery['worktree'])
        self.assertEqual((restored / 'code.txt').read_text(), 'Octets locaux à conserver.\n')
        self.assertEqual(self.git('show', ':staged.txt', root=restored), 'Index à conserver.')

    def test_orphan_refuses_missing_publication_local_delta_and_changed_ownership(self):
        local = self.prepare_orphan()
        forges = self.delivery.plan.pop('forges')
        with self.assertRaisesRegex(Refused, 'git-alignment-orphan-successor-unverified'):
            self.orphan_preview()
        self.delivery.plan['forges'] = forges
        path = local / 'specs' / 'system-platform' / 'spec.md'
        original = path.read_text()
        path.write_text(original.replace('vérifier', 'ignorer'))
        with self.assertRaisesRegex(Refused, 'git-alignment-orphan-delta-unverified'):
            self.orphan_preview()
        path.write_text(original)
        (local.parent / 'autre-change').mkdir()
        with self.assertRaisesRegex(Refused, 'git-alignment-orphan-change-open'):
            self.orphan_preview()
        (local.parent / 'autre-change').rmdir()
        plan = self.orphan_preview()
        with patch.object(branch_alignment, '_owners', return_value=({self.ref: [self.run]}, {})):
            with self.assertRaisesRegex(Refused, 'git-alignment-guided-protected'):
                branch_alignment.guided_apply(self.project, 'request', self.branch, plan['digest'], 'REMOVE',
                                              orphan_change='ancien', successor_run='RUN-SUCCESSEUR')
        self.assertTrue(self.checkout.exists())

    def test_reserved_projection_retries_and_waits_for_closure(self):
        self.run.state = 'FINALIZATION_PENDING'
        code = self.root / 'code.txt'
        code.write_text('Source publiée\n')
        self.git('commit', '-am', 'Publier la source')
        commit = self.git('rev-parse', 'HEAD')
        self.delivery.commit_oid = commit
        code.write_text('Source initiale\n')
        reservations = self.enterContext(patch.object(GitFileReservation.objects, 'filter'))
        paths = reservations.return_value.exclude.return_value.values_list
        paths.return_value = ['code.txt']
        effects = self.enterContext(patch.object(GitSessionEffect.objects, 'filter'))
        effects.return_value.exists.return_value = False
        self.defer('git-alignment-projection-reserved')
        self.delivery.plan['workspace_projection'] = git_workspaces.projection_for_delivery(self.delivery)
        self.assertEqual(self.delivery.plan['workspace_projection']['conflicts'], [
            {'path': 'code.txt', 'reason': 'foreign-reservation'},
        ])
        branch_alignment.resume_publication_retirements()
        self.assertEqual(code.read_text(), 'Source initiale\n')
        self.assertTrue(self.checkout.exists())
        self.assertEqual(self.delivery.plan['worktree_cleanup']['state'], 'DEFERRED')
        paths.return_value = []
        branch_alignment.resume_publication_retirements()
        self.assertEqual(code.read_text(), 'Source publiée\n')
        self.assertTrue(self.checkout.exists())
        self.assertEqual(self.delivery.plan['workspace_projection']['state'], 'SYNCHRONIZED')
        self.run.state = 'CLOSED'
        branch_alignment.resume_publication_retirements(self.run.pk)
        self.assert_retired()
        self.assertEqual(self.delivery.plan[branch_alignment.RETIREMENT]['deferral']['reason'],
                         'git-alignment-projection-reserved')

    def setup_report_preimages(self):
        archive = self.root / 'openspec' / 'changes' / 'archive' / '2026-12-22-recette'
        archive.mkdir(parents=True)
        (archive / 'STATISTICS.md').write_text('Rapport individuel livré\n')
        (self.root / 'STATISTICS.md').write_text('Rapport global livré\n')
        self.git('add', '.')
        self.git('commit', '-m', 'Publier les rapports attestés')
        commit = self.git('rev-parse', 'HEAD')
        self.delivery.commit_oid = commit
        self.delivery.plan['workspace_projection'] = self.projection('SYNCHRONIZED', commit)
        paths = ['STATISTICS.md', str((archive / 'STATISTICS.md').relative_to(self.root))]
        self.delivery.plan['git']['publication_reports'] = {
            'snapshot': {'head': self.base, 'tree': commit, 'paths': paths},
        }
        receipt = SimpleNamespace(receipt={'commit': commit, 'system_paths': paths})
        effect = self.enterContext(patch.object(GitSessionEffect.objects, 'filter'))
        effect.return_value.first.return_value = receipt
        self.git('read-tree', commit, root=self.checkout)
        self.assertIn('STATISTICS.md', self.git('status', '--porcelain', root=self.checkout))
        self.defer('git-alignment-worktree-local-content')

    def test_attested_report_preimages_are_reconciled(self):
        self.setup_report_preimages()
        branch_alignment.resume_publication_retirements(self.run.pk)
        self.assert_retired()

    def test_unattested_local_content_protects_the_worktree(self):
        self.setup_report_preimages()
        (self.checkout / 'code.txt').write_text('Modification locale étrangère\n')
        branch_alignment.resume_publication_retirements(self.run.pk)
        retained = self.delivery.plan[branch_alignment.RETIREMENT]
        self.assertEqual(retained['state'], 'RETAINED')
        self.assertEqual(retained['reason'], 'git-alignment-worktree-local-content')
        self.assertEqual((self.checkout / 'code.txt').read_text(), 'Modification locale étrangère\n')
        self.assertIn(self.ref, self.git('for-each-ref', '--format=%(refname)', 'refs/heads'))

    def test_resume_after_physical_removal_without_replaying_worktree_remove(self):
        self.defer('git-alignment-projection-reserved')
        original_git = session_delivery._git

        def interrupt_after_removal(*args, **kwargs):
            if args[3:5] == ('update-ref', '-d'):
                raise Refused('session-delivery-result-unknown')
            return original_git(*args, **kwargs)

        with patch.object(session_delivery, '_git', side_effect=interrupt_after_removal):
            branch_alignment.resume_publication_retirements()
        self.assertFalse(self.checkout.exists())
        self.assertIn(self.ref, self.git('for-each-ref', '--format=%(refname)', 'refs/heads'))
        self.assertEqual(self.delivery.plan[branch_alignment.RETIREMENT]['state'], 'RUNNING')
        with patch.object(session_delivery, '_git', wraps=original_git) as observed:
            branch_alignment.resume_publication_retirements()
            self.assertFalse(any(call.args[3:5] == ('worktree', 'remove') for call in observed.call_args_list))
        self.assert_retired()
        self.delivery_query.assert_called_with(
            state='COMPLETED', plan__worktree_retirement__state__in=('PENDING', 'RUNNING'),
        )


class SealedCabuTests(unittest.TestCase):
    def setUp(self):
        from cab_platform.core.models import GitDelivery, Run, SessionArchive

        self.actor = SimpleNamespace(active=True)
        self.sha = 'a' * 64
        self.policy = {'nature': 'delivery', 'post_close_cabu': True}
        self.producer = 'cab-delivery:project'
        self.receipt = {
            'delivered': True, 'receipt_id': 'SEAL-12', 'source_revision': 'revision-at-closure',
            'artifact_groups': {'package': self.sha},
        }
        self.run = SimpleNamespace(
            pk=12, run_id='RUN-12', session_id='session', change='change', generation=1, project_id='project',
            state='CLOSED', mode='direct', suspension='', actor=self.actor, project=SimpleNamespace(identifier='cab'),
            configuration={'post_close_update': system_updates.POST_CLOSE_PUBLICATION_BLOCKED,
                           'stage_protocol': {'active': {'11': {'validated': True, 'cab': {'version': '4.30.3'}}}}},
            review={'closure': self.receipt}, finalization_evidence=Mock(), save=Mock(),
            finalization_plan=SimpleNamespace(policy=self.policy, digest=system_updates.c.digest(self.policy),
                                              phase='CLOSED', receipt=self.receipt),
        )
        self.delivery = SimpleNamespace(
            pk=34, run=self.run, project_id='project', commit_oid='commit', tag_oid='tag',
            plan={'evidence_producer': self.producer, 'source_revision': 'published-revision'}, steps=Mock(),
        )
        self.package = {'package_sha256': self.sha, 'verified': True}
        self.delivery.steps.filter.return_value.first.return_value = SimpleNamespace(receipt=self.package)
        self.enterContext(patch.object(Run.objects, 'select_for_update')).return_value.select_related.return_value.get.return_value = self.run
        self.enterContext(patch.object(GitDelivery.objects, 'filter')).return_value.first.return_value = self.delivery
        self.enterContext(patch.object(SessionArchive.objects, 'filter')).return_value.exists.return_value = True
        self.request = self.enterContext(patch.object(system_updates, 'request', return_value={'state': 'PENDING'}))
        self.event = self.enterContext(patch.object(system_updates.c, 'event'))

    def admit(self):
        return unwrap(system_updates.enqueue_closed_delivery)(self.run.pk)

    def select_delivery_evidence(self):
        from cab_platform.core.run_evidence import identity

        payload = {'kind': 'publication', 'result': 'passed', 'scope': identity(self.run),
                   'reference': 'cab-delivery-34', 'source_revision': 'published-revision', 'rule_id': 'package'}
        digest = system_updates.c.digest(payload)
        self.run.finalization_evidence.filter.return_value = [SimpleNamespace(pk=51, digest=digest, payload=payload)]
        self.receipt['proofs'] = [{'id': 51, 'digest': digest, 'rule_id': 'package'}]

    def test_selected_publication_retries_with_same_run_and_pinned_package(self):
        self.select_delivery_evidence()
        self.assertEqual(self.admit()['state'], 'PENDING')
        proof = {'delivery_id': 34, 'closure_receipt': 'SEAL-12', 'package_sha256': self.sha}
        self.request.assert_called_once_with(self.actor, 'AUTO-CABU-12', '4.30.3', delivery_proof=proof)
        self.assertEqual(self.run.configuration['post_close_update']['request_id'], 'AUTO-CABU-12')
        self.assertIsNone(self.admit())
        self.request.assert_called_once()

    def test_unselected_publication_and_package_divergence_do_not_admit(self):
        self.run.finalization_evidence.filter.return_value = []
        with self.assertRaisesRegex(Refused, 'post-close-cabu-publication-unverified'):
            self.admit()
        self.select_delivery_evidence()
        self.package['package_sha256'] = 'b' * 64
        with self.assertRaisesRegex(Refused, 'post-close-cabu-package-unverified'):
            self.admit()
        self.request.assert_not_called()
        self.assertEqual(self.run.configuration['post_close_update'], system_updates.POST_CLOSE_PUBLICATION_BLOCKED)


class ArchiveCabuTests(unittest.TestCase):
    def test_waiting_retirement_does_not_consume_or_block_other_cabu_requests(self):
        with patch.object(system_updates.SystemUpdate.objects, 'filter') as updates, \
                patch.object(system_updates.Maintenance.objects, 'filter') as maintenance, \
                patch('cab_platform.core.models.Run.objects.filter') as runs, \
                patch.object(system_updates, 'enqueue_closed_delivery') as enqueue:
            updates.return_value.exists.return_value = False
            maintenance.return_value.exists.return_value = False
            candidates = runs.return_value.exclude.return_value.exclude.return_value.order_by.return_value
            candidates.values_list.return_value.iterator.return_value = [17, 18]
            enqueue.side_effect = [Refused(run_lifecycle.ARCHIVE_WORKTREE_PENDING), {'state': 'PENDING'}]
            system_updates.enqueue_pending_deliveries()
        self.assertEqual([call.args for call in enqueue.call_args_list], [(17,), (18,)])



if __name__ == '__main__':
    unittest.main()
