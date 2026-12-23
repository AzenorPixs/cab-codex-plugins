"""Contrôles des reçus navigateur sur le banc Docker."""

import json
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from cab_platform import docker_test_bank as bank
from cab_platform.core import commands as c
from cab_platform.core.models import Lease


class ExternalBrowserBankTests(unittest.TestCase):
    def setUp(self):
        self.payload = {'bank': 'bench', 'files': ['Dockerfile'], 'dockerfile': 'Dockerfile',
                        'port': 8080, 'path': '/result', 'browsers': ['firefox', 'chromium']}
        self.argv = [bank.COMMAND, json.dumps(self.payload)]
        self.check = bank.recipe(self.argv)
        self.resources = ['browser:bench/chromium', 'browser:bench/firefox']

    def test_browser_keys_are_scoped_to_the_verified_bank(self):
        self.assertEqual(bank.browser_resources(self.argv, 'docker:bench'), self.resources)
        self.payload['browsers'] = ['chromium', 'chromium']
        with self.assertRaisesRegex(bank.QualificationError, 'recipe-invalid'):
            bank.recipe([bank.COMMAND, json.dumps(self.payload)])

    def test_missing_or_foreign_receipt_keeps_browsers_protected(self):
        for result in (
            {'status': 'COMPLETED', 'dockerClean': True},
            {'status': 'UNKNOWN', 'dockerClean': False},
            {'status': 'COMPLETED', 'dockerClean': True, 'browser_cleanup': {
                'browsers': ['chromium', 'firefox'], 'cleanup': 'this', 'verification': 'other',
            }},
        ):
            with self.assertRaisesRegex(bank.QualificationError, 'cleanup-unverified'):
                bank.browser_proof(result, self.check, 'this')

    def test_broker_cleans_then_verifies_before_marking_the_result(self):
        calls = Mock()
        with patch.object(bank, 'cleanup', calls.clean), patch.object(bank, 'verify_browser_cleanup', calls.verify), \
                patch.object(bank, 'probe'):
            result = bank.execute(Mock(), label='this', check=self.check, headers={}, platform='linux/amd64',
                                  timeout_ms=1000)
        self.assertEqual([call[0] for call in calls.mock_calls], ['clean', 'verify'])
        self.assertEqual(bank.browser_proof(result, self.check, 'this')['verification'], 'this')
        with patch.object(bank, 'cleanup'), patch.object(bank, 'probe'), patch.object(
            bank, 'verify_browser_cleanup', side_effect=bank.QualificationError('cleanup-unverified')
        ):
            result = bank.execute(Mock(), label='this', check=self.check, headers={}, platform='linux/amd64',
                                  timeout_ms=1000)
        self.assertEqual(result['status'], 'UNKNOWN')
        self.assertFalse(result['dockerClean'])

    def test_release_checks_fencing_before_any_write(self):
        docker = SimpleNamespace(pk=17, resource_id='docker:bench', stage_attempt=4, save=Mock())
        leases = [SimpleNamespace(resource_id=key, pk=18 + i, fencing=i + 2, save=Mock())
                  for i, key in enumerate(self.resources)]
        op = SimpleNamespace(run=object(), request={'argv': self.argv}, request_id='operation', receipt_digest='digest')
        receipt = {'lease_id': 17, 'fencing': 8, 'browser_cleanup': {
            'browsers': ['chromium', 'firefox'], 'cleanup': 'this', 'verification': 'this',
        }}
        with patch.object(c, 'docker_operation_profile', return_value={'resource_key': 'docker:bench'}), \
                patch('cab_platform.resource_reservations.resource_guard'), patch.object(c, 'event'), \
                patch.object(Lease.objects, 'select_for_update') as lock, patch.object(Lease.objects, 'filter') as found:
            lock.return_value.filter.side_effect = [SimpleNamespace(first=lambda: docker), leases] * 2
            found.return_value.values_list.return_value = list(zip(self.resources, [2, 99]))
            with self.assertRaisesRegex(c.Refused, 'receipt-divergent'):
                c.release_docker_bank(op, receipt)
            docker.save.assert_not_called()
            self.assertTrue(all(not lease.save.called for lease in leases))
            found.return_value.values_list.return_value = list(zip(self.resources, [2, 3]))
            c.release_docker_bank(op, receipt)
            self.assertTrue(all(lease.state == 'RELEASED' for lease in leases))
            self.assertEqual(leases[0].evidence['request_id'], 'operation')
