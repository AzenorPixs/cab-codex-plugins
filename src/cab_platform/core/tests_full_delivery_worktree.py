"""Vérifications du worktree détaché des publications intégrales."""

import os
import subprocess
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from cab_platform.core.commands import Refused
from cab_platform.git_workspaces import (
    bind_pending_index_source,
    materialize_publication_workspace,
    pending_index_writes,
    publication_workspace,
    retire_publication_workspace,
)
from cab_platform.postcommit_delivery_recovery import verify_steps
from cab_platform.session_delivery import _complete_full_publication_cleanup, _delivery_keys


class PendingIndexWorktreeTests(SimpleTestCase):
    def setUp(self):
        context = {'mode': 'direct', 'actor_id': 'actor', 'project_id': 'project',
                   'coding_session_id': 'session', 'change_record_id': 'change'}
        self.run = SimpleNamespace(pk=2, **context)
        previous = SimpleNamespace(pk=1, **context, state='BLOCKED', suspension='',
                                   configuration={}, review={'closure': {'branch': 'BLOQUÉ'}})
        self.writes = {'src/module.py': {'sha256': 'source', 'mode': 0o660}}
        self.index = SimpleNamespace(initial_run=previous, state='PENDING', base_head='base',
                                     index_path='', keep_ref='', keep_oid='',
                                     origin={'finished_writes': self.writes},
                                     reservations=Mock(), effects=Mock())
        self.index.reservations.filter.return_value.exists.return_value = False
        self.index.effects.exists.return_value = False
        self.enterContext(patch('cab_platform.core.commands.no_pending', return_value=True))
        self.enterContext(patch('cab_platform.stage_actions.mandates_for', return_value=['CAB', 'CICD']))
        delivery = self.enterContext(patch('cab_platform.core.models.GitDelivery.objects.filter'))
        delivery.return_value.exists.return_value = False

    def test_accepts_the_same_pending_index_and_attested_writes(self):
        self.assertEqual(pending_index_writes(self.run, self.index, 'base', self.writes), self.writes)

    def test_publication_uses_the_worktree_and_retains_the_original_run(self):
        self.run.run_id = 'delivery'
        self.run.configuration = {'git_worktree': {'base': 'base'}}
        self.index.initial_run.run_id = 'development'
        self.index.pk = 3
        self.index.save = Mock()
        self.index.effects.exclude.return_value.exists.return_value = False
        event = self.enterContext(patch('cab_platform.core.commands.event'))
        proof = {'previous_run': 'development', 'index_id': 3, 'base': 'base'}
        bind_pending_index_source(self.run, self.index, proof)
        self.assertIs(self.index.initial_run, self.run)
        self.assertEqual(self.index.origin['worktree_admission']['previous_run'], 'development')
        self.assertEqual(self.index.origin['finished_writes'], self.writes)
        event.assert_called_once()

    def test_refuses_a_different_base_or_any_git_effect(self):
        with self.assertRaisesRegex(Refused, 'git-worktree-pending-index-protected'):
            pending_index_writes(self.run, self.index, 'other', self.writes)
        self.index.effects.exists.return_value = True
        with self.assertRaisesRegex(Refused, 'git-worktree-pending-index-protected'):
            pending_index_writes(self.run, self.index, 'base', self.writes)

    def test_refuses_a_foreign_session_or_changed_source(self):
        with self.assertRaisesRegex(Refused, 'git-worktree-pending-index-source-divergent'):
            pending_index_writes(self.run, self.index, 'base', {})
        self.index.initial_run.coding_session_id = 'other'
        with self.assertRaisesRegex(Refused, 'git-worktree-already-started'):
            pending_index_writes(self.run, self.index, 'base', self.writes)


class FullDeliveryWorktreeTests(SimpleTestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = SimpleNamespace(root=str(self.root))
        self.env = {
            **os.environ,
            'GIT_CONFIG_NOSYSTEM': '1',
            'GIT_CONFIG_GLOBAL': '/dev/null',
            'GIT_OPTIONAL_LOCKS': '0',
        }
        self.git('init', '--initial-branch=main')
        (self.root / '.gitignore').write_text('local.env\n', encoding='utf-8')
        (self.root / 'removed.txt').write_text('à retirer\n', encoding='utf-8')
        (self.root / 'source.txt').write_text('base\n', encoding='utf-8')
        self.git('add', '--all')
        self.base = self.commit()
        (self.root / 'removed.txt').unlink()
        (self.root / 'source.txt').write_text('capturé\n', encoding='utf-8')
        (self.root / 'new.txt').write_text('nouveau\n', encoding='utf-8')
        self.git('add', '--all')
        self.candidate = self.commit()
        self.tree = self.git('rev-parse', 'HEAD^{tree}')
        self.git('reset', '--hard', self.base)
        (self.root / 'source.txt').write_text('index courant\n', encoding='utf-8')
        self.git('add', 'source.txt')
        (self.root / 'source.txt').write_text('sur disque\n', encoding='utf-8')
        self.before = self.git('status', '--porcelain=v1')

    def git(self, *args):
        return subprocess.check_output(['/usr/bin/git', '-C', str(self.root), *args],
                                       env=self.env, stderr=subprocess.DEVNULL, text=True).strip()

    def commit(self):
        self.git('-c', 'user.name=CAB', '-c', 'user.email=cab@example.invalid', 'commit', '-m', 'Recette')
        return self.git('rev-parse', 'HEAD')

    def create_workspace(self, delivery_id=34):
        intent = publication_workspace(self.project, {}, self.env, delivery_id, self.candidate, self.tree)
        return materialize_publication_workspace(self.project, {}, self.env, intent)

    def integrate(self):
        self.git('update-ref', 'refs/heads/main', self.candidate, self.base)

    def retire(self, workspace):
        retire_publication_workspace(self.project, {}, self.env, workspace, 'refs/heads/main')

    def test_candidate_files_match_and_the_shared_index_is_preserved(self):
        workspace = self.create_workspace()
        root = Path(workspace['root'])
        self.assertEqual((root / 'source.txt').read_text(encoding='utf-8'), 'capturé\n')
        self.assertEqual((root / 'new.txt').read_text(encoding='utf-8'), 'nouveau\n')
        self.assertFalse((root / 'removed.txt').exists())
        self.assertEqual(self.git('status', '--porcelain=v1'), self.before)
        self.assertEqual(self.git('show', ':source.txt'), 'index courant')
        self.assertEqual((self.root / 'source.txt').read_text(encoding='utf-8'), 'sur disque\n')
        self.assertEqual(self.git('rev-parse', 'HEAD'), self.base)

    def test_retirement_requires_integration_and_can_be_reobserved(self):
        workspace = self.create_workspace()
        with self.assertRaises(Refused) as refused:
            self.retire(workspace)
        self.assertEqual(refused.exception.code, 'publication-worktree-integration-unconfirmed')
        self.integrate()
        refs = self.git('show-ref')
        self.retire(workspace)
        self.retire(workspace)
        self.assertFalse(Path(workspace['root']).exists())
        self.assertFalse(Path(workspace['registration']).exists())
        self.assertNotIn(workspace['root'], self.git('worktree', 'list', '--porcelain'))
        self.assertEqual(self.git('show-ref'), refs)

    def test_an_ignored_file_is_protected_and_the_other_worktree_is_untouched(self):
        workspace = self.create_workspace()
        other = self.create_workspace(35)
        local = Path(workspace['root']) / 'local.env'
        local.write_text('local\n', encoding='utf-8')
        self.integrate()
        with self.assertRaises(Refused) as refused:
            self.retire(workspace)
        self.assertEqual(refused.exception.code, 'publication-worktree-local-content')
        self.assertTrue(local.is_file())
        local.unlink()
        self.retire(workspace)
        self.assertTrue(Path(other['root']).is_dir())
        self.assertTrue(Path(other['registration']).is_dir())

    def test_receipt_returns_to_cleanup_before_publication_can_continue(self):
        workspace = {**self.create_workspace(), 'state': 'PREPARED', 'target': 'refs/heads/main'}
        self.integrate()
        row = Mock(project=self.project, plan={
            'full_publication_worktree': True, 'publication_workspace': workspace,
        })
        transitions = []

        def observe(delivery, state, receipt):
            transitions.append((state, Path(receipt['root']).exists()))

        with patch('cab_platform.core.models.GitDelivery.objects.select_for_update') as select, \
                patch('django.db.transaction.atomic', side_effect=nullcontext), \
                patch('cab_platform.preexisting_git.git_guard', side_effect=nullcontext), \
                patch('cab_platform.git_commit_remove.context', return_value=({}, self.env)), \
                patch('cab_platform.branch_alignment._record_cleanup', side_effect=observe):
            select.return_value.select_related.return_value.get.return_value = row
            self.assertTrue(_complete_full_publication_cleanup(34, self.candidate))
            self.assertTrue(_complete_full_publication_cleanup(34, self.candidate))
            self.assertEqual(select.call_count, 2)
            select.assert_called_with(of=('self',))

        self.assertEqual(transitions, [('RUNNING', True), ('COMPLETED', False)])
        self.assertEqual(row.plan['publication_workspace']['state'], 'RETIRED')
        self.assertEqual(row.plan['publication_workspace']['commit'], self.candidate)

    def test_recovery_accepts_the_version_proof_but_refuses_a_started_forge(self):
        plan = {
            'full_publication_worktree': True,
            'cicdf_prepared_version': True,
            'project_version_after_commit': True,
            'forges': [{'name': 'FORGEJO'}],
            'docker': False,
            'debian': True,
        }
        receipt = {'state': 'COMPLETED', 'commit': self.candidate, 'tag_oid': 'tag', 'tag': '4.24.0'}
        delivery = SimpleNamespace(plan=plan, commit_oid=self.candidate, tag_oid='tag', version='4.24.0')
        steps = {key: {'key': key, 'state': 'PENDING', 'receipt': {}} for key in _delivery_keys(plan)}
        for key in ('version', 'version-projection', 'commit', 'project-version'):
            steps[key]['state'] = 'COMPLETED'
        steps['commit']['receipt'] = receipt
        steps['project-version']['receipt'] = {'version': '4.24.0', 'verified': True}
        self.assertEqual(verify_steps(delivery, list(steps.values())), receipt)
        steps['forge:FORGEJO']['state'] = 'RUNNING'
        with self.assertRaises(Refused) as refused:
            verify_steps(delivery, list(steps.values()))
        self.assertEqual(refused.exception.code, 'postcommit-downstream-dispatched')
