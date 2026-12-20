"""Reprise d'un reçu Git NV avec un sous-ensemble des forges déjà attesté."""
from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings
from django.db import OperationalError

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import postcommit_delivery_recovery as recovery, session_delivery
from cab_platform.core.commands import Refused


class AttestedForgeRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.commit = 'b' * 40
        self.previous = 'a' * 40
        self.targets = [
            {'name': name, 'branch': 'main', 'remote': self.previous,
             'signature': name.lower(), 'tag_snapshot': 'frozen-tags'}
            for name in ('FORGEJO', 'GITHUB', 'GITLAB')
        ]
        self.delivery = SimpleNamespace(
            pk=42, version='4.27.6', project=object(), run=object(), concurrent=False,
            commit_oid=self.commit, tag_oid='', plan={
                'git_only': True, 'preserve_version': True, 'forges': self.targets,
                'docker': False, 'debian': False, 'package_identity': False,
                'env_sha256': 'source-settings',
            },
        )
        self.steps = {key: {'key': key, 'state': 'PENDING', 'receipt': {}}
                      for key in session_delivery._delivery_keys(self.delivery.plan)}
        self.steps['version'].update(state='SKIPPED', receipt={
            'reason': 'NV', 'after_sha256': 'source-settings',
        })
        self.steps['version-projection'].update(state='SKIPPED', receipt={'reason': 'NV'})
        self.steps['commit'].update(state='COMPLETED', receipt={
            'state': 'COMPLETED', 'commit': self.commit, 'tag': None, 'tag_oid': None,
        })
        self.reservations = self.enterContext(patch.object(recovery.GitDeliveryReservation.objects, 'filter'))
        self.reservations.return_value.exists.return_value = False

    def complete(self, name, *, verified=False):
        receipt = {'branch': 'main', 'commit': self.commit, 'tag': None, 'verified': True}
        self.steps['forge:' + name].update(state='COMPLETED', receipt={
            **receipt, 'previous': self.previous, 'tag_oid': None,
        })
        if verified:
            self.steps['verify:' + name].update(state='COMPLETED', receipt=receipt)

    def verify_progress(self):
        completed = recovery.attested_forge_steps(self.delivery, self.steps)
        recovery.verify_steps(self.delivery, list(self.steps.values()), completed=completed)
        return completed

    def test_retains_forgejo_and_checks_original_refs_for_remaining_forges(self):
        self.complete('FORGEJO')
        before = deepcopy(self.steps)
        progress = self.verify_progress()
        self.assertEqual(progress, ('forge:FORGEJO',))
        observed = deepcopy(self.targets)
        observed[0]['remote'] = self.commit
        with patch.object(session_delivery, 'delivery_preflight', return_value={'forges': observed}):
            self.assertEqual(recovery.observe_forges(self.delivery, progress), {'forges': observed})
        self.assertEqual(self.steps, before)
        self.reservations.assert_called_once_with(delivery=self.delivery, step__in={'forge:GITHUB', 'forge:GITLAB'})

    def test_same_proof_for_other_forge_and_completed_verification(self):
        self.complete('GITHUB')
        self.assertEqual(self.verify_progress(), ('forge:GITHUB',))
        self.complete('FORGEJO', verified=True)
        self.complete('GITLAB')
        self.assertEqual(self.verify_progress(), ('forge:FORGEJO', 'forge:GITHUB', 'forge:GITLAB', 'verify:FORGEJO'))

    def test_refuses_uncertain_dispatch_and_unreleased_progress(self):
        self.complete('FORGEJO')
        self.steps['forge:GITHUB']['state'] = 'UNKNOWN'
        with self.assertRaisesRegex(Refused, 'postcommit-downstream-dispatched'):
            self.verify_progress()
        self.steps['forge:GITHUB']['state'] = 'PENDING'
        self.reservations.return_value.exists.return_value = True
        with self.assertRaisesRegex(Refused, 'postcommit-downstream-dispatched'):
            self.verify_progress()

    def test_refuses_receipt_divergence_and_tag_drift(self):
        self.complete('FORGEJO')
        progress = self.verify_progress()
        observed = deepcopy(self.targets)
        observed[0].update(remote=self.commit, tag_snapshot='foreign-tags')
        with patch.object(session_delivery, 'delivery_preflight', return_value={'forges': observed}):
            with self.assertRaisesRegex(Refused, 'postcommit-forge-references-divergent'):
                recovery.observe_forges(self.delivery, progress)
        self.steps['forge:FORGEJO']['receipt']['commit'] = 'c' * 40
        with self.assertRaisesRegex(Refused, 'postcommit-forge-receipt-divergent'):
            self.verify_progress()

    def test_same_request_reads_original_receipt_and_rejects_another_intention(self):
        self.delivery.refresh_from_db = Mock()
        receipt = {'delivery_id': 42, 'commit_replayed': False}
        prior = SimpleNamespace(data={'fingerprint': 'intent-a', 'receipt': receipt})
        with patch.object(recovery.Event.objects, 'filter') as events, \
             patch.object(session_delivery, '_delivery_view', return_value={'state': 'COMPLETED'}):
            events.return_value.first.return_value = prior
            self.assertEqual(recovery._prior(self.delivery, 'request', 'intent-a')['receipt'], receipt)
            with self.assertRaisesRegex(Refused, 'postcommit-request-conflict'):
                recovery._prior(self.delivery, 'request', 'intent-b')


class GitProgressTransactionTests(unittest.TestCase):
    def test_projection_deadlock_preserves_the_attested_step(self):
        error = OperationalError('deadlock')
        error.sqlstate = '40P01'
        with patch.object(session_delivery, '_record_step') as record, \
             patch.object(session_delivery, '_publish_delivery', side_effect=[error, None]) as project, \
             patch('time.sleep'):
            session_delivery._set_step(42, 'forge:FORGEJO', 'COMPLETED', {'verified': True})
        record.assert_called_once_with(42, 'forge:FORGEJO', 'COMPLETED', {'verified': True})
        self.assertEqual(project.call_count, 2)

    def test_dispatch_receipt_is_persisted_before_the_caller_can_send(self):
        error = OperationalError('deadlock')
        error.sqlstate = '40P01'
        with patch.object(session_delivery, '_record_step_dispatch', side_effect=[error, None]) as record, \
             patch('time.sleep'):
            session_delivery._update_step_receipt(42, 'forge:GITHUB', {'commit': 'head'})
        self.assertEqual(record.call_count, 2)
        self.assertEqual(record.call_args_list[0], record.call_args_list[1])
