"""Recette PostgreSQL et Git isolée de la réconciliation statistique."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch

from django.db import connections
from django.test import TransactionTestCase

from . import commands as c
from . import run_finalization, statistics_service, statistics_supersession as recovery
from .models import (
    Actor, Change, Event, FinalizationPlan, GitDelivery, GitSessionIndex, Project,
    Run, RunEvidence, StatisticsJob, StatisticsLock,
)


class StatisticsSupersessionTests(TransactionTestCase):
    available_apps = ['cab_platform.core']

    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.archive = 'openspec/changes/archive/2026-01-02-fixture'
        (self.root / self.archive).mkdir(parents=True)
        (self.root / self.archive / 'proposal.md').write_text('# Correction de recette\n')
        (self.root / self.archive / 'tasks.md').write_text('# Tâches\n\n- [x] Vérifier la recette\n')
        self.git('init', '-q', '-b', 'main')
        self.project = Project.objects.create(pk='proof-project', root=str(self.root),
                                              owner_uid=os.getuid(), owner_gid=os.getgid())
        self.admin = Actor.objects.create(pk='system-admin', active=True, uid=0, role='admin',
                                            agent='system', token_hash='fixture-admin')
        statistics_service.sync(self.project, 'fixture-initial-reports', generate='fixture')
        self.change = Change.objects.get(project=self.project, identifier='fixture')
        self.git('add', '--all')
        self.git('commit', '-qm', 'Livraison de recette')
        self.git('tag', '-a', '0.0.1', '-m', 'Livraison de recette')
        self.head = self.git('rev-parse', 'HEAD')
        self.tag = self.git('rev-parse', 'refs/tags/0.0.1')
        self.run = Run.objects.create(
            project=self.project, actor=self.admin, run_id='fixture-run', session_id='fixture-session',
            mode='direct', change='fixture', change_record=self.change, state='FINALIZING', stage=12,
            cycle_steps=12, mandate={'paths': [self.archive + '/tasks.md']},
            configuration={'statistics_at_closure': True,
                           'stage_protocol': {'active': {'12': {'stage': 12, 'validated': True}}}},
        )
        self.index = GitSessionIndex.objects.create(change=self.change, index_path='retired', state='RETIRED')
        intent = {'path': 'STATISTICS.md', 'sha256': 'a' * 64, 'state': 'RUNNING'}
        self.job = StatisticsJob.objects.create(
            pk='d' * 32, project=self.project, request_id='fixture-unknown', action='sync', state='UNKNOWN',
            owner_pid=0, owner_start='dead',
            result={'error': 'statistics-global-index-divergent', 'global_index': intent,
                    'indexed_documents': {'STATISTICS.md': intent}},
        )
        StatisticsLock.objects.filter(project=self.project).update(owner=self.job)
        producer = 'cab-delivery:' + self.project.pk
        self.delivery = GitDelivery.objects.create(
            project=self.project, run=self.run, git_index=self.index, version='0.0.1',
            state='COMPLETED', commit_oid=self.head, tag_oid=self.tag,
            plan={'scope': 'project', 'evidence_producer': producer, 'source_revision': 'b' * 64},
        )
        payload = {'kind': 'publication', 'result': 'passed', 'reference': f'cab-delivery-{self.delivery.pk}',
                   'source_revision': 'b' * 64, 'scope': {'project_id': self.project.pk, 'run_id': self.run.run_id}}
        self.evidence = RunEvidence.objects.create(run=self.run, source='producer:' + producer,
                                                    evidence_id='fixture-publication', payload=payload,
                                                    digest=c.digest(payload))
        self.args = {'project_id': self.project.pk, 'run_id': self.run.run_id,
                     'job_id': self.job.pk, 'delivery_id': self.delivery.pk}

    def git(self, *args):
        env = {**os.environ, 'GIT_AUTHOR_NAME': 'Recette CAB', 'GIT_AUTHOR_EMAIL': 'fixture@invalid',
               'GIT_COMMITTER_NAME': 'Recette CAB', 'GIT_COMMITTER_EMAIL': 'fixture@invalid'}
        return subprocess.check_output(['/usr/bin/git', '-C', str(self.root), *args],
                                       env=env, text=True, timeout=10).strip()

    def preview(self):
        return recovery.dispatch(self.admin, 'inspect', self.args)

    def application(self, preview):
        return {**self.args, 'request_id': 'same-reconciliation',
                'expected_digest': preview['expected_digest'],
                'authorization': 'Validation administrative de la fixture SGS isolée.'}

    def protected(self):
        self.assertEqual(StatisticsLock.objects.get(project=self.project).owner_id, self.job.pk)
        self.assertFalse(Event.objects.filter(run=self.run, kind=recovery.RECOVERED).exists())

    def prepare_archived_blocker(self):
        source = self.root / self.archive / 'BLOCKERS.md'
        source.write_text('# Blocage conservé dans l’archive\n', encoding='utf-8')
        self.git('add', '--', str(source))
        self.git('commit', '-qm', 'Rapport de blocage archivé')
        self.git('tag', '-fa', '0.0.1', '-m', 'Livraison de recette')
        self.delivery.commit_oid = self.git('rev-parse', 'HEAD')
        self.delivery.tag_oid = self.git('rev-parse', 'refs/tags/0.0.1')
        self.delivery.save(update_fields=['commit_oid', 'tag_oid'])
        old_path = 'openspec/changes/fixture/BLOCKERS.md'
        self.job.result = {
            'error': 'statistics-global-index-divergent',
            'indexed_documents': {old_path: {
                'path': old_path, 'state': 'RUNNING',
                'sha256': statistics_service.file_hash(self.project, source),
            }},
        }
        self.job.save(update_fields=['result'])
        return old_path, source

    def test_archived_blocker_releases_only_the_same_lock(self):
        old_path, source = self.prepare_archived_blocker()
        original_job = StatisticsJob.objects.values().get(pk=self.job.pk)
        original_index = self.git('ls-files', '--stage')
        preview = self.preview()
        self.protected()
        self.assertEqual(preview['proof']['obsolete_path'], old_path)
        self.assertEqual(preview['proof']['reports'],
                         {f'{self.archive}/BLOCKERS.md': statistics_service.file_hash(self.project, source)})
        request = self.application(preview)
        receipt = recovery.dispatch(self.admin, 'apply', request)
        self.assertEqual(recovery.dispatch(self.admin, 'apply', request), receipt)
        self.assertTrue(receipt['lock_released'])
        self.assertFalse(receipt['effects_replayed'])
        self.assertEqual(StatisticsJob.objects.values().get(pk=self.job.pk), original_job)
        self.assertEqual(self.git('ls-files', '--stage'), original_index)
        self.assertEqual(self.git('rev-parse', 'HEAD'), self.delivery.commit_oid)
        self.assertIsNone(StatisticsLock.objects.get(project=self.project).owner_id)

    def test_archived_blocker_preserves_lock_on_divergent_content_or_old_index_entry(self):
        old_path, source = self.prepare_archived_blocker()
        original = source.read_bytes()
        source.write_bytes(original + b'Local\n')
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-reports-divergent'):
            self.preview()
        source.write_bytes(original)
        old = self.root / old_path
        old.parent.mkdir()
        old.write_bytes(original)
        self.git('add', '--', old_path)
        old.unlink()
        old.parent.rmdir()
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-active-report-present'):
            self.preview()
        self.protected()

    def test_reconciles_then_seals_without_changing_delivery_or_git(self):
        original_job = StatisticsJob.objects.values().get(pk=self.job.pk)
        original_delivery = GitDelivery.objects.values().get(pk=self.delivery.pk)
        original_tree = self.git('ls-files', '--stage')
        plan = FinalizationPlan.objects.create(run=self.run, policy={
            'nature': 'delivery', 'requirements': [{'kind': 'publication'}],
        })
        Event.objects.create(project=self.project, run=self.run, kind='native-coding-ended', data={'roles': {}})
        dossier = {'missing': [], 'archive_path': self.archive, 'proofs': [{'id': self.evidence.pk}],
                   'source_revision': 'b' * 64, 'artifact_groups': {}}
        with (patch.object(run_finalization, 'dossier', return_value=dossier),
              patch('cab_platform.phase_statistics.report_observer', return_value=lambda _: nullcontext())):
            with self.assertRaisesRegex(c.Refused, 'statistics-effect-unknown'):
                run_finalization.process(self.run.pk)
            preview = self.preview()
            self.protected()
            request = self.application(preview)
            receipt = recovery.dispatch(self.admin, 'apply', request)
            self.assertEqual(receipt, recovery.dispatch(self.admin, 'apply', request))
            with self.assertRaisesRegex(c.Refused, 'statistics-supersession-request-conflict'):
                recovery.dispatch(self.admin, 'apply', {**request, 'authorization': 'Une autre intention administrative.'})
            self.assertEqual(
                Event.objects.get(run=self.run, kind=recovery.RECOVERED).data['original_receipt']['result'],
                original_job['result'],
            )
            self.assertIsNone(StatisticsLock.objects.get(project=self.project).owner_id)
            terminal = run_finalization.process(self.run.pk)
        self.run.refresh_from_db()
        plan.refresh_from_db()
        self.assertEqual(self.run.state, 'CLOSED')
        self.assertEqual(terminal, plan.receipt)
        self.assertTrue(terminal['delivered'])
        self.assertEqual(StatisticsJob.objects.values().get(pk=self.job.pk), original_job)
        self.assertEqual(GitDelivery.objects.values().get(pk=self.delivery.pk), original_delivery)
        self.assertEqual(self.git('rev-parse', 'HEAD'), self.head)
        self.assertEqual(self.git('rev-parse', 'refs/tags/0.0.1'), self.tag)
        self.assertEqual(self.git('ls-files', '--stage'), original_tree)
        self.assertEqual(self.git('remote'), '')

    def test_live_writer_and_missing_later_attestation_keep_protection(self):
        with patch.object(recovery, 'alive', return_value=True):
            with self.assertRaisesRegex(c.Refused, 'statistics-supersession-writer-active'):
                self.preview()
        RunEvidence.objects.filter(pk=self.evidence.pk).update(created=self.job.created)
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-delivery-unproven'):
            self.preview()
        self.protected()

    def test_file_index_head_and_commit_divergence_keep_protection(self):
        source = self.root / 'STATISTICS.md'
        original = source.read_bytes()
        source.write_bytes(original + b'\nlocal\n')
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-reports-divergent'):
            self.preview()
        self.git('add', '--', 'STATISTICS.md')
        source.write_bytes(original)
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-reports-divergent'):
            self.preview()
        self.git('commit', '-qm', 'HEAD divergent')
        self.git('add', '--', 'STATISTICS.md')
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-reports-divergent'):
            self.preview()
        self.git('commit', '-qm', 'Contenu publié restauré')
        self.preview()
        self.protected()

    def test_stale_preview_and_unrelated_pending_document_are_refused(self):
        request = self.application(self.preview())
        self.git('commit', '--allow-empty', '-qm', 'Nouveau HEAD')
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-preview-stale'):
            recovery.dispatch(self.admin, 'apply', request)
        self.job.result['indexed_documents']['autre/STATISTICS.md'] = {'state': 'RUNNING'}
        self.job.save(update_fields=['result'])
        with self.assertRaisesRegex(c.Refused, 'statistics-supersession-unknown-scope'):
            self.preview()
        self.protected()

    def test_concurrent_application_has_one_audit_receipt(self):
        request = self.application(self.preview())
        ready = Barrier(2, timeout=5)

        def apply():
            try:
                ready.wait()
                return recovery.dispatch(self.admin, 'apply', request)
            except c.Refused as error:
                if error.code == 'archive-retirement-busy':
                    return None
                raise
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks = [pool.submit(apply) for _ in range(2)]
            receipts = [task.result(timeout=15) for task in tasks]
        durable = recovery.dispatch(self.admin, 'apply', request)
        self.assertIn(durable, receipts)
        self.assertTrue(all(receipt in (None, durable) for receipt in receipts))
        self.assertEqual(Event.objects.filter(run=self.run, kind=recovery.RECOVERED).count(), 1)
