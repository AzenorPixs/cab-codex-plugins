"""Vérifications du worktree détaché des publications intégrales."""

import os
import subprocess
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from cab_platform.core.commands import Refused, repair_runtime_roots
from cab_platform.git_workspaces import (
    adopt_pending_worktree,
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


    def prepare_existing_worktree(self):
        previous = self.index.initial_run
        previous.run_id = 'blocked'
        self.index.initial_run_id = previous.pk
        self.index.pk = 3
        self.run.change = 'example'
        directory = '/project/worktree'
        identity = {'device': 1, 'inode': 2}
        workspace = {'state': 'PREPARED', 'branch': 'cab/change/private', 'base': 'base',
                     'root': directory, 'identity': identity}
        previous.configuration = {'git_worktree': workspace}
        prefix = 'openspec/changes/example/'
        previous.review['closure'].update(source={'root': directory, 'identity': identity},
            report=prefix + 'STATISTICS.md', sha256='stats',
            blockers={'path': prefix + 'BLOCKERS.md', 'sha256': 'block'})
        files = {**self.writes, prefix + 'STATISTICS.md': {'sha256': 'stats'},
                 prefix + 'BLOCKERS.md': {'sha256': 'block'}}
        query = self.enterContext(patch('cab_platform.core.models.Run.objects.select_for_update'))
        query.return_value.get.return_value = previous
        self.enterContext(patch('cab_platform.core.run_lifecycle.guard'))
        self.enterContext(patch('cab_platform.git_workspaces.view', return_value=workspace))
        self.enterContext(patch('cab_platform.git_workspaces.source_project', return_value=self.run))
        self.enterContext(patch('cab_platform.git_commit_remove.context', return_value=({}, {})))
        self.enterContext(patch('cab_platform.session_delivery._head',
                                return_value=('refs/heads/cab/change/private', 'base')))
        self.enterContext(patch('cab_platform.session_git._written_fingerprint',
                                side_effect=lambda _project, path: files.get(path)))
        self.enterContext(patch('cab_platform.core.commands.event'))
        transfer = self.enterContext(patch('cab_platform.git_workspaces.adopt_predecessor_worktree',
                                           return_value=workspace))
        bind = self.enterContext(patch('cab_platform.git_workspaces.bind_pending_index_source'))
        snapshot = self.enterContext(patch('cab_platform.session_git.git_snapshot', return_value={
            'available': True, 'entries': [{'path': 'src/module.py', 'status': '.M'}]}))
        return workspace, transfer, bind, snapshot

    def test_transfers_existing_worktree_and_pending_index_together(self):
        workspace, transfer, bind, _ = self.prepare_existing_worktree()
        self.assertEqual(adopt_pending_worktree(self.run, self.index), workspace)
        transfer.assert_called_once_with(self.run)
        self.assertEqual(bind.call_args.args[2]['worktree_writes'], self.writes)
        self.assertEqual(bind.call_args.args[2]['previous_run'], 'blocked')

    def test_existing_worktree_with_unwitnessed_changes_is_preserved(self):
        _, transfer, bind, snapshot = self.prepare_existing_worktree()
        snapshot.return_value['entries'].append({'path': 'other.py', 'status': '.M'})
        with self.assertRaisesRegex(Refused, 'git-worktree-pending-index-source-divergent'):
            adopt_pending_worktree(self.run, self.index)
        transfer.assert_not_called()
        bind.assert_not_called()


class RuntimeRootsRepairTests(SimpleTestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.target = root / 'runtime'
        self.target.mkdir()
        self.alias = root / 'current'
        self.alias.symlink_to(self.target, target_is_directory=True)
        self.run = SimpleNamespace(run_id='same-run', generation=3, stage=6, save=Mock(),
                                   review={}, finalization_evidence=Mock(), git_effects=Mock(),
                                   operation_set=Mock(),
                                   mandate={'framing_digest': 'before', 'runtime_roots': [str(self.alias)]})
        self.run.finalization_evidence.exists.return_value = False
        self.run.git_effects.exists.return_value = False
        self.run.operation_set.exclude.return_value.exclude.return_value.exists.return_value = False
        self.data = {'project_id': 'project', 'run_id': self.run.run_id, 'request_id': 'repair',
                     'expected_framing_digest': 'before', 'runtime_roots': [str(self.target)]}
        self.enterContext(patch('cab_platform.core.commands.run_scope', return_value=self.run))
        self.enterContext(patch('cab_platform.core.commands.working'))
        self.enterContext(patch('cab_platform.core.run_lifecycle.guard'))
        self.enterContext(patch('cab_platform.core.models.GitDelivery.objects.filter',
                                return_value=Mock(**{'exists.return_value': False})))
        self.events = self.enterContext(patch('cab_platform.core.commands.Event.objects.filter'))
        self.events.return_value.first.return_value = None
        self.event = self.enterContext(patch('cab_platform.core.commands.event'))

    def repair(self):
        return repair_runtime_roots.__wrapped__(object(), self.data)

    def test_admission_rejects_an_alias_and_accepts_its_canonical_equivalent(self):
        from cab_platform.transports.sandbox import AtelierError, validate_runtime_roots

        with self.assertRaisesRegex(AtelierError, 'atelier-runtime-root-invalid'):
            validate_runtime_roots([str(self.alias)])
        validate_runtime_roots([str(self.target)])

    def test_repairs_the_same_run_and_returns_the_same_receipt_on_retry(self):
        result = self.repair()
        self.assertEqual(result['run_id'], self.run.run_id)
        self.assertEqual(result['generation'], 3)
        self.assertEqual(result['runtime_roots'], [str(self.target)])
        self.assertEqual(self.event.call_args.args[2]['previous_runtime_roots'], [str(self.alias)])
        self.events.return_value.first.return_value = SimpleNamespace(data=self.event.call_args.args[2])
        self.assertEqual(self.repair(), result)
        self.run.save.assert_called_once()

    def test_rejects_different_target_and_unreconciled_effect(self):
        self.data['runtime_roots'] = ['/other']
        with self.assertRaisesRegex(Refused, 'atelier-runtime-root-repair-divergent'):
            self.repair()
        self.data['runtime_roots'] = [str(self.target)]
        self.run.operation_set.exclude.return_value.exclude.return_value.exists.return_value = True
        with self.assertRaisesRegex(Refused, 'atelier-runtime-root-repair-effects-protected'):
            self.repair()
        self.run.save.assert_not_called()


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
