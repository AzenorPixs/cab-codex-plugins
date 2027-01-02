"""Régressions de la préparation privée et de la bascule exclusive TED."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier, Thread
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import django
from django.conf import settings
from django.db import connections
from django.test import TransactionTestCase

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


    def test_shared_files_requires_distinct_frontend_paths_and_one_base(self):
        peer = SimpleNamespace(run_id='peer')
        first, second = 'frontend/src/First.tsx', 'frontend/src/Second.tsx'
        records = [
            (self.run, {**self.record, 'files': {first: {'deployed': 'src/First.tsx', 'current': 'a'}}}),
            (peer, {**self.record, 'files': {second: {'deployed': 'src/Second.tsx', 'current': 'b'}}}),
        ]
        changes = [{first: {'digest': 'a', 'text': 'first'}}, {second: {'digest': 'b', 'text': 'second'}}]
        with patch.object(concurrent, 'edited_files', side_effect=changes):
            self.assertEqual(list(concurrent.shared_files(self.record, records)), [first, second])
        records[1][1]['files'] = records[0][1]['files']
        with patch.object(concurrent, 'edited_files', side_effect=[changes[0]] * 2):
            with self.assertRaisesRegex(Refused, 'ted-shared-overlapping-path'):
                concurrent.shared_files(self.record, records)
        records[1][1]['web_baseline'] = 'another-generation'
        with patch.object(concurrent, 'edited_files', side_effect=changes):
            with self.assertRaisesRegex(Refused, 'ted-shared-base-divergent'):
                concurrent.shared_files(self.record, records)
        with self.assertRaisesRegex(Refused, 'ted-shared-web-files-required'):
            concurrent.shared_web_paths(['src/cab_platform/core/api.py'])

    def test_shared_activation_and_restore_use_one_atomic_web_generation(self):
        active = self.root / 'web'
        built = self.root / 'built'
        slot = self.root / 'slot'
        active.mkdir(mode=0o755)
        built.mkdir()
        (active / 'index.html').write_text('baseline')
        (active / 'index.html').chmod(0o644)
        (built / 'index.html').write_text('contribution A and contribution B')
        baseline = host.ted_web.revision(active)
        candidate = host.ted_package.payload_digest(host.ted_web.inventory(built, owner=self.run.actor.uid))
        components = {'runtime': 'original-runtime', 'schema': 'original-schema'}
        member_ids = [{'run': self.run.run_id, 'session': 'A', 'generation': 1},
                      {'run': 'peer', 'session': 'B', 'generation': 1}]
        build = {'id': 'batch', 'members': member_ids, 'base': baseline, 'web': candidate,
                 'source': str(self.root), 'inputs': 'inputs', 'output': str(built),
                 'components': components}
        descriptor = {'routes': {'/': 'index.html'}}
        class Consumer(BaseHTTPRequestHandler):
            def do_GET(handler):
                if handler.path == '/witness':
                    body = json.dumps({'consumer': 'cab', 'incarnation': 'atelier',
                                       'deployment_root': str(active),
                                       'digest': host.ted_web.revision(active)}).encode()
                else:
                    body = (active / 'index.html').read_bytes()
                handler.send_response(200)
                handler.send_header('Content-Length', str(len(body)))
                handler.end_headers()
                handler.wfile.write(body)

            def log_message(handler, format, *args):
                pass

        server = self.enterContext(ThreadingHTTPServer(('127.0.0.1', 0), Consumer))
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        reader = {'name': 'cab', 'origin': f'http://127.0.0.1:{server.server_port}',
                  'witness_path': '/witness', 'deployment_root': str(active)}
        base = {**self.record, 'shared': True, 'root': str(active), 'web_baseline': baseline,
                'web_active': baseline, 'web_adapter': descriptor, 'consumer': reader}
        self.run.session_id = 'A'
        self.run.configuration = {'ted': {**base, 'shared_build': build}}
        peer = SimpleNamespace(pk=12, run_id='peer', session_id='B', configuration={'ted': base})
        initial = host.state(self.run)

        def save(run, record):
            run.configuration['ted'] = record

        activate = host.ted_web.activate
        lost = True

        def activate_with_lost_reply(root, saved, journal):
            nonlocal lost
            activate(root, saved, journal)
            if lost:
                lost = False
                raise Refused('response-lost')

        with (patch.object(concurrent, 'shared_members', return_value=[self.run, peer]),
              patch.object(concurrent, 'shared_snapshot', side_effect=member_ids * 2),
              patch.object(concurrent, 'first_in_queue', return_value=True),
              patch.object(concurrent, 'source_digest', return_value='inputs'),
              patch.object(concurrent, 'runtime_and_schema', return_value=components),
              patch.object(stage_reservations, 'require_uses'),
              patch.object(host, 'require_matching_versions'),
              patch.object(host, 'web_slot', return_value=slot),
              patch.object(host.ted_web, 'activate', side_effect=activate_with_lost_reply),
              patch.object(host, 'save', side_effect=save),
              patch.object(host.c, 'no_pending', return_value=True),
              patch.object(host.c, 'event') as events,
              patch.object(concurrent.Event.objects, 'filter') as receipts,
              patch.object(host.transaction, 'on_commit', side_effect=lambda callback: callback())):
            receipts.return_value.first.return_value = None
            with self.assertRaisesRegex(Refused, 'response-lost'):
                concurrent.activate_shared(self.run, initial, {'batch': 'batch'})
            self.assertEqual(host.ted_web.revision(active), candidate)
            self.assertTrue(host.state(peer)['candidate_only'])
            self.assertFalse(events.called)
            receipt = concurrent.activate_shared(self.run, initial, {'batch': 'batch'})
            save(self.run, receipt)
            self.assertEqual(host.ted_web.revision(active), candidate)
            self.assertEqual(host.ted_web.revision(slot / 'resources'), baseline)
            self.assertEqual(receipt['shared_batch'], host.state(peer)['shared_batch'])
            self.assertFalse(host.state(peer)['candidate_only'])
            with ThreadPoolExecutor(max_workers=2) as pool:
                proofs = list(pool.map(lambda item: concurrent.verify_shared_web(
                    item, item['web_active'], item['live_checks']), (receipt, host.state(peer))))
            self.assertEqual(proofs[0], proofs[1])
            self.assertEqual(proofs[0]['digest'], candidate)
            self.assertEqual(events.call_count, 2)
            self.assertEqual(concurrent.activate_shared(self.run, receipt, {'batch': 'batch'}), receipt)
            with self.assertRaisesRegex(Refused, 'ted-shared-review-pending'):
                concurrent.shared_report_ready(self.run, receipt)
            host.state(peer)['shared_rejected'] = True
            recovered = concurrent.restore_shared(self.run, receipt, {'batch': 'batch'})
            self.assertEqual(host.ted_web.revision(active), baseline)
            self.assertFalse(slot.exists())
            self.assertEqual(recovered['queue_ticket'], initial['queue_ticket'])
            self.assertNotIn('queue_ticket', host.state(peer))
            self.assertTrue(host.state(peer)['candidate_only'])

    def test_shared_target_rejects_an_uncertain_restore(self):
        record = {**self.record, 'web_active': 'candidate', 'shared_batch': {'id': 'batch'}}
        with (patch.object(concurrent, 'shared_slot', return_value=(self.run, self.root)),
              patch.object(host.ted_web, 'trusted'),
              patch.object(concurrent, 'read_json', return_value={
                  'source_revision': 'batch', 'candidate': 'candidate', 'restore_requested': True})):
            with self.assertRaisesRegex(Refused, 'ted-shared-effect-unconfirmed'):
                concurrent.require_shared_target(self.run, record)


class ExpectedTedProbeClosureTests(unittest.TestCase):
    def setUp(self):
        from cab_platform.core import models, run_closure

        self.closure = run_closure
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.source = self.root / 'openspec/changes/probe'
        self.record = {'state': 'REFUSED', 'reason': run_closure.TED_EXCLUSIVE_REFUSAL,
                       'web_preflight_intent': 'a' * 64}
        self.run = SimpleNamespace(
            pk=42, project_id='project', run_id='exclusive-probe', session_id='session', generation=1,
            change='probe', cycle_steps=12,
            actor_id='owner', actor=SimpleNamespace(pk='owner'), state='WORKING', mode='direct',
            suspension='', stage=1, review={}, configuration={'ted': self.record}, save=Mock(),
            mandate={'mandates': ['TED', 'NV'], 'native_source': {'source_file': 'native'},
                     'framing_digest': 'frame',
                     'criteria': ['Refus attendu ted-deployment-reserved']},
            operation_set=Mock(), finalization_evidence=Mock(),
        )
        self.run.operation_set.exists.return_value = False
        self.run.operation_set.filter.return_value.order_by.return_value = []
        self.run.finalization_evidence.exists.return_value = False
        self.native = SimpleNamespace(pk=11, data={
            'state': 'REFUSED', 'reason': self.record['reason'], 'actor': self.run.actor_id,
            'digest': commands.digest(self.record),
        })
        context = self.enterContext(ExitStack())
        context.enter_context(patch('cab_platform.core.run_lifecycle.guard'))
        context.enter_context(patch('cab_platform.core.run_lifecycle.active_change', return_value=self.source))
        context.enter_context(patch('cab_platform.stage_reservations.current', return_value={
            'stage': 1, 'attempt': 1, 'validated': False,
        }))
        self.rows = {}
        for model in (models.FinalizationPlan, models.GitDelivery, models.GitFileReservation,
                      models.GitSessionEffect, models.GitSessionIndex, models.ResourceReservation,
                      models.SessionArchive, models.TerminalGitCommit, models.Workshop, models.Lease):
            rows = context.enter_context(patch.object(model.objects, 'filter')).return_value
            rows.exists.return_value = False
            rows.exclude.return_value.exists.return_value = False
            self.rows[model] = rows
        self.applied = {}
        self.events = []
        context.enter_context(patch.object(models.Event.objects, 'filter', side_effect=self.event_query))
        context.enter_context(patch.object(commands, 'event', side_effect=self.event))

    def event_query(self, **filters):
        result = Mock()
        kind = filters.get('kind')
        if kind == 'ted-preflight':
            result.order_by.return_value.first.return_value = self.native
        elif kind == 'run-recovery-applied':
            result.first.return_value = self.applied.get(filters.get('data__request_id'))
        return result

    def event(self, run, kind, data):
        self.assertIs(run, self.run)
        self.events.append((kind, data))
        if kind == 'run-recovery-applied':
            self.applied[data['request_id']] = SimpleNamespace(data=data)

    def test_same_run_is_closed_and_same_request_reads_original_receipt(self):
        from cab_platform import run_recovery

        scope = {'project_id': 'project', 'run_id': self.run.run_id, 'recovery': self.closure.TED_PROBE_CLOSURE}
        with (patch.object(commands, 'run_scope', return_value=self.run),
              patch('cab_platform.stage_protocol.authority', return_value=True),
              patch('cab_platform.resource_reservations.resource_guard')):
            proof = run_recovery.preview(self.run, scope)
            self.assertFalse(proof['effects_issued'])
            packet = {**scope, 'request_id': 'close-probe', 'digest': proof['digest']}
            receipt = run_recovery.apply.__wrapped__(self.run.actor, packet)
            self.assertEqual(receipt, run_recovery.apply.__wrapped__(self.run.actor, packet))
            with self.assertRaisesRegex(Refused, 'run-recovery-request-conflict'):
                run_recovery.apply.__wrapped__(self.run.actor, {**packet, 'digest': 'stale'})
        self.assertEqual(self.run.state, 'CLOSED')
        self.assertEqual(self.run.stage, 1)
        self.assertEqual(self.run.configuration['ted'], self.record)
        self.assertEqual([kind for kind, _ in self.events], ['run-closed', 'run-recovery-applied'])
        terminal = receipt['result']['receipt']
        self.assertEqual(terminal['refusal']['event'], self.native.pk)
        self.assertEqual(terminal['run_id'], self.run.run_id)
        self.assertFalse(terminal['effects_issued'])
        self.closure.verify_ted_probe_closure(self.run, terminal)

    def test_unexpected_or_divergent_refusal_is_protected(self):
        self.record['reason'] = 'ted-rights-unavailable'
        with self.assertRaisesRegex(Refused, 'ted-probe-refusal-unproven'):
            self.closure.ted_probe_closure_preview(self.run)
        self.record['reason'] = self.closure.TED_EXCLUSIVE_REFUSAL
        self.native.data['digest'] = 'divergent'
        with self.assertRaisesRegex(Refused, 'ted-probe-refusal-unproven'):
            self.closure.ted_probe_closure_preview(self.run)
        self.assertEqual(self.run.state, 'WORKING')

    def test_active_change_or_resource_effect_does_not_close_the_run(self):
        from cab_platform.core.models import Lease

        self.rows[Lease].exists.return_value = True
        with self.assertRaisesRegex(Refused, 'ted-probe-effects-protected'):
            self.closure.ted_probe_closure_preview(self.run)
        self.rows[Lease].exists.return_value = False
        self.run.operation_set.exists.return_value = True
        with self.assertRaisesRegex(Refused, 'ted-probe-effects-protected'):
            self.closure.ted_probe_closure_preview(self.run)
        self.run.operation_set.exists.return_value = False
        self.source.mkdir(parents=True)
        with self.assertRaisesRegex(Refused, 'ted-probe-source-change-present'):
            self.closure.ted_probe_closure_preview(self.run)
        self.assertEqual(self.run.state, 'WORKING')


class TedProbeCycleCompletionTests(TransactionTestCase):
    # Les projections Electric hors ORM portent aussi des clés étrangères.
    available_apps = ['cab_platform.core']

    def setUp(self):
        from cab_platform.core.models import Actor, Project

        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.project = Project.objects.create(id='probe-project', root=str(self.root), owner_uid=1000)
        self.actor = Actor.objects.create(id='probe-owner', uid=1000, agent='codex', token_hash='11' * 32)
        self.actor.projects.add(self.project)

    def closed_probe(self, name, *, profile=True):
        from cab_platform.change_stage_metrics import PROFILE
        from cab_platform.core.models import Event, Run
        from cab_platform.core.run_closure import TED_EXCLUSIVE_REFUSAL, close_ted_probe, ted_probe_closure_preview

        record = {'state': 'REFUSED', 'reason': TED_EXCLUSIVE_REFUSAL, 'web_preflight_intent': 'a' * 64}
        run = Run.objects.create(
            project=self.project, run_id=name, session_id='session-' + name, change='change-' + name,
            stage=1, cycle_steps=12 if profile else 11, mode='direct', actor=self.actor,
            configuration={'ted': record, 'cycle_profile': PROFILE if profile else '',
                           'stage_protocol': {'current': {'stage': 1, 'attempt': 1}}},
            mandate={'native_source': {'source_file': 'native-' + name}, 'framing_digest': 'frame-' + name,
                     'mandates': ['TED'], 'criteria': [TED_EXCLUSIVE_REFUSAL]},
        )
        native = Event.objects.create(
            project=self.project, run=run, kind='ted-preflight',
            data={'state': 'REFUSED', 'reason': TED_EXCLUSIVE_REFUSAL, 'actor': self.actor.pk,
                  'digest': commands.digest(record)},
        )
        receipt = close_ted_probe(run, ted_probe_closure_preview(run), 'original-' + name)['receipt']
        return run, native, receipt

    def packet(self, run, key='probe-complete'):
        from cab_platform.core.run_closure import TED_PROBE_COMPLETION
        from cab_platform.run_recovery import preview

        packet = {'project_id': run.project_id, 'run_id': run.run_id, 'recovery': TED_PROBE_COMPLETION}
        return {**packet, 'request_id': key, 'digest': preview(run, packet)['digest']}

    def test_same_request_concurrent_and_lost_response_preserve_the_original_receipts(self):
        from cab_platform.core.models import Event, SessionProjection
        from cab_platform.core.run_closure import TED_PROBE_COMPLETED
        from cab_platform.run_recovery import apply, command
        from cab_platform.session_stage_progress import refresh_progress

        run, native, original = self.closed_probe('current')
        packet = self.packet(run)
        before = native.data.copy()
        ready = Barrier(2, timeout=10)

        def compete():
            try:
                ready.wait()
                return apply(self.actor, packet)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            receipts = [pool.submit(compete) for _ in range(2)]
            first, second = [receipt.result(timeout=20) for receipt in receipts]
        self.assertEqual(first, second)
        self.assertEqual(first, command(self.actor, 'status', {key: packet[key]
                         for key in ('project_id', 'run_id', 'request_id')}))
        with self.assertRaisesRegex(Refused, 'run-recovery-request-conflict'):
            apply(self.actor, {**packet, 'digest': 'different'})
        with self.assertRaisesRegex(Refused, 'ted-probe-cycle-already-complete'):
            apply(self.actor, {**packet, 'request_id': 'other-request'})

        run.refresh_from_db()
        native.refresh_from_db()
        self.assertEqual(run.state, 'CLOSED')
        self.assertEqual(run.stage, 1)
        self.assertEqual(run.review['closure'], original)
        self.assertEqual(native.data, before)
        self.assertEqual(first['result']['receipt']['proof']['refusal']['event'], native.pk)
        self.assertFalse(first['result']['receipt']['effects_issued'])
        self.assertEqual(Event.objects.filter(run=run, kind='run-closed').count(), 1)
        self.assertEqual(Event.objects.filter(run=run, kind=TED_PROBE_COMPLETED).count(), 1)
        progress = refresh_progress(run)
        self.assertEqual(SessionProjection.objects.get(binding=run).stage_progress, progress)
        self.assertEqual((progress['completed'], progress['total']), (12, 12))
        self.assertEqual(progress['validated_without_action'], [2, 3, 4, 5, 6, 8, 9, 10, 11])

    def test_historical_profile_and_interruption_before_recovery_receipt_commit(self):
        from cab_platform.core.models import Event
        from cab_platform.core.run_closure import TED_PROBE_COMPLETED
        from cab_platform.run_recovery import APPLIED, apply
        from cab_platform.session_stage_progress import refresh_progress

        run, _, original = self.closed_probe('legacy', profile=False)
        packet = self.packet(run)
        emit = commands.event

        def interrupted(target, kind, data):
            if kind == APPLIED:
                raise RuntimeError('interrupted-before-commit')
            return emit(target, kind, data)

        with patch.object(commands, 'event', side_effect=interrupted):
            with self.assertRaisesRegex(RuntimeError, 'interrupted-before-commit'):
                apply(self.actor, packet)
        self.assertFalse(Event.objects.filter(run=run, kind=TED_PROBE_COMPLETED).exists())
        self.assertNotIn('ted_probe_cycle', refresh_progress(run))
        result = apply(self.actor, packet)
        progress = refresh_progress(run)
        self.assertEqual((progress['completed'], progress['total']), (11, 11))
        self.assertEqual(result['result']['receipt']['proof']['closure_receipt'], original['receipt_id'])
        self.assertNotIn(2, progress['validated_without_action'])

    def test_unknown_effect_and_divergent_native_receipt_are_protected(self):
        from cab_platform.core.models import Operation
        from cab_platform.run_recovery import apply

        run, native, original = self.closed_probe('protected')
        packet = self.packet(run)
        uncertain = Operation.objects.create(run=run, request_id='uncertain', state='UNKNOWN')
        with self.assertRaisesRegex(Refused, 'closure-effects-protected'):
            apply(self.actor, packet)
        uncertain.refresh_from_db()
        self.assertEqual(uncertain.state, 'UNKNOWN')
        other, divergent, _ = self.closed_probe('divergent')
        other_packet = self.packet(other)
        divergent.data['digest'] = 'mismatched'
        divergent.save(update_fields=['data'])
        with self.assertRaisesRegex(Refused, 'ted-probe-refusal-unproven'):
            apply(self.actor, other_packet)
        run.refresh_from_db()
        self.assertEqual(run.review['closure'], original)
        self.assertEqual(native.pk, original['refusal']['event'])

    def probe_archive_packet(self, name, *, profile=True):
        from cab_platform import probe_task_archive, run_recovery

        run, native, terminal = self.closed_probe(name, profile=profile)
        run_recovery.apply(self.actor, self.packet(run, key='completed-' + name))
        (self.root / 'openspec' / 'changes' / 'archive').mkdir(parents=True, exist_ok=True)
        packet = {'project_id': run.project_id, 'run_id': run.run_id, 'recovery': probe_task_archive.ACTION}
        digest = run_recovery.preview(run, packet)['digest']
        return run, native, terminal, {**packet, 'digest': digest, 'request_id': 'archive-' + name}

    def test_open_spec_tasks_and_session_archive_preserve_the_same_run(self):
        from cab_platform import run_recovery
        from cab_platform.core.models import Event, SessionArchive, SessionProjection
        from cab_platform.core.run_lifecycle import archive_session, evaluate

        run, native, terminal, packet = self.probe_archive_packet('projected')
        self.assertFalse(evaluate(run)['archive_allowed'])
        ready = Barrier(2, timeout=10)

        def compete():
            try:
                ready.wait()
                return run_recovery.command(self.actor, 'apply', packet)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            receipts = [pool.submit(compete) for _ in range(2)]
            first, second = [receipt.result(timeout=20) for receipt in receipts]
        self.assertEqual(first, second)
        self.assertEqual(first['result']['receipt']['tasks_done'], 3)
        run.refresh_from_db()
        self.assertEqual(run.state, 'CLOSED')
        self.assertEqual(run.review['closure'], terminal)
        self.assertEqual(run.review['closure']['refusal']['event'], native.pk)
        self.assertEqual(Event.objects.filter(run=run, kind='ted-preflight').count(), 1)
        projection = SessionProjection.objects.get(binding=run)
        self.assertEqual((projection.tasks_done, projection.tasks_total), (3, 3))
        evaluation = evaluate(run)
        self.assertTrue(evaluation['archive_allowed'])
        self.assertTrue(evaluation['tasks_applicable'])
        archived = archive_session(self.actor, {'project_id': run.project_id, 'run_id': run.run_id,
                                   'request_id': 'archive-session-probe',
                                   'evaluation_digest': evaluation['evaluation_digest']})
        self.assertTrue(archived['archived'])
        self.assertTrue(SessionArchive.objects.filter(run=run).exists())
        self.assertEqual(evaluate(run)['action'], 'archived')

    def test_legacy_archive_reuses_the_bundle_after_rollback_and_detects_drift(self):
        from cab_platform import probe_task_archive, run_recovery
        from cab_platform.core.models import Event
        from cab_platform.core.run_lifecycle import evaluate

        run, _, _, packet = self.probe_archive_packet('old', profile=False)
        emit = commands.event

        def interrupted(target, kind, value):
            if kind == run_recovery.APPLIED:
                raise RuntimeError('interrupted-after-archive')
            return emit(target, kind, value)

        with patch.object(commands, 'event', side_effect=interrupted):
            with self.assertRaisesRegex(RuntimeError, 'interrupted-after-archive'):
                run_recovery.command(self.actor, 'apply', packet)
        self.assertFalse(Event.objects.filter(run=run, kind=probe_task_archive.ARCHIVED).exists())
        archive = next((self.root / 'openspec/changes/archive').iterdir())
        inode = archive.stat().st_ino
        success = run_recovery.command(self.actor, 'apply', packet)
        self.assertEqual(success['result']['receipt']['tasks_done'], 3)
        self.assertEqual(archive.stat().st_ino, inode)
        self.assertTrue(evaluate(run)['archive_allowed'])
        (archive / 'tasks.md').write_text('- [x] Modified\n')
        self.assertFalse(evaluate(run)['archive_allowed'])

    def test_task_archive_refuses_an_unknown_effect_or_divergent_original_receipt(self):
        from cab_platform import run_recovery
        from cab_platform.core.models import Operation

        run, native, terminal, packet = self.probe_archive_packet('protected-archive')
        uncertain = Operation.objects.create(run=run, request_id='protected-effect', state='UNKNOWN')
        with self.assertRaisesRegex(Refused, 'closure-effects-protected'):
            run_recovery.command(self.actor, 'apply', packet)
        uncertain.refresh_from_db()
        self.assertEqual(uncertain.state, 'UNKNOWN')
        other, divergent, _, other_packet = self.probe_archive_packet('divergent-archive')
        divergent.data['digest'] = 'mismatched'
        divergent.save(update_fields=['data'])
        with self.assertRaisesRegex(Refused, 'ted-probe-refusal-unproven'):
            run_recovery.command(self.actor, 'apply', other_packet)
        run.refresh_from_db()
        self.assertEqual(run.review['closure'], terminal)
        self.assertEqual(run.review['closure']['refusal']['event'], native.pk)
