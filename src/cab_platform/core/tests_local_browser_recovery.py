"""Contrôles des preuves de restitution d'un navigateur local."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

from cab_platform import local_browser_recovery as recovery
from cab_platform.core import commands as c


class LocalBrowserRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(TemporaryDirectory())
        self.root = Path(self.directory)
        self.enterContext(patch.object(recovery, 'WORKSHOP_ROOT', self.root))
        self.run = SimpleNamespace(pk=31, project_id='project', change='change', run_id='run',
                                   session_id='session', generation=2, actor=SimpleNamespace(uid=self.root.stat().st_uid))
        self.current = {'stage': 7, 'attempt': 3}
        self.workshop = self.root / 'project/.cab-tests/change/run'
        self.workshop.mkdir(parents=True)
        status = self.workshop.stat()
        self.workshop_record = SimpleNamespace(path=str(self.workshop), device=status.st_dev,
                                               inode=status.st_ino, uid=status.st_uid)
        self.enterContext(patch.object(recovery.Workshop.objects, 'filter')).return_value.first.return_value = (
            self.workshop_record
        )
        self.chromium = self.lease(11, 'browser:chromium')
        self.firefox = self.lease(12, 'browser:firefox')
        self.leases = self.enterContext(patch.object(recovery.Lease.objects, 'filter'))
        self.leases.return_value.order_by.return_value = [self.chromium, self.firefox]
        self.enterContext(patch.object(recovery, 'bank_proof', return_value=()))
        self.stopped = self.enterContext(patch.object(recovery, 'process_stopped', return_value=True))
        self.activities = self.enterContext(patch.object(recovery, 'bank_activity', side_effect=self.activity))
        self.operations = {lease.resource_id: self.operation(lease.resource_id)
                           for lease in (self.chromium, self.firefox)}

    @staticmethod
    def lease(identifier, resource):
        return SimpleNamespace(pk=identifier, resource_id=resource, fencing=8, created=object(), evidence={},
                               save=MagicMock(), state='HELD')

    def operation(self, resource):
        request = {'kind': 'local', 'generation': self.run.generation, 'session_id': self.run.session_id,
                   'resources': [resource]}
        receipt = {'dispatched': True, 'execution_environment': 'sandbox', 'request_id': resource,
                   'input_digest': 'digest', 'executor': {'pid': 74}}
        return SimpleNamespace(run_id=self.run.pk, state='COMPLETED', dispatched=True, request=request,
                               receipt=receipt, receipt_digest=c.digest(receipt),
                               request_id=resource, input_digest='digest')

    def activity(self, run_id, resource, created):
        self.assertEqual(run_id, self.run.pk)
        lease = self.chromium if resource == self.chromium.resource_id else self.firefox
        self.assertIs(created, lease.created)
        result = MagicMock()
        result.select_related.return_value.order_by.return_value = [
            SimpleNamespace(operation=self.operations[resource], state='RELEASED'),
        ]
        return result

    def test_isolated_chromium_and_firefox_can_be_reconciled(self):
        proof = recovery._preview(self.run, self.current)
        self.assertEqual([lease['resource'] for lease in proof['leases']], ['browser:chromium', 'browser:firefox'])
        self.assertEqual(proof['leases'][0]['operations'][0]['sha256'],
                         self.operations['browser:chromium'].receipt_digest)
        self.assertEqual(proof['attempt'], 3)
        self.assertTrue(all(lease.state == 'HELD' for lease in (self.chromium, self.firefox)))

    def mark_candidate(self, operation):
        candidate = 'a' * 64
        operation.request.update(ted_candidate=True, ted_environment=candidate)
        operation.receipt.update(execution_environment='ted-candidate', ted_environment=candidate)
        operation.receipt_digest = c.digest(operation.receipt)

    def test_ted_candidate_receipt_can_reconcile_its_browser(self):
        operation = self.operations['browser:chromium']
        self.mark_candidate(operation)
        proof = recovery._preview(self.run, self.current)
        self.assertEqual(proof['leases'][0]['operations'], [
            {'request_id': operation.request_id, 'sha256': operation.receipt_digest},
        ])
        self.stopped.return_value = False
        self.assertIsNone(recovery._preview(self.run, self.current))

    def test_ted_candidate_refuses_missing_marker_or_divergent_fingerprint(self):
        for field in ('ted_candidate', 'ted_environment'):
            with self.subTest(field=field):
                operation = self.operations['browser:chromium']
                self.mark_candidate(operation)
                operation.request.pop(field)
                proof = recovery._preview(self.run, self.current)
                self.assertEqual([lease['resource'] for lease in proof['leases']], ['browser:firefox'])
        self.mark_candidate(operation)
        operation.receipt['ted_environment'] = 'b' * 64
        operation.receipt_digest = c.digest(operation.receipt)
        proof = recovery._preview(self.run, self.current)
        self.assertEqual([lease['resource'] for lease in proof['leases']], ['browser:firefox'])

    def test_profile_or_unknown_effect_excludes_only_its_lease(self):
        (self.workshop / 'firefox-profile-recipe').mkdir()
        proof = recovery._preview(self.run, self.current)
        self.assertEqual([lease['resource'] for lease in proof['leases']], ['browser:chromium'])
        self.operations['browser:chromium'].state = 'UNKNOWN'
        self.assertIsNone(recovery._preview(self.run, self.current))

    def test_foreign_or_untrusted_operation_does_not_prove_restitution(self):
        self.operations['browser:chromium'].run_id = 12
        self.operations['browser:firefox'].receipt['output'] = 'workspace clean'
        self.assertIsNone(recovery._preview(self.run, self.current))

    def test_replaced_workshop_or_live_executor_refuse_preview(self):
        self.workshop_record.inode += 1
        self.assertIsNone(recovery._preview(self.run, self.current))
        self.workshop_record.inode -= 1
        self.stopped.return_value = False
        self.assertIsNone(recovery._preview(self.run, self.current))

    def test_apply_rechecks_profile_and_releases_only_expected_leases(self):
        proof = recovery._preview(self.run, self.current)
        self.run.operation_set = MagicMock()
        self.run.operation_set.filter.return_value.exclude.return_value.exists.return_value = False
        select = self.enterContext(patch.object(recovery.Lease.objects, 'select_for_update'))
        select.return_value.get.side_effect = [self.chromium, self.firefox]
        self.enterContext(patch.object(recovery, 'resource_guard'))
        self.enterContext(patch('cab_platform.stage_reservations.current', return_value=self.current))
        (self.workshop / 'firefox-profile-race').mkdir()
        with self.assertRaisesRegex(c.Refused, 'run-recovery-preview-stale'):
            recovery.apply(self.run, proof, 'same-request')
        self.chromium.save.assert_not_called()
        (self.workshop / 'firefox-profile-race').rmdir()
        result = recovery.apply(self.run, proof, 'same-request')
        self.assertEqual(result['resources'], ['browser:chromium', 'browser:firefox'])
        self.assertEqual(self.chromium.evidence['request_id'], 'same-request')
        self.assertEqual(self.firefox.state, 'RELEASED')
