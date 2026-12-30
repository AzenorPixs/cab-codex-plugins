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


class ReportedTedEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.run = SimpleNamespace(pk=11, project_id='project', run_id='run', session_id='session',
                                   actor_id='owner', change='change', generation=1)
        self.record = {
            'profile': 'active-web', 'root': '/var/lib/example/web', 'state': 'REPORTED',
            'version': '1.2.3', 'marker_digest': '1' * 64, 'web_active': '2' * 64,
            'consumer': {'origin': 'http://127.0.0.1:8080', 'witness_path': '/revision',
                         'name': 'example', 'deployment_root': '/var/lib/example/web'},
            'web_adapter': {},
            'live_checks': {'/': '3' * 64},
            'files': {'frontend/src/item.ts': {'baseline': '4' * 64, 'current': '5' * 64}},
        }
        from cab_platform.ted_host import deployment_digest
        self.record['review'] = deployment_digest(self.record)
        self.record['live_proof'] = {
            'consumer': 'example', 'incarnation': 'instance', 'deployment_root': '/var/lib/example/web',
            'digest': self.record['web_active'], 'checks': self.record['live_checks'],
        }

    def test_proof_uses_ordered_server_events_and_a_real_test_receipt(self):
        report, review, live = (SimpleNamespace(pk=pk, created=pk) for pk in (16, 15, 14))
        payload = {'exit_code': 0, 'ted_environment': self.record['review']}
        op = SimpleNamespace(pk=13, receipt=payload, receipt_digest=commands.digest(payload))
        with patch.object(run_evidence.Event.objects, 'filter') as events, \
                patch.object(run_evidence.Operation.objects, 'filter') as operations:
            found = events.return_value.filter.return_value.order_by.return_value
            found.first.side_effect = [report, review, live]
            operations.return_value.order_by.return_value = [op]
            proof = run_evidence.reported_ted_events(self.run, self.record)
            self.assertEqual(proof['report_event'], report.pk)
            self.assertEqual(proof['review_event'], review.pk)
            self.assertEqual(proof['live_event'], live.pk)
            self.assertEqual(proof['test_receipt_digest'], op.receipt_digest)
            self.assertEqual(operations.call_args.kwargs['updated__lte'], report.created)
            self.assertEqual(operations.call_args.kwargs['request__generation'], self.run.generation)
            found.first.side_effect = [report, None]
            with self.assertRaisesRegex(commands.Refused, 'ted-finalization-review-missing'):
                run_evidence.reported_ted_events(self.run, self.record)
            found.first.side_effect = [report, review, live]
            operations.return_value.order_by.return_value = [
                SimpleNamespace(pk=13, receipt=payload, receipt_digest='foreign'),
            ]
            with self.assertRaisesRegex(commands.Refused, 'ted-finalization-test-missing'):
                run_evidence.reported_ted_events(self.run, self.record)

    def test_verify_commit_binds_changed_sources_and_refuses_unsafe_paths(self):
        import hashlib
        delivery = SimpleNamespace(commit_oid='b' * 40, project=object())
        source = 'frontend/src/item.ts'
        self.record['files'][source]['current'] = hashlib.sha256(b'published').hexdigest()
        with patch('cab_platform.git_commit_remove.context', return_value=(None, {})), \
                patch('cab_platform.session_delivery._git') as git:
            git.return_value = SimpleNamespace(returncode=0, stdout=b'published')
            run_evidence.verify_reported_ted_commit(delivery, self.record)
            self.assertEqual(git.call_args.args[-1], delivery.commit_oid + ':' + source)
            git.return_value.stdout = b'other'
            with self.assertRaisesRegex(commands.Refused, 'ted-finalization-commit-divergent'):
                run_evidence.verify_reported_ted_commit(delivery, self.record)
            self.record['files']['../outside.md'] = self.record['files'].pop(source)
            with self.assertRaisesRegex(commands.Refused, 'ted-finalization-source-unsafe'):
                run_evidence.verify_reported_ted_commit(delivery, self.record)

    def test_capture_is_idempotent_and_preserves_delivery_identity(self):
        self.run.configuration = {'stage_protocol': {'active': {'11': {
            'validated': True, 'cab': {'source_revision': 'a' * 64},
        }}}}
        plan = SimpleNamespace(run=self.run, policy={'requirements': [
            {'id': 'ted-live', 'producer': 'ted-host', 'kind': 'verification'},
        ]})
        delivery = SimpleNamespace(pk=33, commit_oid='b' * 40, plan={'source_revision': 'a' * 64})
        with patch('cab_platform.git_workspaces.source_projection_delivery', return_value=delivery), \
                patch('cab_platform.ted_host.selected', return_value=True), \
                patch('cab_platform.ted_host.state', return_value=self.record), \
                patch('cab_platform.ted_host.git_merge_proof', return_value=None), \
                patch.object(run_evidence.RunEvidence.objects, 'filter') as existing, \
                patch.object(run_evidence, 'reported_ted_events',
                             return_value={'report_digest': commands.digest(self.record)}) as witness, \
                patch.object(run_evidence, 'verify_reported_ted_commit') as verify, \
                patch.object(run_evidence, 'store') as store:
            ids = existing.return_value.values_list
            ids.return_value = []
            run_evidence.capture_reported_ted(plan)
            _, source, key, payload = store.call_args.args
            self.assertEqual(source, run_evidence.TED_REPORT_SOURCE)
            self.assertEqual(payload['delivery_id'], delivery.pk)
            self.assertEqual(payload['commit'], delivery.commit_oid)
            self.assertTrue(run_evidence.recorded_ted_proof_current(self.run, payload))
            ids.return_value = [key]
            run_evidence.capture_reported_ted(plan)
            witness.assert_called_once()
            verify.assert_called_once()
            store.assert_called_once()
            delivery.commit_oid = 'c' * 40
            self.assertFalse(run_evidence.recorded_ted_proof_current(self.run, payload))


class TedGitContractRecoveryTests(unittest.TestCase):
    def setUp(self):
        from cab_platform import host_completion

        self.recovery = host_completion
        self.policy = {
            'nature': 'delivery', 'checks': [], 'review_required': False,
            'requirements': [
                {'id': 'witness', 'kind': 'availability', 'producer': 'cab-ted', 'criteria': ['TED']},
                {'id': 'send', 'kind': 'publication', 'producer': 'forge', 'criteria': ['Git'],
                 'artifact_group': 'git'},
            ],
        }
        self.run = SimpleNamespace(mode='direct', pk=13, stage=10, mandate={
            'criteria': ['TED', 'Git'], 'paths': ['ui.ts'],
        }, finalization_evidence=Mock())
        self.run.finalization_evidence.filter.return_value.exists.return_value = False

    def test_corrects_only_report_rule_for_change_and_project_scopes(self):
        from hashlib import sha256
        from cab_platform import session_delivery, ted_host

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'ui.ts'
            path.write_bytes(b'approved')
            record = {'files': {'ui.ts': {'current': sha256(b'approved').hexdigest()}}}
            for scope in ('change', 'project'):
                with (self.subTest(scope=scope),
                      patch('cab_platform.git_workspaces.source_root', return_value=root),
                      patch.object(ted_host, 'selected', return_value=True),
                      patch.object(ted_host, 'state', return_value=record),
                      patch.object(run_evidence, 'reported_ted_events', return_value={'report_event': 4}) as proof,
                      patch.object(session_delivery, 'delivery_behavior') as delivery):
                    policy, rule_id, witness = self.recovery.reported_ted_git_policy(self.run, self.policy, scope)
                    expected = {**self.policy['requirements'][0], 'kind': 'verification', 'producer': 'ted-host'}
                    self.assertEqual(policy['requirements'], [expected, self.policy['requirements'][1]])
                    self.assertEqual(rule_id, 'witness')
                    self.assertEqual(witness, {'report_event': 4})
                    self.assertEqual(self.policy['requirements'][0]['kind'], 'availability')
                    proof.assert_called_once_with(self.run, record)
                    delivery.assert_called_once_with(self.run, scope, policy)
                    path.write_bytes(b'different')
                    with self.assertRaisesRegex(commands.Refused, 'ted-git-contract-source-divergent'):
                        self.recovery.reported_ted_git_policy(self.run, self.policy, scope)
                    path.write_bytes(b'approved')

    def test_preserves_unrelated_availability_and_existing_effect(self):
        from cab_platform import session_delivery, ted_host

        other = {'id': 'other', 'kind': 'availability', 'producer': 'installer', 'criteria': ['TED']}
        self.policy['requirements'].append(other)
        with (patch.object(ted_host, 'selected', return_value=True),
              patch.object(session_delivery, 'mandated_delivery_scope', return_value=('change', True)),
              patch.object(run_evidence, 'reported_ted_events') as witness):
            with self.assertRaisesRegex(commands.Refused, 'session-delivery-git-only-artifacts-forbidden'):
                self.recovery.reported_ted_git_policy(self.run, self.policy, 'change')
            witness.assert_not_called()
        plan = SimpleNamespace(policy=self.policy)
        step = {'stage': 10, 'attempt': 3, 'validated': True}
        with (patch('cab_platform.publication_boundary.frozen', return_value=False),
              patch.object(self.recovery.GitDelivery.objects, 'filter') as deliveries,
              patch.object(self.recovery, 'reported_ted_git_policy') as reclassify):
            deliveries.return_value.exists.return_value = True
            with self.assertRaisesRegex(commands.Refused, 'delivery-contract-recovery-effects-protected'):
                self.recovery.recover_reported_ted_git_contract(
                    self.run, plan, step, {'attempt': 3}, Mock(), 'same', 'fingerprint', 'audit',
                )
            reclassify.assert_not_called()

    def test_repeated_administrative_request_returns_original_receipt(self):
        actor = SimpleNamespace(active=True, role='admin')
        data = {
            'project_id': 'project', 'run_id': 'run', 'request_id': 'same-request',
            'expected_policy_digest': 'policy', 'expected_framing_digest': 'framing',
            'authorization': 'Reprendre le contrat sur le reçu TED existant.', 'attempt': 2,
        }
        receipt = {'reframed': True, 'ted_witness': {'report_event': 4}, 'effects_issued': False}
        event = SimpleNamespace(data={'fingerprint': commands.digest(data), 'receipt': receipt})
        with (patch.object(commands, 'run_scope', return_value=self.run),
              patch.object(self.recovery.Event.objects, 'filter') as events,
              patch.object(self.recovery.FinalizationPlan.objects, 'select_for_update') as plan):
            events.return_value.first.return_value = event
            result = self.recovery.admission(actor, data, 'recovery-event', {'attempt'})
            self.assertEqual(result[-1], receipt)
            with self.assertRaisesRegex(commands.Refused, 'host-completion-request-conflict'):
                self.recovery.admission(actor, {**data, 'attempt': 3}, 'recovery-event', {'attempt'})
            plan.assert_not_called()


class ReportedTedGitSourceChecksTests(unittest.TestCase):
    def setUp(self):
        from cab_platform import ted_host

        self.host = ted_host
        self.run = SimpleNamespace(mode='direct')
        self.record = {'profile': 'active-web', 'state': 'REPORTED'}
        self.check = {'kind': 'local', 'phase': 'verification', 'argv': ['python3', '-m', 'unittest']}
        self.policy = {
            'checks': [{'executor': 'local', 'argv': self.check['argv']}],
            'requirements': [{'producer': 'ted-host', 'kind': 'verification'}],
        }

    def test_scoped_checks_use_sources_and_keep_the_ted_receipt(self):
        with (patch.object(self.host, 'selected', return_value=True),
              patch.object(self.host, 'state', return_value=self.record),
              patch.object(self.host, 'inspect_deployment') as deployment,
              patch.object(self.host.FinalizationPlan.objects, 'filter') as plan,
              patch.object(self.host.Event.objects, 'filter') as events,
              patch('cab_platform.git_workspaces.view',
                    return_value={'state': 'PREPARED', 'base': 'b' * 40}),
              patch('cab_platform.session_delivery.git_only_scope') as scope,
              patch.object(run_evidence, 'reported_ted_events') as witness):
            plan.return_value.first.return_value = SimpleNamespace(policy=self.policy)
            events.return_value.exists.return_value = True
            for value in ('change', 'project'):
                scope.return_value = value
                self.assertIs(self.host.route_operation(self.run, self.check), self.check)
            deployment.assert_not_called()
            self.assertEqual(witness.call_count, 2)
            self.assertEqual(events.call_args.kwargs['data__receipt__target'], 'b' * 40)
            self.assertEqual(self.record, {'profile': 'active-web', 'state': 'REPORTED'})

    def test_declared_report_does_not_authorize_another_action(self):
        with (patch.object(self.host, 'selected', return_value=True),
              patch.object(self.host, 'state', return_value=self.record),
              patch.object(self.host, 'inspect_deployment',
                           side_effect=commands.Refused('ted-version-mismatch')),
              patch.object(self.host.FinalizationPlan.objects, 'filter') as plan,
              patch('cab_platform.session_delivery.git_only_scope', return_value='change'),
              patch.object(run_evidence, 'reported_ted_events') as witness):
            plan.return_value.first.return_value = SimpleNamespace(policy=self.policy)
            for request in ({**self.check, 'phase': 'test'},
                            {**self.check, 'argv': ['false']},
                            {**self.check, 'resources': ['deployment:/example']}):
                with self.assertRaisesRegex(commands.Refused, 'ted-version-mismatch'):
                    self.host.route_operation(self.run, request)
            for request in ({**self.check, 'write_paths': ['file']},
                            {**self.check, 'host_authorization': {'check_id': 'other'}}):
                with self.assertRaisesRegex(commands.Refused, 'ted-host-test-required'):
                    self.host.route_operation(self.run, request)
            witness.assert_not_called()

    def test_missing_reconciliation_or_divergent_report_cannot_qualify_sources(self):
        with (patch.object(self.host.FinalizationPlan.objects, 'filter') as plan,
              patch.object(self.host.Event.objects, 'filter') as events,
              patch('cab_platform.git_workspaces.view',
                    return_value={'state': 'PREPARED', 'base': 'c' * 40}),
              patch('cab_platform.session_delivery.git_only_scope', return_value='change'),
              patch.object(run_evidence, 'reported_ted_events',
                           side_effect=commands.Refused('ted-finalization-report-missing')) as witness):
            plan.return_value.first.return_value = SimpleNamespace(policy=self.policy)
            events.return_value.exists.return_value = False
            self.assertFalse(self.host.reported_git_source_verification(self.run, self.record, self.check))
            witness.assert_not_called()
            events.return_value.exists.return_value = True
            with self.assertRaisesRegex(commands.Refused, 'ted-finalization-report-missing'):
                self.host.reported_git_source_verification(self.run, self.record, self.check)


class ReportedTedGitMergeProofTests(unittest.TestCase):
    def test_chain_preserves_anchors_across_consecutive_merges(self):
        from cab_platform.ted_host import git_merge_chain

        history = [
            (8, {'target': 'main-3', 'tree': 'tree-3', 'keep_oid': 'before-3', 'previous': 'main-2'}),
            (7, {'target': 'main-2', 'tree': 'tree-2', 'keep_oid': 'before-2', 'previous': 'main-1'}),
        ]
        blobs = {'tree-3': 'published', 'before-3': 'intermediate',
                 'tree-2': 'intermediate', 'before-2': 'deployed'}
        self.assertEqual(git_merge_chain(history, 'main-3', 'deployed', 'published', blobs.get), [8, 7])
        blobs['tree-2'] = 'mismatched'
        with self.assertRaisesRegex(commands.Refused, 'ted-git-merge-lineage-divergent'):
            git_merge_chain(history, 'main-3', 'deployed', 'published', blobs.get)

    def test_unrelated_commit_cannot_reuse_an_old_lineage(self):
        from cab_platform.ted_host import git_merge_chain

        history = [(8, {'target': 'proved', 'tree': 'after', 'keep_oid': 'before', 'previous': 'main'})]
        blobs = {'after': 'new', 'before': 'old'}
        with self.assertRaisesRegex(commands.Refused, 'ted-git-merge-lineage-divergent'):
            git_merge_chain(history, 'other', 'old', 'new', blobs.get)
        with self.assertRaisesRegex(commands.Refused, 'ted-git-merge-lineage-divergent'):
            git_merge_chain(history, 'proved', 'old', 'unrelated', blobs.get)

    def test_publication_compares_merged_blob_even_for_unchanged_ted_file(self):
        from hashlib import sha256

        name = 'frontend/src/example.ts'
        historical = sha256(b'deployed').hexdigest()
        current = sha256(b'after merge').hexdigest()
        record = {'files': {name: {'baseline': historical, 'current': historical}}}
        proof = {'paths': {name: {'ted_sha256': historical, 'git_sha256': current}}}
        delivery = SimpleNamespace(commit_oid='b' * 40, project=object())
        with (patch('cab_platform.git_commit_remove.context', return_value=(None, {})),
              patch('cab_platform.session_delivery._git') as git):
            git.return_value = SimpleNamespace(returncode=0, stdout=b'after merge')
            run_evidence.verify_reported_ted_commit(delivery, record, proof)
            self.assertEqual(record['files'][name]['current'], historical)
            git.return_value.stdout = b'unrelated'
            with self.assertRaisesRegex(commands.Refused, 'ted-finalization-commit-divergent'):
                run_evidence.verify_reported_ted_commit(delivery, record, proof)

    def test_indexing_checks_exact_path_and_both_fingerprints(self):
        from cab_platform import ted_host

        name = 'frontend/src/example.ts'
        other = 'frontend/src/other.ts'
        run = object()
        record = {'profile': 'active-web', 'state': 'REPORTED', 'files': {
            name: {'current': 'old'}, other: {'current': 'different'},
        }}
        proof = {'paths': {name: {'ted_sha256': 'old', 'git_sha256': 'new'}}}
        with (patch.object(ted_host, 'state', return_value=record),
              patch.object(ted_host, 'require_report'),
              patch.object(ted_host, 'deployment_source_root', return_value='/tmp'),
              patch.object(ted_host, 'file', return_value={'digest': 'new'}),
              patch.object(commands, 'revision', return_value='revision'),
              patch.object(ted_host, 'git_merge_proof', return_value=proof) as read):
            ted_host.require_reported_sources(run, [name])
            read.assert_called_once_with(run, record, 'revision')
            with self.assertRaisesRegex(commands.Refused, 'ted-source-drift:frontend/src/other.ts'):
                ted_host.require_reported_sources(run, [other])


class WorktreeAccessTests(unittest.TestCase):
    def test_git_read_tree_respects_shared_and_private_materialization(self):
        import subprocess
        from cab_platform.git_workspaces import materialization_options

        environment = dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')
        with tempfile.TemporaryDirectory() as directory:
            for policy, expected in ((0o2770, 0o660), (0o700, 0o600)):
                with self.subTest(parent_mode=oct(policy)):
                    parent = Path(directory) / str(policy)
                    parent.mkdir()
                    parent.chmod(policy)
                    root = parent / 'worktree'
                    root.mkdir()
                    project = SimpleNamespace(owner_uid=os.getuid())
                    options = materialization_options(project, root, {})
                    def git(*args):
                        return subprocess.check_output(['/usr/bin/git', '-C', str(root),
                            '-c', 'user.name=CAB', '-c', 'user.email=cab@example.invalid', *args],
                            env=environment, umask=options['umask'], stderr=subprocess.DEVNULL).strip()
                    git('init', '-q')
                    git('commit', '-qm', 'initial', '--allow-empty')
                    before = git('rev-parse', 'HEAD').decode()
                    source = root / 'source'
                    source.write_text('source\n')
                    git('add', 'source')
                    git('commit', '-qm', 'source')
                    after = git('rev-parse', 'HEAD').decode()
                    git('read-tree', '-m', '-u', after, before)
                    self.assertFalse(source.exists())
                    git('read-tree', '-m', '-u', before, after)
                    self.assertEqual(source.stat().st_mode & 0o777, expected)

    def test_only_exact_rematerialized_paths_prove_access_failure(self):
        from cab_platform.core.run_replacement import denied_worktree_paths

        root = Path('/tmp/cab/workshop/sources')
        op = SimpleNamespace(receipt={'exit_code': 1, 'output':
            f"Error: EACCES: permission denied, copyfile '{root / 'src/driver.py'}' -> '/tmp/copy'"})
        self.assertEqual(denied_worktree_paths([op], root, ['src/driver.py', 'src/driver.py.old']),
                         ['src/driver.py'])
        with self.assertRaisesRegex(commands.Refused, 'receipt-unrelated'):
            denied_worktree_paths([op], root, ['src/driver.py.old'])
        other = SimpleNamespace(receipt={'exit_code': 1, 'output': 'AssertionError'})
        with self.assertRaisesRegex(commands.Refused, 'receipt-unrelated'):
            denied_worktree_paths([op, other], root, ['src/driver.py'])

    def test_recovery_reopens_same_run_and_starts_one_new_stage(self):
        from cab_platform.core import run_replacement as recovery

        proof = {'source_revision': 'source', 'closure': {'receipt_id': 'block'},
                 'files': {'src/file': {'inode': 42}}, 'stage': 7, 'attempt': 3}
        run = SimpleNamespace(state='BLOCKED', configuration={'blocked_closure': 'proof'},
            review={'closure': proof['closure']}, run_id='original', project_id='project', actor='owner', save=Mock())
        with (patch.object(recovery, 'verification_access_plan', return_value=proof),
              patch.object(recovery, 'verification_access_file', return_value={'inode': 42}),
              patch.object(commands, 'revision', return_value='source'),
              patch('cab_platform.git_workspaces.source_root', return_value=Path('/tmp/project')),
              patch('cab_platform.stage_protocol._begin', return_value={'attempt': 4, 'cab': {}}) as start):
            result = recovery.resume_verification_access(run, proof, 'request')
        self.assertEqual(result['previous_attempt'], 3)
        self.assertEqual(result['attempt'], 4)
        self.assertEqual(run.state, 'WORKING')
        self.assertEqual(run.configuration['recovered_blocked_receipt'], 'block')
        self.assertNotIn('blocked_closure', run.configuration)
        start.assert_called_once()
        self.assertEqual(start.call_args.args[1]['run_id'], 'original')
        self.assertTrue(start.call_args.args[1]['restart'])

    def test_replayed_recovery_returns_receipt_before_any_new_effect(self):
        from cab_platform import run_recovery

        data = {'project_id': 'project', 'run_id': 'same-run', 'request_id': 'same-request',
                'recovery': run_recovery.WORKTREE_ACCESS, 'digest': 'proof'}
        result = {'outcome': 'retained'}
        event = SimpleNamespace(data={'fingerprint': commands.digest(data), 'receipt': result})
        with (patch.object(commands, 'run_scope', return_value=object()),
              patch('cab_platform.resource_reservations.resource_guard'),
              patch('cab_platform.stage_protocol.authority', return_value=True),
              patch.object(run_recovery.Event.objects, 'filter') as events,
              patch.object(run_recovery, 'preview') as preview):
            events.return_value.first.return_value = event
            self.assertEqual(run_recovery.apply.__wrapped__('actor', data), result)
            with self.assertRaisesRegex(commands.Refused, 'request-conflict'):
                run_recovery.apply.__wrapped__('actor', {**data, 'digest': 'different'})
        preview.assert_not_called()


if __name__ == '__main__':
    unittest.main()
