"""Recette PostgreSQL et Git de la preuve de projection retenue."""
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import sys
import unittest
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

root = Path.cwd()
sys.path.insert(0, str(root / 'src'))
historical = root / 'openspec/changes/archive/2026-12-14-recover-interrupted-git-publication-after-commit/qualification.py'
spec = importlib.util.spec_from_file_location('historical_postcommit', historical)
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)

HistoricalAdmission = legacy.PostgreSQLAdmission
HistoricalProofs = legacy.Proofs
HistoricalGit = legacy.RealGit


class ProjectionBoundary(unittest.TestCase):
    def setUp(self):
        from django.db import transaction
        from django.utils import timezone
        from cab_platform.core import models

        isolation = transaction.atomic()
        isolation.__enter__()
        self.addCleanup(isolation.__exit__, None, None, None)
        self.addCleanup(transaction.set_rollback, True)
        self.identity = {'device': 1, 'inode': 2}
        self.enterContext(patch.object(legacy.workspaces, 'identity', return_value=self.identity))
        self.actor = models.Actor.objects.create(
            pk='projection-owner', uid=0, agent='cab', role='admin', token_hash='projection',
        )
        self.project = models.Project.objects.create(pk='9' * 64, root='/projection/test', owner_uid=0)
        self.change = models.Change.objects.create(
            pk='8' * 64, project=self.project, identifier='projection-fixture',
        )
        self.run = models.Run.objects.create(
            project=self.project, actor=self.actor, run_id='projection-fixture',
            session_id='projection', change='projection-fixture', mode='direct',
            change_record=self.change, configuration={'git_worktree': {
                'branch': 'cab/change/fixture', 'root': '/projection/private', 'identity': self.identity,
            }},
        )
        self.index = models.GitSessionIndex.objects.create(
            change=self.change, index_path='/projection/index', state='COMMITTED',
        )
        self.projection = {'state': 'PENDING', 'head': legacy.HEAD, 'commit': legacy.HEAD,
                           'parent': 'c' * 40, 'paths': ['a.py', 'b.py'], 'pending': [],
                           'conflicts': [{'path': 'a.py', 'reason': 'foreign-reservation'}]}
        cleanup = {'state': 'RETAINED', 'reason': 'git-alignment-projection-unconfirmed',
                   'commit': legacy.HEAD, 'branch': 'cab/change/fixture', 'worktree': '/projection/private'}
        self.receipt = models.GitDelivery.objects.create(
            run=self.run, project=self.project, git_index=self.index, version='4.20.1',
            state='UNKNOWN', commit_oid=legacy.HEAD, plan={
                'git_only': True, 'preserve_version': True, 'workspace_projection': self.projection,
                'worktree_cleanup': cleanup,
            },
        )
        self.event = models.Event.objects.create(
            run=self.run, project=self.project, kind='git-worktree-projection-observed',
            data=self.projection,
        )
        stage = models.ChangeStage.objects.create(change=self.change, key='cleanup')
        phase_ref = legacy.commands.digest([self.run.pk, 'phase', f'worktree-cleanup-{self.receipt.pk}'])
        self.phase = models.ChangeStageIteration.objects.create(
            stage=stage, run=self.run, state='FAILED', reference=phase_ref, receipt=cleanup,
            ended_at=timezone.now(),
        )
        self.ready = {**self.projection, 'pending': ['a.py'], 'conflicts': []}

    def test_expired_reservation_admits_only_previously_blocked_paths(self):
        with patch.object(legacy.workspaces, 'projection_for_delivery', return_value=self.ready) as observe:
            proof = legacy.recovery.projection_boundary(self.receipt)
        self.assertEqual(proof, {'event_id': self.event.pk, 'cleanup_id': self.phase.pk,
                                 'paths': ['a.py'], 'commit': legacy.HEAD})
        observe.assert_called_once_with(self.receipt)
        for live in (self.projection, {**self.ready, 'pending': ['b.py']},
                     {**self.ready, 'head': 'd' * 40}):
            with self.subTest(live=live), patch.object(
                    legacy.workspaces, 'projection_for_delivery', return_value=live):
                with self.assertRaisesRegex(legacy.commands.Refused, 'postcommit-projection-still-protected'):
                    legacy.recovery.projection_boundary(self.receipt)

    def test_proof_must_match_durable_cleanup(self):
        self.phase.receipt = {**self.phase.receipt, 'commit': 'd' * 40}
        self.phase.save(update_fields=['receipt'])
        with self.assertRaisesRegex(legacy.commands.Refused, 'postcommit-projection-history-divergent'):
            legacy.recovery.projection_boundary(self.receipt)

    def test_new_observation_preserves_terminal_phase(self):
        from cab_platform.core import models

        self.receipt.plan['publication_ref'] = 'publication-fixture'
        ref = legacy.commands.digest([self.run.pk, 'phase', 'publication-fixture'])
        self.phase.reference = ref
        self.phase.save(update_fields=['reference'])
        with patch('cab_platform.stage_substeps.phase') as phase:
            observed = legacy.recovery.resume_observation(self.receipt, 'proof-request')
        self.assertNotEqual(observed, 'publication-fixture')
        self.assertEqual(self.receipt.plan['publication_ref'], 'publication-fixture')
        phase.assert_called_once_with(self.run, 'publication', observed, 'RUNNING',
                                      {'delivery_id': self.receipt.pk, 'prior': 'publication-fixture',
                                       'commit_replayed': False})
        self.assertEqual(models.ChangeStageIteration.objects.get(pk=self.phase.pk).state, 'FAILED')

    def test_worker_rechecks_and_projects_without_rewriting_commit(self):
        with patch.object(legacy.workspaces, 'projection_for_delivery', return_value=self.ready):
            proof = legacy.recovery.projection_boundary(self.receipt)
        self.receipt.plan['resume_worktree_projection'] = proof
        self.receipt.save(update_fields=['plan'])
        synchronized = {**self.ready, 'state': 'SYNCHRONIZED', 'pending': []}
        with patch.object(legacy.workspaces, 'projection_for_delivery', side_effect=[self.ready, synchronized]) as project:
            with patch.object(legacy.recovery.c, 'event') as event:
                legacy.recovery.finish_projection(self.receipt, proof)
        self.assertEqual(project.call_count, 2)
        self.assertEqual(project.call_args.kwargs, {'apply': True})
        event.assert_called_once()
        self.receipt.refresh_from_db()
        self.assertEqual(self.receipt.commit_oid, legacy.HEAD)
        self.assertEqual(self.receipt.tag_oid, '')
        self.assertEqual(self.receipt.plan['workspace_projection'], synchronized)
        self.assertNotIn('resume_worktree_projection', self.receipt.plan)


class ConcurrentAdmission(unittest.TestCase):
    def test_same_request_in_flight_admits_only_one_worker(self):
        from django.db import connections
        from cab_platform.core import models

        actor, _ = models.Actor.objects.get_or_create(
            pk='system-admin', defaults={'uid': 0, 'agent': 'cab', 'role': 'admin', 'token_hash': 'fixture'},
        )
        project = models.Project.objects.create(pk='7' * 64, root='/projection/race', owner_uid=0)
        change = models.Change.objects.create(pk='6' * 64, project=project, identifier='projection-race')
        run = models.Run.objects.create(project=project, actor=actor, run_id='projection-race',
                                        session_id='projection-race', change='projection-race', mode='direct')
        index = models.GitSessionIndex.objects.create(change=change, index_path='/projection/race/index',
                                                     state='COMMITTED')
        row = models.GitDelivery.objects.create(project=project, run=run, git_index=index, state='UNKNOWN',
                                                version='4.20.1', commit_oid=legacy.HEAD,
                                                plan={'preserve_version': True})
        local = {'projection_boundary': {'event_id': 3, 'cleanup_id': 4,
                                         'paths': ['a.py'], 'commit': legacy.HEAD}}
        remote = {'forges': []}
        gate = Barrier(2)

        def preflight(_receipt):
            gate.wait(timeout=10)
            return remote

        request = {'action': legacy.recovery.ACTIONS[1], 'project_id': project.pk,
                   'run_id': run.run_id, 'delivery_id': row.pk, 'request_id': 'same-projection-request',
                   'expected_digest': legacy.commands.digest({'local': local, 'preflight': remote}),
                   'authorization': 'Validation de la reprise concurrente en recette.'}

        def admit():
            try:
                return legacy.recovery.dispatch(actor, request)
            finally:
                connections.close_all()

        def emit(observed_run, kind, data):
            models.Event.objects.create(run=observed_run, project=project, kind=kind, data=data)

        with patch.object(legacy.recovery, 'snapshot', return_value=local), \
                patch.object(legacy.recovery, 'observe_forges', side_effect=preflight), \
                patch.object(legacy.recovery.delivery, '_launch_delivery') as launch, \
                patch.object(legacy.recovery.c, 'event', side_effect=emit):
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda _index: admit(), range(2)))
            self.assertEqual(results[0]['receipt'], results[1]['receipt'])
            self.assertFalse(results[0]['receipt']['commit_replayed'])
            launch.assert_called_once_with(row.pk)
            with self.assertRaisesRegex(legacy.commands.Refused, 'postcommit-request-conflict'):
                legacy.recovery.dispatch(actor, {**request, 'authorization': 'Une autre décision de reprise en recette.'})
        row.refresh_from_db()
        self.assertEqual(row.plan['resume_worktree_projection'], local['projection_boundary'])
        self.assertEqual((row.commit_oid, row.tag_oid), (legacy.HEAD, ''))
        models.Event.objects.filter(run=run).delete()
        row.delete()
        index.delete()
        run.delete()
        change.delete()
        project.delete()
        actor.delete()


class WorktreeReports(unittest.TestCase):
    def test_only_attested_report_preimages_can_be_projected_before_retirement(self):
        import os
        import subprocess
        import tempfile
        from types import SimpleNamespace
        from cab_platform import branch_alignment as alignment

        with tempfile.TemporaryDirectory(prefix='cab-cleanup-reports-') as name:
            root = Path(name)
            main = root / 'main'
            private = root / 'private'
            main.mkdir()

            def git(directory, *args):
                return subprocess.check_output(['/usr/bin/git', '-C', str(directory), *args],
                                               env=legacy.GIT_ENV, stderr=subprocess.PIPE).decode().strip()

            git(main, 'init', '--template=', '-b', 'main')
            git(main, 'config', 'user.name', 'CAB')
            git(main, 'config', 'user.email', 'cab@recette.invalid')
            (main / 'app.py').write_text('v1\n')
            (main / 'STATISTICS.md').write_text('rapport initial\n')
            git(main, 'add', '.')
            git(main, 'commit', '-m', 'Base')
            previous = git(main, 'rev-parse', 'HEAD')
            git(main, 'worktree', 'add', '-b', 'cab/change/fixture', str(private))
            (main / 'app.py').write_text('v2\n')
            (main / 'STATISTICS.md').write_text('rapport intégré\n')
            (main / 'extra.md').write_text('autre rapport intégré\n')
            git(main, 'add', '.')
            git(main, 'commit', '-m', 'Candidat')
            integrated = git(main, 'rev-parse', 'HEAD')
            (private / 'app.py').write_text('v2\n')
            source = SimpleNamespace(root=str(private), owner_uid=os.getuid())
            run = SimpleNamespace(project=source, configuration={
                'git_worktree': {'branch': 'cab/change/fixture'},
            })
            with patch.object(legacy.workspaces, 'source_project', return_value=source), \
                    patch.object(alignment, 'integrated_report_paths', return_value=['STATISTICS.md', 'extra.md']):
                (private / 'STATISTICS.md').write_text('édition étrangère\n')
                with self.assertRaisesRegex(legacy.commands.Refused, 'git-alignment-worktree-local-content'):
                    alignment._clean_checkout(run, str(private), {}, legacy.GIT_ENV, previous, integrated,
                                              delivery=object())
                self.assertEqual((private / 'STATISTICS.md').read_text(), 'édition étrangère\n')
                (private / 'STATISTICS.md').write_text('rapport initial\n')
                alignment._clean_checkout(run, str(private), {}, legacy.GIT_ENV, previous, integrated,
                                          delivery=object())
            self.assertEqual(git(private, 'rev-parse', 'HEAD'), integrated)
            self.assertEqual(git(private, 'status', '--porcelain'), '')


if __name__ == '__main__':
    legacy.main()
