"""Régressions de la préparation privée et de la bascule exclusive TED."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import stage_reservations, ted_concurrent as concurrent, ted_host as host
from cab_platform.core import commands
from cab_platform.core.commands import Refused


class ConcurrentTedCandidatesTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.run = SimpleNamespace(pk=11, actor=SimpleNamespace(uid=self.root.stat().st_uid),
                                   project_id='cab', run_id='web-candidate', generation=1)
        self.record = {'root': '/installed/web', 'concurrent': True, 'candidate_only': True,
                       'concurrent_stateful': False,
                       'profile': 'active-web', 'state': 'ACTIVE', 'version': '4.30.5',
                       'marker_digest': 'version', 'web_baseline': 'web', 'web_active': 'web',
                       'web_adapter': {'inputs': ['page.js'], 'argv': []},
                       'files': {'page.js': {'deployed': 'page.js', 'baseline': 'original', 'current': 'new'}},
                       'queue_revision': 'tested', 'queue_ticket': 'first',
                       'candidate_build': {'root': '/private/built', 'source': 'source', 'web': 'built'}}

    def candidate(self, name, content):
        source = self.root / name
        source.mkdir()
        (source / 'page.js').write_text(content, encoding='utf-8')
        return {**self.record, 'web_source': str(source)}

    def test_candidate_inputs_are_isolated_and_fingerprinted(self):
        web = self.candidate('web', 'web candidate')
        runtime = self.candidate('runtime', 'runtime candidate')
        old = concurrent.source_digest(web)
        self.assertNotEqual(old, concurrent.source_digest(runtime))
        (Path(runtime['web_source']) / 'page.js').write_text('second revision', encoding='utf-8')
        self.assertEqual(concurrent.source_digest(web), old)

    def test_ready_queue_skips_superseded_tickets(self):
        peer = SimpleNamespace(pk=22, configuration={'ted': {'queue_ticket': 'peer'}})
        self.run.configuration = {'ted': self.record}
        stale = SimpleNamespace(run=peer, run_id=peer.pk, data={'ticket': 'stale'})
        active = SimpleNamespace(run=peer, run_id=peer.pk, data={'ticket': 'peer'})
        ours = SimpleNamespace(run=self.run, run_id=self.run.pk, data={'ticket': 'first'})
        with patch.object(concurrent.Event.objects, 'filter') as events:
            rows = events.return_value.select_related.return_value.order_by
            rows.return_value = [stale, ours, active]
            self.assertTrue(concurrent.first_in_queue(self.run, self.record))
            rows.return_value = [active, ours]
            self.assertFalse(concurrent.first_in_queue(self.run, self.record))

    def test_uncertain_web_only_slot_protects_the_shared_deployment(self):
        peer = SimpleNamespace(configuration={'ted': self.record})
        with patch.object(host.Run.objects, 'filter') as runs, patch.object(host, 'web_slot') as slot:
            slot.return_value = self.root / 'slot'
            historical = MagicMock()
            historical.exclude.return_value = historical
            historical.__iter__.return_value = []
            managed = Mock()
            managed.exclude.return_value = [peer]
            runs.side_effect = [historical, managed, historical, managed]
            self.assertFalse(stage_reservations.deployment_conflict(self.run, 'deployment:/installed/web'))
            slot.return_value.mkdir()
            self.assertTrue(stage_reservations.deployment_conflict(self.run, 'deployment:/installed/web'))

    def admit(self, *, changed=False, conflict=False):
        base = deepcopy(self.record)
        base['candidate_only'] = False
        if conflict:
            base['files']['page.js']['baseline'] = 'another edit'
        if changed:
            base['web_active'] = base['web_baseline'] = 'updated web'
        with (patch.object(stage_reservations, 'require_uses') as leases,
              patch.object(concurrent, 'first_in_queue', return_value=True),
              patch.object(concurrent, 'prepared_revision', return_value='tested'),
              patch.object(concurrent, 'edited_files', return_value={'page.js': {'text': 'new'}}),
              patch.object(concurrent, 'source_digest', return_value='source'),
              patch.object(host, 'renewed_web_candidate', return_value=self.root / 'new'),
              patch.object(host, 'web_slot', return_value=self.root / 'slot'),
              patch.object(host, 'qualify_web', return_value=base),
              patch.object(host, 'deployment_file', return_value={'digest': 'new'}),
              patch.object(host.c, 'event')):
            if conflict:
                with self.assertRaisesRegex(Refused, 'ted-source-drift:page.js'):
                    concurrent.admit(self.run, self.record)
                return
            self.record['web_adapter']['stateful'] = {'socket': '/control', 'target': 'cab'}
            self.record['concurrent_stateful'] = True
            base['web_adapter']['stateful'] = self.record['web_adapter']['stateful']
            result = concurrent.admit(self.run, self.record)
            leases.assert_called_once_with(self.run, resources=['deployment:/installed/web', 'deployment:/control/cab'])
            return result

    def test_exclusive_admission_preserves_valid_candidate(self):
        self.assertFalse(self.admit()['candidate_only'])

    def test_advanced_base_requires_candidate_requalification(self):
        result = self.admit(changed=True)
        self.assertTrue(result['candidate_only'])
        self.assertTrue(result['candidate_requalification_required'])

    def test_disjoint_edits_in_the_same_source_are_merged(self):
        base = 'debut\nligne 2\nligne 3\nligne 4\nligne 5\nfin\n'
        ours = base.replace('debut', 'edition du candidat')
        fresh = base.replace('fin', 'edition publiee')
        self.assertEqual(concurrent.merge_candidate_text(ours, base, fresh, self.root, 'page.js'),
                         fresh.replace('debut', 'edition du candidat'))

    def test_overlapping_edits_have_no_automatic_resolution(self):
        with self.assertRaisesRegex(Refused, 'ted-source-drift:page.js'):
            concurrent.merge_candidate_text('candidat\n', 'origine\n', 'publie\n', self.root, 'page.js')

    def test_runtime_base_ignores_only_unselected_test_modules(self):
        root = self.root / 'src' / 'cab_platform' / 'core'
        root.mkdir(parents=True)
        production = root / 'api.py'
        production.write_text('runtime', encoding='utf-8')
        test = root / 'tests_api.py'
        test.write_text('test worktree', encoding='utf-8')
        with patch('cab_platform.ted_stateful_cab.CabAdapter.runtime_files', return_value={
            'python/cab_platform/core/api.py': concurrent.hashlib.sha256(b'runtime').hexdigest(),
            'python/cab_platform/core/tests_api.py': 'installed-test',
        }):
            record = {**self.record, 'stateful_baseline': {}, 'web_source': str(self.root)}
            concurrent.verify_runtime_base(record)
            record['files'] = {'src/cab_platform/core/tests_api.py': {}}
            with self.assertRaisesRegex(Refused, 'ted-concurrent-runtime-baseline-divergent'):
                concurrent.verify_runtime_base(record)
            record['files'] = {}
            production.write_text('runtime divergent', encoding='utf-8')
            with self.assertRaisesRegex(Refused, 'ted-concurrent-runtime-baseline-divergent'):
                concurrent.verify_runtime_base(record)

    def test_merged_candidate_requires_new_proof_on_the_same_run(self):
        old = 'a' * 64
        fresh = 'b' * 64
        merged = 'edits from both candidates'
        digest = concurrent.hashlib.sha256(merged.encode()).hexdigest()
        self.record['files']['page.js']['baseline'] = old
        next_base = deepcopy(self.record)
        next_base['candidate_only'] = False
        next_base['files']['page.js']['baseline'] = fresh
        next_base.pop('candidate_build')
        next_base.pop('queue_revision')
        next_base.pop('queue_ticket')
        with (patch.object(stage_reservations, 'require_uses'),
              patch.object(concurrent, 'first_in_queue', return_value=True),
              patch.object(concurrent, 'prepared_revision', return_value='tested'),
              patch.object(concurrent, 'edited_files', return_value={'page.js': {'text': 'new'}}),
              patch.object(concurrent, 'merge_candidate_file', return_value=merged),
              patch.object(concurrent, 'baseline_copy', return_value=self.root / 'baseline.json'),
              patch.object(concurrent, 'atomic_json') as backup,
              patch.object(host, 'renewed_web_candidate', return_value=self.root / 'new'),
              patch.object(host, 'web_slot', return_value=self.root / 'slot'),
              patch.object(host, 'qualify_web', return_value=next_base),
              patch.object(host, 'deployment_file', side_effect=[
                  {'digest': fresh, 'text': 'fresh base'}, {'digest': digest},
              ]),
              patch.object(host.c, 'event') as event):
            result = concurrent.admit(self.run, self.record)
        self.assertTrue(result['candidate_only'])
        self.assertTrue(result['candidate_requalification_required'])
        self.assertNotIn('candidate_build', result)
        self.assertEqual(self.record['queue_revision'], 'tested')
        self.assertEqual(result['files']['page.js']['current'], digest)
        backup.assert_called_once_with(self.root / 'baseline.json', {'text': 'fresh base'})
        owner, kind, receipt = event.call_args.args
        self.assertIs(owner, self.run)
        self.assertEqual(kind, 'ted-candidate-admission')
        self.assertEqual(receipt['merged_bases']['page.js'], {
            'previous': old, 'baseline': fresh, 'candidate': 'new', 'merged': digest,
        })

    def test_same_file_conflict_blocks_admission(self):
        self.admit(conflict=True)

    def test_concurrent_migration_rejected(self):
        from cab_platform.ted_stateful_plan import MIGRATION_PATH

        with self.assertRaisesRegex(Refused, 'ted-concurrent-migration-unsupported'):
            concurrent.require_stable_schema([MIGRATION_PATH + '0100_change.py'])

    def test_private_check_admission_and_dispatch_do_not_require_the_portal(self):
        candidate = self.candidate('candidate', 'private revision')
        self.run.session_id = 'session'
        self.run.configuration = {'ted': candidate, 'stage_reservations': True}
        request = {'project_id': 'cab', 'run_id': self.run.run_id, 'session_id': 'session',
                   'generation': 1, 'request_id': 'private-check', 'kind': 'local',
                   'phase': 'test', 'argv': ['/usr/bin/test', '-s', 'page.js']}
        with (patch.object(commands, 'run_scope', return_value=self.run),
              patch.object(commands, 'working'), patch.object(commands, 'event'),
              patch.object(commands, 'revision', return_value='source-revision'),
              patch.object(commands.Operation.objects, 'filter') as prior,
              patch.object(commands.Operation.objects, 'create') as create,
              patch.object(host, 'selected', return_value=True),
              patch.object(concurrent, 'prepared_revision', return_value='candidate-proof'),
              patch.object(stage_reservations, 'require_uses') as leases):
            prior.return_value.first.return_value = None
            _, created = commands.start_operation.__wrapped__(self.run.actor, request)
            self.assertTrue(created)
            admitted = create.call_args.kwargs['request']
            self.assertIs(admitted['ted_candidate'], True)
            self.assertEqual(admitted['ted_environment'], 'candidate-proof')
            leases.assert_called_once_with(self.run, paths=[], resources=[])
            leases.reset_mock()
            self.assertEqual(commands.operation_reservations(self.run, admitted), ([], [], None))
            leases.assert_called_once_with(self.run, paths=[], resources=[])

    def test_active_check_still_requires_the_portal(self):
        self.run.configuration = {'ted': {**self.record, 'candidate_only': False}, 'stage_reservations': True}
        request = {'kind': 'local', 'argv': ['/usr/bin/true'], 'ted_environment': 'active-proof'}
        with patch.object(stage_reservations, 'require_uses') as leases:
            _, exclusive, key = commands.operation_reservations(self.run, request)
            self.assertEqual(exclusive, ['deployment:/installed/web'])
            self.assertEqual(key, exclusive[0])
            leases.assert_called_once_with(self.run, paths=[], resources=exclusive)

    def test_private_check_cannot_be_rerouted_or_use_a_stale_revision(self):
        candidate = self.candidate('candidate', 'private revision')
        self.run.configuration = {'ted': candidate}
        with patch.object(concurrent, 'prepared_revision', return_value='current'):
            self.assertEqual(host.execution_target(self.run, 'current', candidate=True), candidate['web_source'])
            with self.assertRaisesRegex(Refused, 'ted-test-deployment-changed'):
                host.execution_target(self.run, 'obsolete', candidate=True)
            self.run.configuration['ted'] = {**candidate, 'candidate_only': False}
            with self.assertRaisesRegex(Refused, 'ted-test-deployment-changed'):
                host.execution_target(self.run, 'current', candidate=True)

    def test_client_cannot_mark_an_operation_as_private(self):
        with self.assertRaisesRegex(Refused, 'ted-environment-server-only'):
            host.route_operation(self.run, {'kind': 'local', 'ted_candidate': True})
