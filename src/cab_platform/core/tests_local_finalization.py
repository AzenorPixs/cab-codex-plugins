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
from unittest.mock import patch

from django.db import connection, connections
from django.utils import timezone

from cab_platform import closed_index_recovery, phase_statistics, ted_host
from cab_platform.core import commands, run_finalization, run_lifecycle, run_replacement
from cab_platform.core import statistics_service as stats
from cab_platform.core.models import (
    Actor, Change, ChangeSource, CodingSession, Event, FinalizationPlan, GitDelivery,
    GitSessionEffect, GitSessionIndex, Maintenance, Project, Run, SessionArchive,
    StatisticsDocument, StatisticsJob, StatisticsLock,
)


MODELS = (Actor, Project, Change, ChangeSource, CodingSession, Run, Event, FinalizationPlan,
          GitSessionIndex, GitSessionEffect, GitDelivery, Maintenance, SessionArchive,
          StatisticsDocument, StatisticsJob, StatisticsLock)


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
