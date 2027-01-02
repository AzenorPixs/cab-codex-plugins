"""Isolated PostgreSQL checks for local finalization and index restitution."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager, nullcontext
from datetime import timedelta
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from django.db import connection, connections
from django.utils import timezone

from cab_platform import closed_index_recovery, phase_statistics, session_stage_progress, ted_host
from cab_platform.core import commands, recovery_replay, run_finalization, run_lifecycle, run_replacement
from cab_platform.core import statistics_service as stats
from cab_platform.core.models import (
    Actor, Change, ChangeSource, CodingSession, Event, FinalizationPlan, GitDelivery,
    GitSessionEffect, GitSessionIndex, Maintenance, Project, Run, SessionArchive,
    StatisticsDocument, StatisticsJob, StatisticsLock,
)


MODELS = (Actor, Project, Change, ChangeSource, CodingSession, Run, Event, FinalizationPlan,
          GitSessionIndex, GitSessionEffect, GitDelivery, Maintenance, SessionArchive,
          StatisticsDocument, StatisticsJob, StatisticsLock)


class RecoveredDevelopmentClosureTests(unittest.TestCase):
    def test_coverage_requires_sealed_checks_and_framed_sources(self):
        examples = (
            ('engine-change', 'src/engine.py', 'Moteur qualifié'),
            ('portal-change', 'frontend/Page.tsx', 'Page qualifiée'),
        )
        for change, path, criterion in examples:
            with self.subTest(change=change):
                old = f'openspec/changes/{change}/tasks.md'
                archive = f'openspec/changes/archive/2026-01-02-{change}'
                run = SimpleNamespace(change=change, mandate={'paths': [old, path], 'criteria': [criterion]})
                successor = SimpleNamespace(project_id='project', run_id='delivery', session_id='native',
                                            change=change, generation=1, finalization_evidence=Mock(),
                                            mandate={'paths': [archive + '/tasks.md', path]})
                payload = {'rule_id': 'verify', 'result': 'passed', 'scope': {
                    'project_id': 'project', 'run_id': 'delivery', 'session_id': 'native',
                    'change': change, 'generation': 1,
                }}
                row = SimpleNamespace(pk=9, digest=commands.digest(payload), payload=payload)
                successor.finalization_evidence.filter.return_value.order_by.return_value = [row]
                closure = {'proofs': [{'id': row.pk, 'digest': row.digest, 'rule_id': 'verify'}]}
                plan = SimpleNamespace(policy={'checks': [{'id': 'verify', 'criteria': [criterion]}]})
                proof = recovery_replay.development_coverage(run, successor, plan, closure, archive)
                self.assertEqual(proof['covered_paths'], [archive + '/tasks.md', path])
                successor.mandate['paths'].remove(path)
                with self.assertRaisesRegex(commands.Refused, 'recovered-development-coverage-unproven'):
                    recovery_replay.development_coverage(run, successor, plan, closure, archive)
                successor.mandate['paths'].append(path)
                row.digest = 'divergent'
                with self.assertRaisesRegex(commands.Refused, 'recovered-development-qualification-divergent'):
                    recovery_replay.development_coverage(run, successor, plan, closure, archive)

    def test_uncertain_effect_blocks_the_transition(self):
        run = SimpleNamespace(state='BLOCKED', mode='direct', actor=SimpleNamespace(active=True),
                              suspension='', mandate={}, configuration={}, cycle_steps=12,
                              review={'closure': {'branch': 'BLOQUÉ'}})
        with patch('cab_platform.stage_protocol.enabled', return_value=True), patch.object(
            Event.objects, 'filter',
        ) as events, patch.object(
            run_lifecycle, 'guard', side_effect=commands.Refused('closure-effects-protected'),
        ):
            events.return_value.exists.return_value = True
            with self.assertRaisesRegex(commands.Refused, 'closure-effects-protected'):
                recovery_replay.development_closure_proof(run, object(), 9)

    def test_preparation_preserves_the_original_state_and_is_idempotent(self):
        actor = SimpleNamespace(active=True, role='admin', uid=0, pk='admin')
        initial = {'receipt_id': 'blocked', 'branch': 'BLOQUÉ'}
        plan = SimpleNamespace(digest='policy', policy={'nature': 'development'}, save=Mock())
        run = SimpleNamespace(run_id='initial', review={'closure': initial}, state='BLOCKED', cycle_steps=12,
                              finalization_plan=plan, save=Mock())
        successor = object()
        proof = {'evidence_digest': 'digest', 'blocked_receipt': 'blocked', 'missing_stages': [8, 9, 10, 11, 12],
                 'delivery': {'archive_path': 'archive', 'delivery_id': 9}}
        data = {'project_id': 'project', 'run_id': 'initial', 'recovery_run_id': 'delivery', 'delivery_id': 9,
                'request_id': 'close-development', 'evidence_digest': 'digest',
                'authorization': 'Le développeur valide la clôture sur preuves.'}
        command = recovery_replay.close_development.__wrapped__
        with patch('cab_platform.resource_reservations.git_guard'), patch(
            'cab_platform.resource_reservations.resource_guard',
        ), patch.object(commands, 'run_scope', side_effect=[run, successor] * 4), patch.object(
            recovery_replay, 'development_closure_proof', return_value=proof,
        ) as inspect, patch.object(Event.objects, 'filter') as events, patch.object(commands, 'event') as audit:
            prior = events.return_value.first
            prior.return_value = None
            with self.assertRaisesRegex(commands.Refused, 'recovery-replay-evidence-stale'):
                command(actor, {**data, 'evidence_digest': 'stale'}, apply=True)
            run.save.assert_not_called()
            receipt = command(actor, data, apply=True)
            self.assertEqual((run.state, receipt['state'], receipt['next_stage']), ('BLOCKED', 'PREPARED', 8))
            self.assertEqual(run.review['closure'], initial)
            self.assertFalse(receipt['effects_replayed'])
            prior.return_value = SimpleNamespace(data=audit.call_args_list[0].args[2])
            self.assertEqual(command(actor, data, apply=True), receipt)
            with self.assertRaisesRegex(commands.Refused, 'recovered-development-request-conflict'):
                command(actor, {**data, 'delivery_id': 10}, apply=True)
            self.assertEqual(inspect.call_count, 2)
            run.save.assert_not_called()

    def test_requires_matching_opening_and_validation_for_each_stage(self):
        active = {str(n): {'attempt': n, 'validated': True} for n in range(1, 13)}
        events = [{'kind': kind, 'data': {'result': {'stage': n, 'attempt': n, 'validated': validated}}}
                  for n in range(1, 13)
                  for kind, validated in (('stage-agent-started', False), ('stage-agent-validated', True))]
        self.assertEqual(session_stage_progress.unvalidated_stages(active, events, 12), [])
        self.assertEqual(session_stage_progress.unvalidated_stages(active, events[:-2], 12), [12])
        active['8']['attempt'] = 19
        self.assertEqual(session_stage_progress.unvalidated_stages(active, events, 12), [8])
        run = SimpleNamespace(mode='direct', cycle_steps=12)
        with patch('cab_platform.stage_protocol.enabled', return_value=True), patch.object(
            session_stage_progress, 'outstanding_validations', return_value=[8, 12],
        ):
            with self.assertRaisesRegex(commands.Refused, 'session-archive-stage-validation-incomplete'):
                session_stage_progress.require_complete_archive(run)
            with self.assertRaisesRegex(commands.Refused, 'session-archive-stage-validation-incomplete'):
                recovery_replay.seal_development(None, run, None, {}, 'close', 'digest')

    def test_recovery_stage_requires_order_and_its_own_opening(self):
        actor = SimpleNamespace(active=True, role='admin', uid=0, pk='admin')
        run = SimpleNamespace(project_id='project', cycle_steps=12, configuration={
            'stage_protocol': {'sequence': 8, 'active': {}, 'current': {}},
        }, save=Mock())
        proof = {'missing_stages': [8, 9, 10, 11, 12],
                 'delivery': {'delivery_id': 633, 'recovery_run': 'delivery', 'closure_receipt': 'sealed'}}
        data = {'project_id': 'project', 'run_id': 'initial', 'preparation': 'prepared',
                'request_id': 'stage8', 'stage': 8, 'action': 'open'}
        command = recovery_replay.development_stage.__wrapped__
        def find(*args, **kwargs):
            event = SimpleNamespace(data={'proof': proof})
            return SimpleNamespace(first=lambda: None, last=lambda: event)
        with patch('cab_platform.resource_reservations.git_guard'), patch(
            'cab_platform.resource_reservations.resource_guard',
        ), patch.object(commands, 'run_scope', return_value=run), patch.object(
            recovery_replay, 'development_closure_proof', return_value=proof,
        ), patch.object(Event.objects, 'filter', side_effect=find), patch.object(
            commands, 'event',
        ), patch('cab_platform.stage_substeps.phase') as phase:
            with self.assertRaisesRegex(commands.Refused, 'recovered-development-stage-out-of-order'):
                command(actor, {**data, 'stage': 9})
            with self.assertRaisesRegex(commands.Refused, 'stage-attempt-not-current'):
                command(actor, {**data, 'action': 'validate'})
            opening = command(actor, data)
            self.assertFalse(opening['validated'])
            with self.assertRaisesRegex(commands.Refused, 'stage-already-started'):
                command(actor, {**data, 'request_id': 'duplicate'})
            validated = command(actor, {**data, 'request_id': 'validate8', 'action': 'validate'})
            self.assertTrue(validated['validated'])
            self.assertEqual(validated['attempt'], opening['attempt'])
            self.assertFalse(validated['effects_replayed'])
            self.assertEqual([call.args[3] for call in phase.call_args_list], ['RUNNING', 'COMPLETED'])
            self.assertTrue(phase.call_args.args[4]['without_effect'])

    def test_profile_dispensation_records_opening_and_validation_for_same_attempt(self):
        from cab_platform import stage_protocol

        run = SimpleNamespace(cycle_steps=12, configuration={'cycle_profile': 'publication-12-v1'})
        active = {}
        with patch('cab_platform.stage_substeps.phase') as phase, patch.object(commands, 'event') as audit:
            stage_protocol.validate_profile_dispensations(run, range(1, 3), active, 3, 'preflight')
        self.assertEqual([call.args[3] for call in phase.call_args_list], ['RUNNING', 'COMPLETED'] * 2)
        events = [{'kind': call.args[1], 'data': call.args[2]} for call in audit.call_args_list]
        self.assertEqual(session_stage_progress.unvalidated_stages(active, events, 2), [])

    def test_repairs_historical_state_only_after_preview_and_preserves_receipts(self):
        actor = SimpleNamespace(active=True, role='admin', uid=0, pk='admin')
        row = SimpleNamespace(pk=45, state='SKIPPED', receipt={'delivery_id': 633}, save=Mock())
        run = SimpleNamespace(state='CLOSED', run_id='initial', session_id='native')
        closure = {'kind': 'recovered-development', 'receipt_id': 'sealed',
                   'reused_delivery': {'delivery_id': 633}}
        data = {'project_id': 'project', 'run_id': 'initial', 'delivery_id': 633}
        command = recovery_replay.reconcile_development_passages.__wrapped__
        with patch('cab_platform.resource_reservations.git_guard'), patch(
            'cab_platform.resource_reservations.resource_guard',
        ), patch.object(commands, 'run_scope', return_value=run), patch.object(
            run_lifecycle, 'terminal_proof', return_value={'receipt': closure},
        ), patch.object(recovery_replay, 'development_passages', return_value=[(8, row, 12, 14)]), patch.object(
            recovery_replay, 'track_development_passages',
        ) as track, patch.object(commands, 'projection'), patch.object(Event.objects, 'filter') as events, patch.object(
            commands, 'event',
        ) as audit:
            events.return_value.first.return_value = None
            preview = command(actor, data)
            self.assertEqual(preview['passages'][0]['state'], 'SKIPPED')
            self.assertFalse(preview['effects_issued'])
            row.save.assert_not_called()
            request = {**data, 'request_id': 'repair-passages', 'evidence_digest': preview['evidence_digest'],
                       'authorization': 'Le développeur valide la correction des passages sur leurs reçus.'}
            receipt = command(actor, request, apply=True)
            self.assertEqual(row.state, 'COMPLETED')
            self.assertEqual(row.receipt['original_state'], 'SKIPPED')
            self.assertEqual(receipt['closure_receipt'], 'sealed')
            self.assertEqual(receipt['stages'], [8])
            self.assertFalse(receipt['effects_issued'])
            track.assert_called_once()
            events.return_value.first.return_value = SimpleNamespace(data=audit.call_args.args[2])
            self.assertEqual(command(actor, request, apply=True), receipt)
            row.save.assert_called_once()


def capture_event(run, kind, data):
    return Event.objects.create(project=run.project, run=run, kind=kind, data=data)


def index_proof(run):
    index = GitSessionIndex.objects.get(initial_run=run)
    commands.require(run.state == 'CLOSED' and run.review.get('closure'), 'fixture-closure-required')
    commands.require(not index.effects.filter(state='UNKNOWN').exists(), 'closed-index-effects-protected')
    root = Path(run.project.root)
    evidence = index.origin['local']
    path = evidence['path']
    closed_index_recovery.pending_write(run, root, index.base_head, path, evidence, {}, {})
    return {'index_id': index.pk, 'index_sha256': evidence['sha256'],
            'source_revision': run.source_revision,
            'closure_receipt': run.review['closure']['receipt_id']}


def historical_sweep():
    with patch.object(closed_index_recovery, 'checked_snapshot', side_effect=index_proof), \
         patch.object(run_lifecycle, 'closed_change_issue', return_value=None), \
         patch.object(run_lifecycle, 'evaluate', return_value={'action': 'closed'}), \
         patch.object(run_replacement, 'retire_replaced_preflight'), \
         patch.object(commands, 'projection'), patch.object(commands, 'event', side_effect=capture_event):
        run_lifecycle.sweep(historical=True)


class LocalFinalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with connection.schema_editor() as editor:
            for model in MODELS:
                editor.create_model(model)

    @classmethod
    def tearDownClass(cls):
        with connection.schema_editor() as editor:
            for model in reversed(MODELS):
                editor.delete_model(model)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        key = hashlib.sha256(self._testMethodName.encode()).hexdigest()
        owner = Actor.objects.create(id=key, uid=os.getuid(), agent='fixture', token_hash=key)
        self.project = Project.objects.create(id=key, root=str(self.root), owner_uid=owner.uid)
        change = Change.objects.create(id=key, project=self.project, identifier='fixture')
        session = CodingSession.objects.create(id=key, project=self.project, native_id='fixture',
                                              agent='fixture', uid=owner.uid)
        self.run = Run.objects.create(project=self.project, run_id=key, session_id='fixture', actor=owner,
                                      mode='direct', change=change.identifier, change_record=change,
                                      coding_session=session, source_revision='fixture-revision',
                                      configuration={'statistics_at_closure': True})
        self.archive = 'openspec/changes/archive/2026-12-23-fixture'
        (self.root / self.archive).mkdir(parents=True)
        ChangeSource.objects.create(change=change, path=self.archive, archived=True)
        local = self.root / 'local.txt'
        local.write_text('fixture source\n', encoding='utf-8')
        sha, mode = closed_index_recovery.local_file(self.root, 'local.txt')
        self.index = GitSessionIndex.objects.create(
            change=change, session=session, initial_run=self.run,
            origin={'local': {'path': 'local.txt', 'sha256': sha, 'mode': mode}},
            base_head='fixture-head', index_path=str(self.root / 'private-index'))
        policy = {'nature': 'development', 'requirements': []}
        FinalizationPlan.objects.create(run=self.run, policy=policy, digest=commands.digest(policy))
        capture_event(self.run, 'native-coding-ended', {})

    def render_report(self, relative):
        path = self.root / relative
        path.write_text('Fixture report\n', encoding='utf-8')
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @contextmanager
    def fixture_boundaries(self):
        dossier = {'missing': [], 'proofs': [], 'source_revision': self.run.source_revision,
                   'archive_path': self.archive, 'artifact_groups': {}}
        with ExitStack() as stack:
            for module, name, value in (
                (run_finalization, 'dossier', dossier),
                (stats, 'discover', None),
                (stats, 'retire_file_lock', None),
                (stats, 'stage_document', None),
                (stats, 'stage_blockers', None),
                (ted_host, 'close_version', None),
                (run_replacement, 'link_recovery_on_close', None),
            ):
                stack.enter_context(patch.object(module, name, return_value=value))
            stack.enter_context(patch.object(phase_statistics, 'report_observer',
                                             return_value=lambda _phase: nullcontext()))
            stack.enter_context(patch.object(stats, 'file_hash', side_effect=lambda _project, path:
                                             hashlib.sha256(path.read_bytes()).hexdigest()))
            stack.enter_context(patch.object(stats, 'generate_change', side_effect=lambda _job, _change:
                SimpleNamespace(status='ready', source=SimpleNamespace(path=self.archive),
                                sha256=self.render_report(self.archive + '/STATISTICS.md'))))
            stack.enter_context(patch.object(stats, 'generate_global', side_effect=lambda _job:
                SimpleNamespace(sha256=self.render_report('STATISTICS.md'), next_full_sync=True,
                                coverage_complete=True)))
            stack.enter_context(patch.object(commands, 'event', side_effect=capture_event))
            stack.enter_context(patch.object(closed_index_recovery, 'checked_snapshot', side_effect=index_proof))
            yield

    def assert_terminal(self, receipt):
        self.run.refresh_from_db()
        self.index.refresh_from_db()
        self.assertEqual(self.run.state, 'CLOSED')
        self.assertEqual(self.index.state, 'RELEASED')
        self.assertEqual(self.run.review['closure'], receipt)
        self.assertFalse(receipt['delivered'])
        self.assertIsNone(receipt['terminal_git'])
        self.assertEqual(len(list(Event.objects.filter(run=self.run, kind='run-closed'))), 1)
        self.assertEqual(len(list(Event.objects.filter(run=self.run, kind='closed-session-index-released'))), 1)
        self.assertEqual(StatisticsJob.objects.filter(project=self.project, request_id__startswith='AUTO-FINALIZE-').count(), 1)
        self.assertEqual(hashlib.sha256((self.root / receipt['report']).read_bytes()).hexdigest(), receipt['sha256'])

    def test_contended_closure_has_priority_and_releases_automatically(self):
        from cab_platform.core.archive_retirement import project_lock_key

        with self.fixture_boundaries():
            with stats.guarded(self.project, 'sync', 'earlier-sync') as (owner, _):
                with self.assertRaisesRegex(commands.Refused, 'statistics-project-busy'):
                    run_finalization.process(self.run.pk)
                self.assertEqual(stats.sync(self.project, automatic=True)['state'], 'DEFERRED')
                with stats.guarded(self.project, 'sync', 'competing-sync', automatic=True) as deferred:
                    self.assertEqual(deferred, (None, None))
                self.assertEqual(StatisticsLock.objects.get(project=self.project).owner_id, owner.pk)
            competitor = connection.copy()
            try:
                with competitor.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_lock(%s)', [project_lock_key(self.project)])
                    with self.assertRaisesRegex(commands.Refused, 'archive-retirement-busy'):
                        run_finalization.process(self.run.pk)
            finally:
                competitor.close()
            self.assertEqual(stats.sync(self.project, automatic=True)['state'], 'DEFERRED')
            receipt = run_finalization.process(self.run.pk)
            self.assert_terminal(receipt)

    def test_concurrent_closure_does_not_duplicate_receipts(self):
        entered, resume = threading.Event(), threading.Event()

        def run_in_worker():
            try:
                return run_finalization.process(self.run.pk)
            finally:
                connections.close_all()

        qualified = index_proof

        def delay_restitution(run):
            entered.set()
            if not resume.wait(10):
                raise AssertionError('La demande concurrente n’a pas rendu la main.')
            return qualified(run)

        with self.fixture_boundaries(), patch.object(closed_index_recovery, 'checked_snapshot',
                                                     side_effect=delay_restitution):
            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(run_in_worker)
                try:
                    self.assertTrue(entered.wait(10))
                    self.assertIsNone(run_finalization.process(self.run.pk))
                finally:
                    resume.set()
                receipt = future.result(timeout=10)
            self.assertEqual(run_finalization.process(self.run.pk), receipt)
            self.assert_terminal(receipt)

    def test_restart_recovers_without_resealing_and_keeps_unknown_protected(self):
        with self.fixture_boundaries(), patch.object(run_lifecycle, 'advance_closed_session'):
            receipt = run_finalization.process(self.run.pk)
        self.index.refresh_from_db()
        self.assertEqual(self.index.state, 'OPEN')
        effect = GitSessionEffect.objects.create(run=self.run, git_index=self.index, request_id='protected',
                                                 request_digest='fixture', state='UNKNOWN')
        historical_sweep()
        self.index.refresh_from_db()
        self.assertEqual(self.index.state, 'OPEN')
        self.assertTrue(Event.objects.filter(run=self.run, kind='post-closure-index-blocked',
                                            data__reason='closed-index-effects-protected').exists())
        # This fixture supplies the evidence that resolved the simulated effect
        # and moves past the historical sweep's two-minute retry window.
        effect.state = 'COMPLETED'
        effect.save(update_fields=['state'])
        Event.objects.filter(run=self.run, kind='post-closure-index-blocked').update(
            created=timezone.now() - timedelta(minutes=3))
        subprocess.run([sys.executable, '-B', '-c',
                        'import django; django.setup(); '
                        'from cab_platform.core.tests_local_finalization import historical_sweep; historical_sweep()'],
                       check=True, timeout=20)
        self.assert_terminal(receipt)


class PermanentRecoveryEvidenceTests(unittest.TestCase):
    def setUp(self):
        from datetime import UTC, datetime, timedelta

        self.start = datetime(2026, 12, 31, 12, tzinfo=UTC)
        self.end = self.start + timedelta(seconds=2)
        self.sha = 'a' * 64
        self.successor = SimpleNamespace(actor_id=7, configuration={}, project=SimpleNamespace(identifier='cab'))
        self.package = SimpleNamespace(updated=self.start, receipt={'verified': True, 'package_sha256': self.sha})
        self.delivery = SimpleNamespace(pk=14, version='4.33.0', steps=Mock())
        self.delivery.steps.filter.return_value.first.return_value = self.package
        self.receipt = {'receipt_id': 'sealed', 'artifact_groups': {'package': self.sha}}

    def test_existing_manual_installation_is_unique_and_receipt_is_not_modified(self):
        from . import recovery_replay

        update = SimpleNamespace(pk='manual-cabu')
        with patch.object(recovery_replay.SystemUpdate.objects, 'filter') as query:
            manual = query.return_value.filter.return_value.exclude.return_value
            manual.order_by.return_value = [update]
            result = recovery_replay.reuse_installation_receipt(self.successor, self.delivery, self.receipt)
            self.assertEqual(result, update.pk)
            query.assert_called_once_with(actor_id=7, state='OK', target_version='4.33.0')
            self.assertEqual(query.return_value.filter.call_args.kwargs['result__package_sha256'], self.sha)
            manual.order_by.return_value = [update, SimpleNamespace(pk='another')]
            with self.assertRaisesRegex(commands.Refused, 'recovery-replay-installation-unproven'):
                recovery_replay.reuse_installation_receipt(self.successor, self.delivery, self.receipt)

    def test_old_zero_duration_uses_only_the_matching_validation_event(self):
        from cab_platform import cycle_tokens

        entry = {'attempt': 3, 'validated': True, 'cab': {'reused_delivery': {'delivery_id': 14}},
                 'token_tracking_passage': 8}
        run = SimpleNamespace(pk=5, cycle_steps=12, configuration={
            'cycle_profile': 'publication-12-v1', 'stage_protocol': {'active': {'11': entry}}})
        event = Mock()
        event.values_list.return_value = [self.end]
        with (patch.object(cycle_tokens.ChangeStageIteration.objects, 'filter') as passages,
              patch.object(cycle_tokens.Event.objects, 'filter', return_value=event) as events):
            row = SimpleNamespace(started_at=self.start, ended_at=self.start)
            passages.return_value.first.return_value = row
            self.assertEqual(cycle_tokens.reused_publication_pricing_ends(run), {8: self.end})
            self.assertEqual(events.call_args.kwargs['data__result__attempt'], 3)
            self.assertEqual(row.ended_at, self.start)
            event.values_list.return_value = []
            self.assertEqual(cycle_tokens.reused_publication_pricing_ends(run), {})
            event.values_list.return_value = [self.end, self.end]
            self.assertEqual(cycle_tokens.reused_publication_pricing_ends(run), {})

    def test_retained_archive_links_existing_update_before_creating_the_archive(self):
        from inspect import unwrap

        from . import run_lifecycle

        run = SimpleNamespace(run_id='reprise', project_id='project', session_id='session', generation=1,
                              state='CLOSED', configuration={})
        update = {'state': 'REUSED', 'request_id': 'manual-cabu', 'delivery_id': self.delivery.pk}
        proof = {'evaluation_digest': self.sha, 'archive_allowed': True, 'reasons': [],
                 'archive_worktree': {'state': 'RETAINED', 'installation': update}}
        run.save = Mock()

        def create_archive(**kwargs):
            self.assertEqual(run.configuration['post_close_update'], update)
            self.assertEqual(kwargs['evidence']['evaluation'], proof)
            return SimpleNamespace(pk=1, created=self.end)

        with (patch.object(run_lifecycle, 'scoped', return_value=run),
              patch.object(run_lifecycle, 'evaluate', return_value=proof),
              patch.object(run_lifecycle.SessionArchive.objects, 'filter') as existing,
              patch.object(run_lifecycle.SessionArchive.objects, 'create', side_effect=create_archive),
              patch('cab_platform.core.models.SessionProjection.objects.get',
                           return_value=SimpleNamespace(stage_progress={'total':12,'completed':12})),
              patch('cab_platform.session_stage_progress.require_complete_archive'),
              patch.object(run_lifecycle.c, 'event')):
            existing.return_value.first.return_value = None
            receipt = unwrap(run_lifecycle.archive_session)(object(), {
                'project_id': 'project', 'run_id': run.run_id, 'request_id': 'archive-retained',
                'evaluation_digest': self.sha, 'retain_worktree': True})
            self.assertTrue(receipt['archived'])
            run.save.assert_called_once_with(update_fields=['configuration'])
