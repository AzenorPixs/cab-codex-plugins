"""Contrôles PostgreSQL de l’amendement du cadrage navigateur."""

from concurrent.futures import ThreadPoolExecutor

from django.db import close_old_connections
from django.test import TransactionTestCase

from cab_platform import stage_reservations as reservations
from cab_platform.core import commands as c
from cab_platform.core.models import Actor, Event, Lease, Operation, Project, Resource, Run


class BrowserResourceAmendmentTests(TransactionTestCase):
    # Flush cascades to the migration-managed projections in the disposable database.
    available_apps = ['cab_platform.core']

    def setUp(self):
        self.project = Project.objects.create(id='browser-project', root='/test-cab/browser', owner_uid=1000)
        self.actor = Actor.objects.create(id='owner', uid=1000, agent='codex', token_hash='owner-test-hash')
        self.actor.projects.add(self.project)
        self.run = Run.objects.create(
            project=self.project, run_id='browser-run', session_id='session', actor=self.actor, mode='direct',
            change='browser-change', stage=6, cycle_steps=12,
            configuration={'stage_reservations': True, 'stage_protocol': {'current': {'stage': 6, 'attempt': 3}},
                           'ted': {'state': 'RESTORED'}},
            mandate={'resources': ['docker:fixture'], 'framing_digest': c.digest({'initial': True})},
        )
        self.packet = {
            'project_id': self.project.pk, 'run_id': self.run.run_id, 'session_id': self.run.session_id,
            'generation': self.run.generation, 'request_id': 'browser-amend-1',
            'expected_framing_digest': self.run.mandate['framing_digest'],
            'resources': ['browser:chromium', 'browser:firefox'],
            'authorization': 'Le développeur autorise Chromium et Firefox sur ce RUN.',
        }

    def amend(self, **overrides):
        return reservations.amend_browser_resources(self.actor, {**self.packet, **overrides})

    def test_existing_ted_run_preserves_proofs_and_requires_a_new_attempt(self):
        prior = Event.objects.create(project=self.project, run=self.run, kind='ted-restored', data={'receipt': 'kept'})
        with self.assertRaisesRegex(c.Refused, 'resource-outside-mandate'):
            reservations.manifest(self.run, {'stage': 7, 'reservations': {
                'write_paths': [], 'resources': self.packet['resources'],
            }})
        receipt = self.amend()
        self.run.refresh_from_db()
        self.assertEqual(self.run.mandate['resources'], ['docker:fixture', *self.packet['resources']])
        self.assertEqual(self.run.mandate['framing_digest'], receipt['framing_digest'])
        self.assertEqual(self.run.generation, self.packet['generation'])
        self.assertEqual(Event.objects.get(pk=prior.pk).data, {'receipt': 'kept'})
        self.assertEqual(reservations.current(self.run)['attempt'], 3)
        self.assertFalse(Lease.objects.filter(run=self.run).exists())
        self.assertEqual(reservations.manifest(self.run, {'stage': 7, 'reservations': {
            'write_paths': [], 'resources': self.packet['resources'],
        }})['resources'], self.packet['resources'])
        with self.assertRaisesRegex(c.Refused, 'stage-reservation-required'):
            reservations.require_uses(self.run, resources=self.packet['resources'])

    def test_piloted_run_accepts_a_subset_only_from_its_orchestrator(self):
        authority = Actor.objects.create(
            id='pilot', uid=1001, agent='codex', role='orchestrator', token_hash='pilot-test-hash',
        )
        authority.projects.add(self.project)
        self.run.mode = 'piloted'
        self.run.stage = 7
        self.run.configuration = {'stage_reservations': True, 'stage_protocol': {'current': {'stage': 7}}}
        self.run.mandate = {**self.run.mandate, 'orchestrator_id': authority.pk}
        self.run.save()
        with self.assertRaisesRegex(c.Refused, 'browser-resource-amend-authority-required'):
            self.amend()
        receipt = reservations.amend_browser_resources(authority, {
            **self.packet, 'resources': ['browser:firefox'],
        })
        self.assertEqual(receipt['resources_added'], ['browser:firefox'])

    def test_replay_and_stale_request_are_distinguished(self):
        receipt = self.amend()
        self.assertEqual(self.amend(resources=['browser:firefox', 'browser:chromium']), receipt)
        with self.assertRaisesRegex(c.Refused, 'browser-resource-amend-request-conflict'):
            self.amend(resources=['browser:firefox'])
        with self.assertRaisesRegex(c.Refused, 'browser-resource-amend-stale'):
            self.amend(request_id='browser-amend-2')

    def test_concurrent_same_request_reuses_one_receipt(self):
        def work():
            close_old_connections()
            try:
                return self.amend()
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            receipts = list(pool.map(lambda _: work(), range(2)))
        self.assertEqual(receipts[0], receipts[1])
        self.assertEqual(Event.objects.filter(run=self.run, kind='browser-resources-amended').count(), 1)

    def test_unknown_operation_and_held_resources_protect_the_run(self):
        request = Operation.objects.create(
            run=self.run, request_id='unknown', input_digest=c.digest({}), state='UNKNOWN',
        )
        with self.assertRaisesRegex(c.Refused, 'closure-effects-protected'):
            self.amend()
        request.state = 'COMPLETED'
        request.save(update_fields=['state'])
        resource = Resource.objects.create(key='docker:fixture')
        Lease.objects.create(resource=resource, run=self.run, fencing=1)
        with self.assertRaisesRegex(c.Refused, 'closure-effects-protected'):
            self.amend()

    def test_outside_resources_invalid_identity_and_frozen_source_are_refused(self):
        with self.assertRaisesRegex(c.Refused, 'browser-resource-amend-invalid'):
            self.amend(resources=['browser:chromium', 'docker:fixture'])
        with self.assertRaisesRegex(c.Refused, 'browser-resource-amend-run-divergent'):
            self.amend(generation=self.run.generation + 1)
        self.run.mandate = {**self.run.mandate, 'native_frozen_at': 'confirmed'}
        self.run.save(update_fields=['mandate'])
        with self.assertRaisesRegex(c.Refused, 'browser-resource-amend-protected'):
            self.amend()
