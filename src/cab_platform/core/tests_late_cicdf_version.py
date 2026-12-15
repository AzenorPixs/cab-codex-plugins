"""Contrôles du contrat de préparation et de reprise CICDF."""

from contextlib import nullcontext
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from cab_platform import session_delivery as delivery
from cab_platform import undispatched_delivery_recovery as recovery
from cab_platform.core.commands import Refused
from cab_platform.core.models import Event


class LateVersionPreparationTests(SimpleTestCase):
    def setUp(self):
        self.plan = {'cicdf_prepared_version': True, 'scope': 'project',
                     'forges': [], 'debian': False, 'docker': False,
                     'project_version_after_commit': True}
        self.row = SimpleNamespace(pk=2, state='FAILED', commit_oid='', tag_oid='', plan=self.plan)
        self.steps = [{'key': key, 'state': 'PENDING', 'receipt': {}}
                      for key in delivery._delivery_keys(self.plan)]
        next(step for step in self.steps if step['key'] == 'version').update(
            state='FAILED', receipt={'error': 'session-delivery-worktree-version-unprepared'})

    def test_only_exact_failed_version_is_eligible(self):
        self.assertTrue(recovery.missing_preparation_failure(self.row, self.steps))
        for field, value in (('state', 'UNKNOWN'), ('commit_oid', 'commit'), ('tag_oid', 'tag')):
            with self.subTest(field=field), patch.object(self.row, field, value):
                self.assertFalse(recovery.missing_preparation_failure(self.row, self.steps))
        for state in ('RUNNING', 'FAILED', 'COMPLETED', 'UNKNOWN'):
            with self.subTest(downstream_state=state):
                steps = deepcopy(self.steps)
                next(step for step in steps if step['key'] == 'commit')['state'] = state
                self.assertFalse(recovery.missing_preparation_failure(self.row, steps))

    def test_other_version_error_or_downstream_receipt_refuses(self):
        steps = deepcopy(self.steps)
        next(step for step in steps if step['key'] == 'version')['receipt']['error'] = 'another-error'
        self.assertFalse(recovery.missing_preparation_failure(self.row, steps))
        steps = deepcopy(self.steps)
        next(step for step in steps if step['key'] == 'commit')['receipt']['intent'] = True
        self.assertFalse(recovery.missing_preparation_failure(self.row, steps))

    def test_requires_matching_attestation_without_unknown_preparation(self):
        with patch.object(Event.objects, 'filter') as events:
            prepared = events.return_value.order_by.return_value.first
            prepared.return_value = None
            with self.assertRaisesRegex(Refused, 'session-delivery-worktree-version-unprepared'):
                delivery.prepared_version_event('run', '0.0.1')
            self.assertEqual(events.call_args.kwargs['data__receipt__version'], '0.0.1')
            prepared.return_value = SimpleNamespace(pk=11)
            events.return_value.exists.return_value = True
            with self.assertRaisesRegex(Refused, 'package-version-outcome-unknown'):
                delivery.prepared_version_event('run', '0.0.1')
            events.return_value.exists.return_value = False
            self.assertEqual(delivery.prepared_version_event('run', '0.0.1').pk, 11)

    def test_repeat_application_reads_receipt_without_dispatch(self):
        actor = SimpleNamespace(active=True, pk='system-admin', uid=0, role='admin')
        data = {'action': 'reconcile_unstarted_delivery', 'project_id': 'project',
                'run_id': 'run', 'delivery_id': 2, 'request_id': 'same-receipt',
                'expected_digest': 'b' * 64, 'authorization': 'Validation du même reçu avant tout effet.'}
        previous = SimpleNamespace(data={'request_digest': recovery.c.digest(data),
                                         'receipt': {'delivery_id': 2, 'effects_issued': False}})
        with (patch.object(recovery, 'git_guard', side_effect=nullcontext),
              patch.object(recovery.transaction, 'atomic', side_effect=nullcontext),
              patch.object(recovery.c, 'run_scope'),
              patch.object(recovery.GitDelivery.objects, 'select_for_update') as rows,
              patch.object(recovery.Event.objects, 'filter') as events,
              patch.object(recovery, 'before_effect_snapshot') as snapshot):
            rows.return_value.filter.return_value.first.return_value = self.row
            events.return_value.first.return_value = previous
            self.assertEqual(recovery.dispatch_before_effect(actor, data), previous.data['receipt'])
            with self.assertRaisesRegex(Refused, 'unstarted-delivery-request-conflict'):
                recovery.dispatch_before_effect(actor, {**data, 'expected_digest': 'c' * 64})
            snapshot.assert_not_called()
