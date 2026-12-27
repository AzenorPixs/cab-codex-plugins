"""Vérifie les preuves et les frontières de la réouverture administrative."""

from pathlib import Path
import sys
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

from cab_platform.core import blocked_verification_recovery as recovery
from cab_platform.core import commands as c


class CheckReceiptTests(unittest.TestCase):
    def setUp(self):
        self.receipt = {'exit_code': 1, 'dispatched': True, 'source_revision': 'source'}
        self.operation = SimpleNamespace(
            state='COMPLETED', receipt=self.receipt, receipt_digest=c.digest(self.receipt),
            request_id='verification', source_revision='source',
            request={'phase': 'verification', 'generation': 1},
        )
        self.run = SimpleNamespace(generation=1, operation_set=Mock())
        self.run.operation_set.filter.return_value.order_by.return_value = [self.operation]

    def test_completed_failure_is_kept_as_evidence(self):
        self.assertEqual(recovery.check_receipts(self.run, [4]),
                         {'verification': c.digest(self.receipt)})

    def test_unknown_or_modified_receipt_is_rejected(self):
        self.operation.state = 'UNKNOWN'
        with self.assertRaisesRegex(c.Refused, 'blocked-verification-check-receipt-divergent'):
            recovery.check_receipts(self.run, [4])
        self.operation.state = 'COMPLETED'
        self.receipt['exit_code'] = 0
        with self.assertRaisesRegex(c.Refused, 'blocked-verification-check-receipt-divergent'):
            recovery.check_receipts(self.run, [4])

    def test_success_only_and_incomplete_batches_are_rejected(self):
        self.receipt['exit_code'] = 0
        self.operation.receipt_digest = c.digest(self.receipt)
        with self.assertRaisesRegex(c.Refused, 'blocked-verification-failed-check-required'):
            recovery.check_receipts(self.run, [4])
        with self.assertRaisesRegex(c.Refused, 'blocked-verification-checks-missing'):
            recovery.check_receipts(self.run, [4, 5])


class ReopenCommandTests(unittest.TestCase):
    def setUp(self):
        self.actor = SimpleNamespace(pk='admin', role='admin', active=True, uid=0)
        closure = {'receipt_id': 'blocked-before-publication'}
        passage = {'stage': 7, 'attempt': 3, 'validated': False}
        self.run = SimpleNamespace(run_id='original-run', session_id='original-session',
                                   stage=7, state='BLOCKED', review={'closure': closure}, save=Mock(),
                                   configuration={'blocked_closure': 'intent',
                                                  'stage_protocol': {'current': passage}})
        self.proof = {'attempt': 3, 'mandates': ['CAB', 'GIT', 'CICDF'], 'closure': closure,
                      'checks': {'verification': 'original-digest'}}
        self.data = {'run_id': self.run.run_id, 'project_id': 'project'}
        self.apply_data = {**self.data, 'request_id': 'undo-without-execution',
                           'evidence_digest': c.digest(self.proof),
                           'authorization': 'Le développeur autorise la réouverture à Vérifications.'}
        self.enterContext(patch.object(recovery, 'git_guard'))
        self.enterContext(patch.object(recovery, 'resource_guard'))
        self.enterContext(patch.object(c, 'run_scope', return_value=self.run))
        self.read_proof = self.enterContext(patch.object(recovery, 'recovery_proof', return_value=self.proof))
        self.emit = self.enterContext(patch.object(c, 'event'))
        query = self.enterContext(patch.object(recovery.Event.objects, 'filter'))
        self.prior = query.return_value.first
        self.prior.return_value = None

    def test_preview_does_not_change_the_run(self):
        result = recovery.command.__wrapped__(self.actor, self.data)
        self.assertFalse(result['effects_issued'])
        self.assertEqual(result['evidence_digest'], c.digest(self.proof))
        self.run.save.assert_not_called()
        self.emit.assert_not_called()

    def test_reopening_keeps_the_failed_attempt_and_does_not_restart_checks(self):
        original_passage = self.run.configuration['stage_protocol']['current']
        result = recovery.command.__wrapped__(self.actor, self.apply_data, apply=True)
        self.assertEqual(result['state'], 'WORKING')
        self.assertEqual(result['stage'], 7)
        self.assertEqual(result['attempt'], 3)
        self.assertEqual(result['mandates'], ['CAB', 'GIT', 'CICDF'])
        self.assertFalse(result['checks_started'])
        self.assertIs(self.run.configuration['stage_protocol']['current'], original_passage)
        self.assertEqual(self.emit.call_args.args[2]['proof']['checks'], self.proof['checks'])
        self.assertNotIn('blocked_closure', self.run.configuration)
        self.prior.return_value = SimpleNamespace(data=self.emit.call_args.args[2])
        self.assertEqual(recovery.command.__wrapped__(self.actor, self.apply_data, apply=True), result)
        self.run.save.assert_called_once()
        with self.assertRaisesRegex(c.Refused, 'blocked-verification-request-conflict'):
            recovery.command.__wrapped__(self.actor, {**self.apply_data, 'authorization': 'Une autre intention explicite.'}, apply=True)

    def test_stale_preview_and_nonadministrator_are_rejected(self):
        self.read_proof.return_value = {**self.proof, 'attempt': 4}
        with self.assertRaisesRegex(c.Refused, 'blocked-verification-preview-stale'):
            recovery.command.__wrapped__(self.actor, self.apply_data, apply=True)
        self.actor.uid = 1000
        with self.assertRaisesRegex(c.Refused, 'blocked-verification-admin-required'):
            recovery.command.__wrapped__(self.actor, self.data)
        self.run.save.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
