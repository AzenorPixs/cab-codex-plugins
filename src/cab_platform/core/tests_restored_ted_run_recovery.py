"""Reprise d’un RUN clos après restauration Web TED confirmée."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from django.test import TestCase

from cab_platform import git_workspaces, ted_host, ted_web, version_skill

from . import commands as c, run_replacement as recovery
from .models import Actor, Change, CodingSession, Event, GitSessionIndex, Operation, Project, Run


class RestoredTedRunRecoveryTests(TestCase):
    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        project_root = directory / 'project'
        project_root.mkdir()
        self.worktree = directory / 'worktree'
        self.worktree.mkdir()
        self.project = Project.objects.create(id='project-ted-recovery', root=str(project_root), owner_uid=1000)
        self.actor = Actor.objects.create(id='native-coder', uid=1000, agent='codex', token_hash='11' * 32)
        self.admin = Actor.objects.create(id='local-admin', uid=0, agent='cab', role='admin', token_hash='22' * 32)
        session = CodingSession.objects.create(id='coding-session', project=self.project,
                                               native_id='native-thread', agent='codex', uid=1000)
        change = Change.objects.create(id='ted-change', project=self.project, identifier='width-change')
        self.record = {
            'profile': ted_web.PROFILE, 'state': 'RESTORED', 'root': str(directory / 'web'),
            'web_active': 'web-baseline', 'web_baseline': 'web-baseline',
        }
        workspace = {'root': str(self.worktree), 'identity': {'device': 1, 'inode': 2},
                     'state': 'PREPARED', 'base': 'ab' * 20}
        config = {
            'stage_protocol': {'current': {'stage': 6, 'attempt': 9}},
            'catalog_actions': [{'type': 'mandat', 'code': 'TED', 'version': '0.3.1'}],
            'ted': self.record,
            git_workspaces.KEY: workspace,
        }
        (self.worktree / 'frontend.tsx').write_text('const original = true')
        change_directory = self.worktree / 'openspec' / 'changes' / change.identifier
        change_directory.mkdir(parents=True)
        documents = {}
        for label, name in (('blocker', 'BLOCKERS.md'), ('report', 'STATISTICS.md')):
            path = change_directory / name
            path.write_text(label)
            documents[label] = {'path': str(path.relative_to(self.worktree)),
                                'sha256': sha256(path.read_bytes()).hexdigest()}
        self.closure = {'receipt_id': 'original-closure', 'branch': 'BLOQUÉ',
                        'source': {'root': workspace['root'], 'identity': workspace['identity']},
                        'report': documents['report']['path'], 'sha256': documents['report']['sha256'],
                        'blockers': documents['blocker']}
        self.run = Run.objects.create(
            project=self.project, run_id='original-run', session_id=session.native_id,
            coding_session=session, change_record=change, change=change.identifier, actor=self.actor,
            mode='direct', state='BLOCKED', stage=6, cycle_steps=12, configuration=config,
            mandate={'paths': ['frontend.tsx'], 'mandates': ['CAB', 'TED'], 'framing_digest': 'frame'},
            review={'closure': self.closure},
        )
        self.index = GitSessionIndex.objects.create(change=change, session=session, initial_run=self.run,
                                                    state='PENDING', base_head=workspace['base'])
        self.receipt = {'exit_code': 1, 'dispatched': True, 'execution_environment': 'ted-host',
                        'ted_environment': 'original-candidate'}
        self.failed = Operation.objects.create(
            run=self.run, request_id='failed-verification', state='COMPLETED', receipt=self.receipt,
            receipt_digest=c.digest(self.receipt), request={'kind': 'local', 'phase': 'verification',
            'generation': self.run.generation, 'ted_environment': 'original-candidate'},
        )
        self.restoration = Event.objects.create(project=self.project, run=self.run, kind='ted-confirm_live_restore',
                                                data={'digest': c.digest(self.record)})
        Event.objects.create(project=self.project, run=self.run, kind='run-closed', data=self.closure)
        self.enterContext(patch.object(git_workspaces, 'identity', return_value=workspace['identity']))
        self.enterContext(patch.object(git_workspaces, 'view', return_value=workspace))
        self.enterContext(patch.object(ted_host, 'web_slot', return_value=directory / 'restored-slot'))
        self.packet = {'project_id': self.project.pk, 'run_id': self.run.run_id}

    def preview(self):
        return recovery.recover_restored_ted_run(self.admin, self.packet)

    def apply_packet(self):
        return {**self.packet, 'request_id': 'same-recovery', 'evidence_digest': self.preview()['evidence_digest'],
                'authorization': 'Le développeur autorise la reprise du RUN original après restauration.'}

    def test_reopens_only_original_run_and_keeps_closure_and_index(self):
        packet = self.apply_packet()
        result = recovery.recover_restored_ted_run(self.admin, packet, resume=True)
        self.run.refresh_from_db()
        self.assertEqual(self.run.state, 'WORKING')
        self.assertEqual(result['run_id'], self.run.run_id)
        self.assertEqual(result['session_id'], self.run.session_id)
        self.assertTrue(result['restart'])
        self.assertEqual(Run.objects.count(), 1)
        self.assertEqual(GitSessionIndex.objects.get(pk=self.index.pk).state, 'PENDING')
        self.assertTrue(Event.objects.filter(run=self.run, kind='run-closed', data=self.closure).exists())
        self.assertTrue(Operation.objects.filter(pk=self.failed.pk, receipt_digest=c.digest(self.receipt)).exists())
        self.assertEqual(recovery.recover_restored_ted_run(self.admin, packet, resume=True), result)
        self.assertEqual(Event.objects.filter(kind=recovery.RESTORED_TED_RESUMED).count(), 1)
        with self.assertRaisesRegex(c.Refused, 'restored-ted-run-request-conflict'):
            recovery.recover_restored_ted_run(self.admin, {**packet, 'authorization': 'Une autre autorisation identique.'},
                                             resume=True)

    def test_drift_between_preview_and_apply_keeps_run_blocked(self):
        packet = self.apply_packet()
        (self.worktree / 'frontend.tsx').write_text('const original = false')
        with self.assertRaisesRegex(c.Refused, 'restored-ted-run-preview-stale'):
            recovery.recover_restored_ted_run(self.admin, packet, resume=True)
        self.run.refresh_from_db()
        self.assertEqual(self.run.state, 'BLOCKED')

    def test_unconfirmed_restoration_and_unknown_check_are_protected(self):
        self.restoration.data = {'digest': 'foreign'}
        self.restoration.save(update_fields=['data'])
        with self.assertRaisesRegex(c.Refused, 'ted-live-restore-unverified'):
            self.preview()
        self.restoration.data = {'digest': c.digest(self.record)}
        self.restoration.save(update_fields=['data'])
        self.failed.state = 'UNKNOWN'
        self.failed.save(update_fields=['state'])
        with self.assertRaisesRegex(c.Refused, 'closure-effects-protected'):
            self.preview()

    def test_read_only_inspection_does_not_authorize_a_coder(self):
        with self.assertRaisesRegex(c.Refused, 'restored-ted-run-admin-required'):
            recovery.recover_restored_ted_run(self.actor, self.packet)
        self.assertFalse(self.preview()['effects_issued'])


class RestoredTedSameVersionTests(unittest.TestCase):
    def setUp(self):
        self.candidate = Path('/tmp/cab-candidate-refresh-proof')
        self.record = {'state': 'RESTORED', 'root': '/var/cab/web', 'profile': ted_web.PROFILE,
                       'version': '4.28.10', 'marker_digest': 'unchanged-marker', 'files': {},
                       'web_active': 'expected-web', 'web_baseline': 'expected-web',
                       'web_adapter': {'id': 'adapter'}}
        self.run = SimpleNamespace()
        self.enterContext(patch.object(version_skill, 'publication_only', return_value=True))
        self.enterContext(patch.object(ted_host, 'live_contract', return_value=True))
        self.enterContext(patch.object(ted_host, 'restored_web_preflight', return_value=None))
        self.enterContext(patch.object(ted_host, 'resolve_web_adapter', return_value=self.record['web_adapter']))
        self.enterContext(patch.object(ted_host, 'source_version', return_value=self.record['version']))
        self.enterContext(patch.object(ted_web, 'version', return_value=('4.28.10', 'unchanged-marker')))
        self.enterContext(patch.object(ted_host, 'renewed_web_candidate', return_value=self.candidate))
        self.enterContext(patch.object(ted_host.c, 'event'))
        self.updated = {**self.record, 'state': 'ACTIVE'}

    def renew(self):
        with patch.object(ted_host, 'qualify_web', return_value=self.updated):
            return ted_host.refresh_web_preflight(self.run, self.record, {
                'digest': ted_host.deployment_digest(self.record), 'after_restore': True,
            })

    def test_same_version_creates_a_new_slot_epoch(self):
        result = self.renew()
        self.assertEqual(result['state'], 'ACTIVE')
        self.assertEqual(result['web_slot_epoch'], self.candidate.name)

    def test_same_version_refuses_divergent_baseline(self):
        self.updated['web_baseline'] = 'another-generation'
        with self.assertRaisesRegex(c.Refused, 'ted-rebase-restored-baseline-divergent'):
            self.renew()
