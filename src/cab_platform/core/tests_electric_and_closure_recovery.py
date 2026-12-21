"""Contrôles des rôles Electric et de la reprise du dossier livré."""

from importlib import import_module
import os
from pathlib import Path
import sys
import tempfile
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

from cab_platform import closure_requalification as closure
from cab_platform import finalization_contract
from cab_platform.core import commands, run_evidence


class ElectricRoleTests(unittest.TestCase):
    def test_schema_migration_has_no_publication_administration(self):
        migration = import_module('cab_platform.core.migrations.0094_live_project_templates')
        cursor = Mock()
        cursor.fetchone.return_value = (1,)
        connection = Mock(vendor='postgresql')
        connection.cursor.return_value.__enter__ = Mock(return_value=cursor)
        connection.cursor.return_value.__exit__ = Mock(return_value=False)

        migration.enable_projection(None, SimpleNamespace(connection=connection))
        statements = [call.args[0] for call in cursor.execute.call_args_list]
        self.assertIn('GRANT SELECT (project_id, data) ON project_template_projection TO cab_electric', statements)
        self.assertFalse(any('PUBLICATION' in statement for statement in statements))


class CheckInputTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / 'src' / 'source.ts'
        self.source.parent.mkdir()
        self.source.write_text('export const value = 2\n')
        self.run = SimpleNamespace(change='fixture', project=SimpleNamespace(owner_uid=os.getuid()),
                                   mandate={'paths': ['src']})
        self.enterContext(patch('cab_platform.git_workspaces.source_root', return_value=self.root))
        self.legacy = {'id': 'frontend', 'executor': 'local', 'argv': ['tsc', '--noEmit'],
                       'criteria': ['Interface'], 'inputs': ['src/source.ts']}
        self.portable = {**self.legacy, 'input_mode': 'readable-content'}

    def test_content_check_ignores_only_non_executable_permissions(self):
        self.source.chmod(0o660)
        old = run_evidence.check_input_revision(self.run, self.legacy)
        portable = run_evidence.check_input_revision(self.run, self.portable)
        self.assertIsNotNone(portable)
        self.source.chmod(0o600)
        self.assertNotEqual(run_evidence.check_input_revision(self.run, self.legacy), old)
        self.assertEqual(run_evidence.check_input_revision(self.run, self.portable), portable)
        self.source.chmod(0o700)
        self.assertNotEqual(run_evidence.check_input_revision(self.run, self.portable), portable)
        self.source.chmod(0o600)
        self.source.write_text('export const value = 3\n')
        self.assertNotEqual(run_evidence.check_input_revision(self.run, self.portable), portable)

    def test_unreadable_inputs_and_incomplete_contract_are_refused(self):
        with patch('cab_platform.os_access.accessible', return_value=False):
            self.assertIsNone(run_evidence.check_input_revision(self.run, self.portable))
        policy = {'nature': 'development', 'checks': [self.portable]}
        self.assertEqual(finalization_contract.validate(policy, ['Interface'], 'direct')['checks'], [self.portable])
        incomplete = {key: value for key, value in self.portable.items() if key != 'inputs'}
        with self.assertRaises(finalization_contract.ContractError):
            finalization_contract.validate({**policy, 'checks': [incomplete]}, ['Interface'], 'direct')


class ClosureControlTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.root / 'app.ts').write_text('revision\n')
        self.delivery = SimpleNamespace(commit_oid='e' * 40, pk=75)
        self.rule = {'id': 'lint', 'inputs': ['app.ts'], 'argv': ['tsc', '--noEmit']}
        self.run = SimpleNamespace(project=SimpleNamespace(root=str(self.root)), project_id='project',
                                   run_id='run', session_id='session', generation=1, actor='owner',
                                   configuration={'stage_protocol': {'current': {'stage': 12}, 'active': {}}})

    def test_source_has_to_match_delivered_blob_and_mode(self):
        tree = SimpleNamespace(returncode=0, stdout=b'100644 blob ' + b'a' * 40 + b'\tapp.ts\0')
        blob = SimpleNamespace(returncode=0, stdout=b'revision\n')
        with patch('cab_platform.git_commit_remove.context', return_value=([], {})), \
                patch('cab_platform.session_delivery._git', side_effect=[tree, blob, tree, blob, tree, blob]):
            closure.delivered_check_inputs(self.run, self.delivery, [self.rule])
            (self.root / 'app.ts').chmod(0o700)
            with self.assertRaisesRegex(commands.Refused, 'closure-delivered-input-divergent'):
                closure.delivered_check_inputs(self.run, self.delivery, [self.rule])
            (self.root / 'app.ts').chmod(0o600)
            (self.root / 'app.ts').write_text('autre contenu\n')
            with self.assertRaisesRegex(commands.Refused, 'closure-delivered-input-divergent'):
                closure.delivered_check_inputs(self.run, self.delivery, [self.rule])

    def test_admission_reuses_preparation_and_runs_only_the_declared_control(self):
        snapshot = {'delivery_id': self.delivery.pk, 'commit': self.delivery.commit_oid,
                    'source_revision': 'a' * 64, 'rules': ['lint']}
        with patch.object(closure, 'qualification', return_value=(snapshot, [self.rule])), \
                patch.object(closure.Event.objects, 'filter') as events, \
                patch.object(closure.c, 'start_operation', return_value=(SimpleNamespace(pk=51), True)) as start, \
                patch('cab_platform.stage_protocol._save') as save:
            entry = events.return_value.order_by.return_value.first
            entry.return_value = SimpleNamespace(data={'result': {**snapshot, 'source_revision': 'd' * 64}})
            with self.assertRaisesRegex(commands.Refused, 'closure-requalification-preparation-stale'):
                closure.admit(self.run, 2, 'request')
            start.assert_not_called()
            entry.return_value = SimpleNamespace(data={'result': snapshot})
            result = closure.admit(self.run, 2, 'request')
        self.assertEqual(result['operations'], [51])
        self.assertIs(start.call_args.kwargs['closure_qualification'], True)
        operation = start.call_args.args[1]
        self.assertEqual(operation['argv'], self.rule['argv'])
        self.assertEqual(operation['kind'], 'local')
        self.assertNotIn('write_paths', operation)
        self.assertNotIn('resources', operation)
        self.assertEqual(save.call_args.args[1]['current']['cab']['operations'], [51])

    def test_uncertain_operation_protects_the_workshop(self):
        with patch.object(closure.c, 'no_pending', return_value=False), \
                patch('cab_platform.workshops.cleanup_workshop') as cleanup:
            with self.assertRaisesRegex(commands.Refused, 'closure-requalification-effects-protected'):
                closure.clean(self.run, {'cab': {'operations': [51]}})
        cleanup.assert_not_called()


class BlockedWorktreeClosureTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.private = self.base / '.git' / 'cab-change-worktrees' / 'private'
        self.active = self.private / 'openspec' / 'changes' / 'example'
        self.active.mkdir(parents=True)
        self.blocker = 'openspec/changes/example/BLOCKERS.md'
        self.report = 'openspec/changes/example/STATISTICS.md'
        self.source = {'root': str(self.private), 'identity': {'device': 1, 'inode': 2}}
        self.run = SimpleNamespace(
            project=SimpleNamespace(root=str(self.base)), project_id='project', run_id='run',
            change='example', change_record=Mock(), review={},
        )

    def test_private_reports_use_the_worktree_and_keep_the_same_job(self):
        from contextlib import contextmanager
        from hashlib import sha256
        from cab_platform import sgs_engine, statistics_io
        from cab_platform.core import statistics_service

        private_project = SimpleNamespace(root=str(self.private))
        job = SimpleNamespace(result={}, state='COMPLETED', save=Mock())

        @contextmanager
        def guarded(_project, _action, _request):
            yield job, None

        def write(_job, path, text, *, private_project):
            self.assertEqual(private_project.root, str(self.private))
            return statistics_io.publish({
                'root': private_project.root, 'path': str(path), 'content': text,
                'expected': None, 'uid': os.getuid(), 'gid': os.getgid(),
            })['sha256']

        with patch('cab_platform.git_workspaces.source_project', return_value=private_project), \
                patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', **self.source}), \
                patch.object(statistics_service, 'guarded', side_effect=guarded), \
                patch.object(statistics_service, 'evidence_for_change', return_value=sgs_engine.blank()), \
                patch.object(statistics_service, 'write', side_effect=write) as writer, \
                patch('cab_platform.stage_actions.blocker_observer'):
            result = statistics_service.sync_blocked_worktree(
                self.run, 'request', self.source, self.blocker, self.report, '# Blocage\n',
            )
        self.assertEqual(writer.call_count, 2)
        self.assertFalse((self.base / self.blocker).exists())
        self.assertFalse((self.base / self.report).exists())
        self.assertEqual(result['result']['private_reports'], {
            relative: sha256((self.private / relative).read_bytes()).hexdigest()
            for relative in (self.blocker, self.report)
        })

        @contextmanager
        def recorded(_project, _action, _request):
            yield None, job

        with patch('cab_platform.git_workspaces.source_project', return_value=private_project), \
                patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', **self.source}), \
                patch.object(statistics_service, 'guarded', side_effect=recorded), \
                patch.object(statistics_service, 'write') as writer:
            self.assertEqual(statistics_service.sync_blocked_worktree(
                self.run, 'request', self.source, self.blocker, self.report, '# Blocage\n',
            ), result)
        writer.assert_not_called()

    def test_private_report_refuses_an_unsafe_target_or_changed_identity(self):
        from cab_platform.core import statistics_service

        (self.active / 'BLOCKERS.md').symlink_to(self.base / 'other')
        private_project = SimpleNamespace(root=str(self.private))
        with patch('cab_platform.git_workspaces.source_project', return_value=private_project), \
                patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', **self.source}), \
                patch.object(statistics_service, 'guarded') as guarded:
            with self.assertRaisesRegex(commands.Refused, 'path-unsafe'):
                statistics_service.sync_blocked_worktree(
                    self.run, 'request', self.source, self.blocker, self.report, 'Blocage',
                )
            with self.assertRaisesRegex(commands.Refused, 'git-worktree-identity-changed'):
                statistics_service.sync_blocked_worktree(
                    self.run, 'request', {**self.source, 'identity': {}}, self.blocker, self.report, 'Blocage',
                )
        guarded.assert_not_called()

    def test_blocker_proof_reads_canonical_or_private_under_the_effective_root(self):
        from cab_platform.stage_actions import blocker_proof

        for root in (self.base, self.private):
            with self.subTest(root=root):
                path = root / self.blocker
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f'{root.name}\n')
                with patch('cab_platform.git_workspaces.source_root', return_value=root):
                    self.assertEqual(blocker_proof(self.run, self.blocker), {
                        'path': self.blocker,
                        'sha256': __import__('hashlib').sha256(path.read_bytes()).hexdigest(),
                    })

    def test_same_receipt_reuses_only_the_same_intention(self):
        from cab_platform.core.run_closure import blocked_worktree_intent, blocked_worktree_receipt

        data = {'branch': 'BLOQUÉ', 'receipt_id': 'request', 'dependencies': ['Cause']}
        receipt = {**data, 'intent_digest': blocked_worktree_intent(data)}
        self.run.review['closure'] = receipt
        self.assertIs(blocked_worktree_receipt(self.run, data), receipt)
        for divergent in ({'dependencies': ['Autre cause']}, {'branch': 'TERMINÉ'}, {'receipt_id': 'autre'}):
            with self.subTest(divergent=divergent), self.assertRaisesRegex(commands.Refused, 'closure-receipt-conflict'):
                blocked_worktree_receipt(self.run, {**data, **divergent})

    def test_close_reaches_blocked_only_with_reports_from_the_verified_worktree(self):
        from contextlib import nullcontext
        from hashlib import sha256
        from cab_platform.core import run_closure

        self.run.state = 'WORKING'
        self.run.configuration = {}
        self.run.suspension = ''
        self.run.coding_session_id = 'session'
        self.run.save = Mock()
        proofs = {}
        for relative in (self.blocker, self.report):
            raw = b'# Report\n'
            (self.private / relative).write_bytes(raw)
            proofs[relative] = sha256(raw).hexdigest()
        data = {'branch': 'BLOQUÉ', 'receipt_id': 'request', 'dependencies': ['Cause'],
                'project_id': 'project', 'run_id': 'run'}
        with patch.object(run_closure.transaction, 'atomic', side_effect=nullcontext), \
                patch.object(commands, 'run_scope', return_value=self.run), \
                patch.object(commands, 'event') as audit, \
                patch('cab_platform.git_workspaces.source_root', return_value=self.private), \
                patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', **self.source}), \
                patch('cab_platform.core.run_lifecycle.guard'), \
                patch('cab_platform.core.measurements.end_if_open'), \
                patch('cab_platform.stage_reservations.current', return_value={}), \
                patch('cab_platform.core.models.GitFileReservation.objects.filter') as held, \
                patch('cab_platform.core.statistics_service.sync_blocked_worktree',
                      return_value={'state': 'COMPLETED', 'result': {'private_reports': proofs}}) as stats:
            held.return_value.exclude.return_value.exists.return_value = False
            self.run.configuration['ted'] = {'state': 'RESTORE_PENDING'}
            with self.assertRaisesRegex(commands.Refused, 'closure-effects-protected'):
                run_closure.close_normal(Mock(), data)
            self.assertEqual(self.run.state, 'WORKING')
            stats.assert_not_called()
            self.run.configuration['ted'] = {'state': 'RESTORED'}
            receipt = run_closure.close_normal(Mock(), data)
            self.assertEqual(receipt['source'], self.source)
            self.assertEqual(receipt['report'], self.report)
            self.assertEqual(receipt['blockers'], {'path': self.blocker, 'sha256': proofs[self.blocker]})
            self.assertEqual(self.run.state, 'BLOCKED')
            self.assertEqual(run_closure.close_normal(Mock(), data), receipt)
            stats.assert_called_once()
            audit.assert_called_once_with(self.run, 'run-closed', receipt)
