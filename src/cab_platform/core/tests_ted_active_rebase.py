"""Contrôles de la reprise TED active après une installation CABU."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from cab_platform import ted_active_rebase as reprise, ted_host as host
from cab_platform.core import commands as c
from cab_platform.paths import atomic_json, read_json


class TedActiveRebaseTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))
        self.state = self.base / 'state'
        self.ledger = self.state / 'ted-stateful'
        self.ledger.mkdir(parents=True)
        self.operations = self.ledger / 'cab-postgresql'
        self.operations.mkdir()
        self.web = self.base / 'web'
        self.web.mkdir()
        self.enterContext(patch.object(reprise, 'STATE', self.state))
        self.enterContext(patch.object(reprise.ted_stateful_cab, 'OPERATIONS', self.operations))
        self.enterContext(patch.object(reprise.ted_stateful_cab.CabAdapter, 'fingerprint', return_value='hook'))
        self.run = SimpleNamespace(project_id='project', run_id='run', generation=3)
        self.baseline = {'runtime': 'previous-runtime', 'schema': 'schema'}
        self.candidate = {**self.baseline, 'runtime': 'tested-runtime'}
        self.record = {
            'root': str(self.web), 'web_active': 'active-web', 'web_baseline': 'previous-web',
            'files': {'frontend/src/route.ts': {'baseline': 'original', 'current': 'changed',
                                                'deployed': 'frontend/src/route.ts'}},
            'stateful_baseline': self.baseline, 'stateful_current': self.candidate,
        }
        self.slot = host.web_slot(self.run, self.record)
        self.slot.mkdir(mode=0o700)
        (self.slot / 'resources').mkdir()
        rev = host.web_build_revision(self.record)
        self.operation = host.stateful_operation_id(self.run, self.record, rev, self.record['web_active'])
        self.intent = {
            'root': self.record['root'], 'baseline': 'previous-web', 'candidate': 'active-web',
            'source_revision': rev, 'stateful_operation': self.operation, 'stateful_apply_issued': True,
            'stateful_candidate': self.candidate,
        }
        atomic_json(self.slot / 'intent.json', self.intent)
        self.runtime = {'state': 'APPLIED', 'baseline': self.baseline, 'candidate': self.candidate,
                        'plan': {'identity': {'project': 'project', 'run': 'run', 'generation': 3},
                                 'migration': None, 'operations': []}}
        self.runtime_path = self.operations / (self.operation + '.json')
        atomic_json(self.runtime_path, self.runtime)
        self.controller_path = self.ledger / 'cab.json'
        self.controller = {'target': 'cab'}
        self.current = {'operation': self.operation, 'hook': 'hook',
                        'receipt': {**self.candidate, 'state': 'APPLIED'}}
        atomic_json(self.controller_path, self.current)
        self.revision = self.enterContext(patch.object(reprise.ted_web, 'revision', return_value='previous-web'))
        self.enterContext(patch.object(reprise.ted_web, 'trusted'))

    def test_restoration_proof_matches_original_web_and_runtime(self):
        point = reprise.restoration_point(self.run, self.record)
        self.assertEqual(point, (self.slot, self.operation,
                                 {'web': c.digest(self.intent), 'runtime': c.digest(self.runtime)}))
        self.revision.return_value = 'divergent'
        with self.assertRaisesRegex(c.Refused, 'restore-point-divergent'):
            reprise.restoration_point(self.run, self.record)

    def test_pending_or_stateful_migration_remains_protected(self):
        atomic_json(self.runtime_path, {**self.runtime, 'state': 'APPLYING'})
        with self.assertRaisesRegex(c.Refused, 'runtime-restore-unverified'):
            reprise.restoration_point(self.run, self.record)
        atomic_json(self.runtime_path, {**self.runtime, 'plan': {**self.runtime['plan'], 'migration': 'add_model'}})
        with self.assertRaisesRegex(c.Refused, 'runtime-restore-unverified'):
            reprise.restoration_point(self.run, self.record)

    def test_lost_reply_keeps_original_point_and_reads_same_operation(self):
        desire = {'request_id': 'same-native-request', 'package': 'attested-package'}

        def complete(*args, **kwargs):
            atomic_json(self.controller_path, {**self.current, 'released': True})
            raise OSError('response interrupted')

        with patch.object(reprise.ted_web, 'stateful_request', side_effect=complete) as native:
            with self.assertRaises(OSError):
                reprise.complete_previous(self.slot, self.operation, self.controller, self.record, desire)
            self.assertEqual(read_json(self.slot / reprise.JOURNAL), {**desire, 'controller': self.current})
            reprise.complete_previous(self.slot, self.operation, self.controller, self.record, desire)
            native.assert_called_once_with(self.controller, 'complete', operation=self.operation)
            with self.assertRaisesRegex(c.Refused, 'request-conflict'):
                reprise.complete_previous(self.slot, self.operation, self.controller, self.record,
                                           {**desire, 'request_id': 'different'})
        self.assertEqual(read_json(self.runtime_path), self.runtime)
        self.assertEqual(read_json(self.slot / 'intent.json'), self.intent)

    def test_new_slot_and_operation_do_not_overwrite_prior_restore_point(self):
        current = {**self.record, 'web_slot_epoch': 'new-intent'}
        self.assertNotEqual(host.web_slot(self.run, current), self.slot)
        rev = host.web_build_revision(current)
        self.assertNotEqual(host.stateful_operation_id(self.run, current, rev, current['web_active']), self.operation)
        self.assertTrue(self.slot.is_dir())

    def test_edited_source_must_match_previous_candidate_and_package(self):
        run = SimpleNamespace(project=SimpleNamespace(root=str(self.base)))
        with patch.object(host, 'deployment_source_root', return_value=self.base), \
                patch.object(host, 'file', return_value={'digest': 'original'}), \
                patch.object(host, 'deployment_file', return_value={'digest': 'changed', 'text': 'owned source'}):
            observed = reprise.verified_candidate(run, self.record)
        self.assertEqual(observed['frontend/src/route.ts']['text'], 'owned source')
        with patch.object(host, 'deployment_source_root', return_value=self.base), \
                patch.object(host, 'file', return_value={'digest': 'foreign'}), \
                patch.object(host, 'deployment_file', return_value={'digest': 'changed'}):
            with self.assertRaisesRegex(c.Refused, 'source-divergent'):
                reprise.verified_candidate(run, self.record)

    def test_installed_package_and_equal_schema_are_required(self):
        controller = {'target': 'cab', 'adapter': 'cab-postgresql', 'managed': True}
        adapter = {'root': str(reprise.ted_package.ROOT / 'web'), 'stateful': controller}
        record = {**self.record, 'web_adapter': adapter, 'version': '4.28.1', 'marker_digest': 'before'}
        run = SimpleNamespace(project=object())
        checks = self.enterContext(patch.object(reprise.GitDeliveryStep.objects, 'filter'))
        checks.return_value.exists.return_value = True
        verified = self.enterContext(patch('cab_platform.system_updates.verified_local_installation',
                                            return_value={'package_sha256': 'published-package'}))
        with patch.object(host, 'resolve_web_adapter', return_value=adapter), \
                patch.object(host, 'source_version', return_value='4.28.3'), \
                patch.object(reprise.ted_web, 'version', return_value=('4.28.3', 'after')), \
                patch.object(reprise.ted_stateful_cab.CabAdapter, 'preflight') as live:
            live.return_value = ({'runtime': 'package-runtime', 'schema': 'schema'}, {})
            self.assertEqual(reprise.verify_installation(run, record)[3], 'published-package')
            checks.return_value.exists.return_value = False
            with self.assertRaisesRegex(c.Refused, 'installation-unverified'):
                reprise.verify_installation(run, record)
            checks.return_value.exists.return_value = True
            live.return_value = ({'runtime': 'package-runtime', 'schema': 'foreign-schema'}, {})
            with self.assertRaisesRegex(c.Refused, 'schema-divergent'):
                reprise.verify_installation(run, record)
        verified.assert_called_with('4.28.3')


class TedRestartSourcesTests(unittest.TestCase):
    def setUp(self):
        from hashlib import sha256

        base = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(host, 'STATE', base / 'state'))
        self.run = SimpleNamespace(pk=17, project_id='project', run_id='run', generation=3)
        self.workshop = base / 'candidate'
        self.workshop.mkdir()
        self.source = 'frontend/index.html'
        self.text = '<p>candidat</p>\n'
        self.digest = sha256(self.text.encode()).hexdigest()
        self.record = {
            'profile': 'active-web', 'state': 'ACTIVE', 'root': str(base / 'web'),
            'web_baseline': 'installed-web', 'web_source': str(self.workshop),
            'files': {self.source: {'deployed': self.source, 'current': self.digest, 'baseline': None}},
        }
        self.slot = host.web_slot(self.run, self.record)
        self.slot.mkdir(mode=0o700)
        self.intent = {'root': self.record['root'], 'baseline': 'installed-web',
                       'source_revision': host.web_build_revision(self.record)}
        atomic_json(self.slot / 'intent.json', self.intent)
        self.read = self.enterContext(patch.object(host, 'file', return_value={
            'digest': self.digest, 'text': self.text, 'editable': True,
        }))

    def test_missing_workshop_reads_the_attested_sources_on_each_retry(self):
        host.preserve_web_candidate_sources(self.run, self.record, self.slot, self.intent)
        self.workshop.rmdir()
        self.read.reset_mock()
        for _ in range(2):
            present = host.deployment_file(self.run, self.record, self.source)
            self.assertEqual(present['digest'], self.digest)
            self.assertEqual(present['text'], self.text)
            self.assertFalse(present['editable'])
        self.read.assert_not_called()
        self.assertEqual(read_json(self.slot / 'intent.json'), self.intent)

    def test_missing_or_changed_sources_are_refused(self):
        self.workshop.rmdir()
        with self.assertRaisesRegex(c.Refused, 'ted-candidate-sources-unavailable'):
            host.deployment_file(self.run, self.record, self.source)
        self.workshop.mkdir()
        host.preserve_web_candidate_sources(self.run, self.record, self.slot, self.intent)
        self.workshop.rmdir()
        path = host.web_candidate_sources_path(self.run, self.slot, self.intent['source_revision'])
        atomic_json(path, {self.source: 'divergent'})
        with self.assertRaisesRegex(c.Refused, 'ted-candidate-sources-divergent'):
            host.deployment_file(self.run, self.record, self.source)

    def test_existing_workshop_still_detects_a_source_change(self):
        host.preserve_web_candidate_sources(self.run, self.record, self.slot, self.intent)
        self.read.return_value = {'digest': 'divergent', 'text': None}
        with self.assertRaisesRegex(c.Refused, 'ted-deployment-drift'):
            host.inspect_files(self.run, self.record)

    def test_previous_generation_keeps_a_distinct_snapshot(self):
        host.preserve_web_candidate_sources(self.run, self.record, self.slot, self.intent)
        original = host.web_candidate_sources_path(self.run, self.slot, self.intent['source_revision'])
        rebased = {**self.record, 'web_slot_epoch': 'new-generation'}
        new_slot = host.web_slot(self.run, rebased)
        new_slot.mkdir(mode=0o700)
        new_intent = {**self.intent, 'source_revision': host.web_build_revision(rebased)}
        new_intent.pop('candidate_sources')
        host.preserve_web_candidate_sources(self.run, rebased, new_slot, new_intent)
        successor = host.web_candidate_sources_path(self.run, new_slot, new_intent['source_revision'])
        self.assertNotEqual(original, successor)
        self.assertEqual(read_json(original), {self.source: self.text})
        self.assertEqual(read_json(successor), {self.source: self.text})
