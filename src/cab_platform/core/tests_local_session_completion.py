"""CCAB regression fixtures for local session completion, with no forge or service."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch

from django.db import connections, transaction
from unittest import TestCase

from cab_platform.closed_index_recovery import checked_snapshot, local_journal_extension, release
from cab_platform.publication_changelog import parse
from cab_platform.session_git import _index_path
from . import commands as c
from .models import (
    Actor, Change, CodingSession, Event, FinalizationPlan, GitSessionEffect, GitSessionIndex, Operation,
    Project, Run, SessionArchive, SessionProjection,
)
from .run_lifecycle import archive_session, evaluate
from .run_replacement import reconcile_local


BASE = b'# Historique des versions\n\n## 1.0.0 - 2026-01-01-00-00\n\n'
CRITERION = 'Qualify the complete change with isolated tests.'


def sha(raw):
    return sha256(raw).hexdigest()


def prepend(raw, stamp, change):
    header, rest = raw.split(b'\n\n', 1)
    return header + f'\n\n    - {stamp} - {change}\n        * Verified local source\n\n'.encode() + rest


class LocalSessionCompletionTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.key = sha(self._testMethodName.encode())[:16]
        self.actor = Actor.objects.create(id=self.key+'-actor', uid=os.getuid(), agent='codex', token_hash=self.key)
        self.project = Project.objects.create(id=self.key+'-project', root=str(self.root), owner_uid=os.getuid())
        self.actor.projects.add(self.project)
        self.session = CodingSession.objects.create(
            id=self.key+'-session', project=self.project, native_id='fixture-native', agent='codex', uid=os.getuid(),
        )
        self.native = {'source_file': '/fixture/session.jsonl', 'uid': os.getuid(), 'device': 1, 'inode': 2}
        resolver = patch.object(c, 'resolve_native', return_value=self.native)
        self.native_resolver = resolver.start()
        self.addCleanup(resolver.stop)

    def git(self, *args, index=None, data=None):
        env = {**os.environ, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
               'GIT_AUTHOR_NAME': 'Fixture', 'GIT_COMMITTER_NAME': 'Fixture',
               'GIT_AUTHOR_EMAIL': 'fixture@example.invalid', 'GIT_COMMITTER_EMAIL': 'fixture@example.invalid'}
        if index:
            env['GIT_INDEX_FILE'] = str(index)
        return subprocess.run(['/usr/bin/git', '-C', str(self.root), *args], input=data, env=env,
                              check=True, capture_output=True).stdout.strip().decode()

    def make_run(self, name, *, paused=False):
        change = Change.objects.create(id=self.key+'-'+name, project=self.project, identifier=name)
        run = Run.objects.create(
            run_id=name, project=self.project, session_id=self.session.native_id, actor=self.actor,
            coding_session=self.session, change=name, change_record=change, mode='direct',
            cycle_steps=12, stage=5 if paused else 12, state='WORKING' if paused else 'CLOSED',
            suspension='PAUSE' if paused else '', mandate={
                'criteria':[CRITERION], 'paths':['src'], 'native_source':self.native, 'framing_digest':name,
            }, configuration={'stage_protocol':{'current':{'stage':5, 'validated':False}}} if paused else {},
        )
        if not paused:
            archive = self.root / 'openspec' / 'changes' / 'archive' / ('2026-01-01-' + name)
            archive.mkdir(parents=True)
            (archive / 'proposal.md').write_text('# Archive\n', encoding='utf-8')
            (archive / 'tasks.md').write_text('- [x] Qualified\n', encoding='utf-8')
            run.review = {'closure':{'kind':'policy', 'branch':'TERMINÉ', 'delivered':False,
                                     'receipt_id':'closure-' + name, 'proofs':[{'rule_id':'web'}]}}
            run.save(update_fields=['review'])
            self.event(run, 'run-closed', run.review['closure'])
            policy = {'nature':'development', 'requirements':[], 'checks':[{'id':'web','criteria':[CRITERION]}]}
            FinalizationPlan.objects.create(run=run, policy=policy, digest=c.digest(policy),
                                            phase='CLOSED', receipt=run.review['closure'])
        return run

    def event(self, run, kind, data):
        return Event.objects.create(project=self.project, run=run, kind=kind, data=data)

    def journal(self, name, raw, stamp, *, attest=True):
        candidate = prepend(raw, stamp, name)
        run = self.make_run(name)
        action = {'state':'COMPLETED', 'heading':None, 'artifact_publication':False,
                  'sha256':sha(candidate), 'change':[stamp,name], 'history':c.digest(parse(raw))}
        run.configuration = {'stage_protocol':{'active':{'11':{
            'validated': True, 'attempt': 3, 'changelog': action,
        }}}}
        run.save(update_fields=['configuration'])
        if attest:
            self.event(run, 'stage-action-declared', {'result':{
                'action':'changelog', 'attempt':3, 'state':'COMPLETED', 'sha256':sha(candidate),
            }})
        return run, candidate

    def private_index(self, run, content):
        journal = self.root / 'CHANGELOG.md'
        journal.write_bytes(BASE)
        self.git('init', '-q')
        self.git('add', 'CHANGELOG.md')
        self.git('commit', '-qm', 'Fixture baseline')
        base = self.git('rev-parse', 'HEAD')
        session_index = GitSessionIndex.objects.create(
            change=run.change_record, session=self.session, initial_run=run, base_head=base,
            state='OPEN', origin={'staged_sources':['CHANGELOG.md']},
        )
        options = {}
        index = _index_path(self.project, session_index, options, os.environ.copy())
        self.git('read-tree', base, index=index)
        journal.write_bytes(content)
        self.git('add', 'CHANGELOG.md', index=index)
        tree = self.git('write-tree', index=index)
        oid = self.git('commit-tree', tree, '-p', base, data=b'Fixture private index\n')
        ref = 'refs/cab/fixture'
        self.git('update-ref', ref, oid)
        session_index.index_path = index
        session_index.keep_ref = ref
        session_index.keep_oid = oid
        session_index.save()
        return session_index

    def test_recovers_advanced_local_index_and_archives_run_without_git_writes(self):
        original, indexed = self.journal('original', BASE, '2026-01-01-01-00')
        index = self.private_index(original, indexed)
        _, later = self.journal('next', indexed, '2026-01-01-02-00')
        _, current = self.journal('last', later, '2026-01-01-03-00')
        local = self.root / 'CHANGELOG.md'
        local.write_bytes(current)
        common = self.root / '.git/index'
        private = Path(index.index_path)
        before = (common.read_bytes(), private.read_bytes(), self.git('rev-parse', 'HEAD', index.keep_ref))
        self.assertEqual(evaluate(original)['reasons'], ['session-archive-index-open'])
        with transaction.atomic():
            proof = checked_snapshot(original)
            self.assertEqual(proof['files'][0]['disposition'], 'locally-extended')
            self.assertEqual([x['run_id'] for x in proof['files'][0]['local_actions']], ['next', 'last'])
            receipt = release(original, proof, 'fixture-release')
        self.assertEqual(receipt['local_journal_proof'], proof['files'][0])
        connections.close_all()
        self.assertEqual((common.read_bytes(), private.read_bytes(), self.git('rev-parse', 'HEAD', index.keep_ref)), before)
        self.assertEqual(local.read_bytes(), current)
        evaluation = evaluate(original)
        self.assertTrue(evaluation['archive_allowed'])
        SessionProjection.objects.get_or_create(binding=original, defaults={
            'project': self.project, 'run_id': original.run_id,
        })
        data = {'project_id':self.project.pk, 'run_id':original.run_id,
                'request_id':'fixture-archive', 'evaluation_digest':evaluation['evaluation_digest']}
        self.assertEqual(archive_session(self.actor, data), archive_session(self.actor, data))
        self.assertEqual(SessionArchive.objects.filter(run=original).count(), 1)

    def test_rejects_missing_journal_receipt_and_tampered_content(self):
        original, indexed = self.journal('original', BASE, '2026-01-01-01-00')
        _, current = self.journal('next', indexed, '2026-01-01-02-00', attest=False)
        local = self.root / 'CHANGELOG.md'
        for raw in (current, current.replace(b'Verified local source', b'Changed by hand', 1)):
            local.write_bytes(raw)
            with self.assertRaisesRegex(c.Refused, 'closed-index-local-journal-unproven'):
                local_journal_extension(original, self.root, indexed, sha(raw))
            self.assertEqual(local.read_bytes(), raw)

    def test_unknown_index_effect_preserves_index_and_reference(self):
        original, indexed = self.journal('original', BASE, '2026-01-01-01-00')
        index = self.private_index(original, indexed)
        _, current = self.journal('another', indexed, '2026-01-01-02-00')
        (self.root / 'CHANGELOG.md').write_bytes(current)
        effect = GitSessionEffect.objects.create(run=original, git_index=index, state='UNKNOWN',
                                                 request_id='unknown-index-effect', request_digest='fixture')
        private = Path(index.index_path).read_bytes()
        with self.assertRaisesRegex(c.Refused, 'closure-effects-protected'):
            checked_snapshot(original)
        index.refresh_from_db()
        effect.refresh_from_db()
        self.assertEqual((index.state, effect.state), ('OPEN', 'UNKNOWN'))
        self.assertEqual(Path(index.index_path).read_bytes(), private)

    def replacement(self):
        old = self.make_run('predecessor', paused=True)
        successor = self.make_run('successor')
        self.event(old, 'stage-agent-validated', {'result':{'stage':4}})
        data = {'project_id':self.project.pk, 'run_id':old.run_id, 'replacement_run_id':successor.run_id}
        preview = reconcile_local(self.actor, data)
        return old, successor, {**data, 'expected_digest':preview['digest'],
                                'request_id':'fixture-replace', 'authorization':'Developer approved local replacement.'}

    def test_replacement_is_idempotent_under_concurrent_demand(self):
        old, successor, data = self.replacement()
        barrier = Barrier(2)

        def request():
            try:
                barrier.wait(timeout=10)
                return reconcile_local(self.actor, data, apply=True)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as workers:
            futures = [workers.submit(request) for _ in range(2)]
            first, second = [future.result(timeout=30) for future in futures]
        self.assertEqual(first, second)
        self.assertEqual(first['run_id'], successor.run_id)
        self.assertEqual(first['disposition'], 'superseded-before-implementation')
        old.refresh_from_db()
        self.assertEqual((old.state, old.stage, old.suspension), ('CANCELLED_BEFORE_START', 5, ''))
        self.assertEqual(Event.objects.filter(run=old, kind='stage-agent-validated').count(), 1)
        self.assertEqual(Event.objects.filter(run=old, kind='run-superseded-before-implementation').count(), 1)
        self.assertEqual(SessionArchive.objects.filter(run=old).count(), 1)
        with self.assertRaisesRegex(c.Refused, 'run-replacement-conflict'):
            reconcile_local(self.actor, {**data, 'authorization':'A different authorized request.'}, apply=True)

    def test_rejects_stale_preview_and_uncovered_successor(self):
        old, successor, data = self.replacement()
        successor.mandate = {**successor.mandate, 'framing_digest':'changed'}
        successor.save(update_fields=['mandate'])
        with self.assertRaisesRegex(c.Refused, 'run-local-replacement-preview-stale'):
            reconcile_local(self.actor, data, apply=True)
        successor.mandate = {**successor.mandate, 'criteria':['Different scope.']}
        successor.save(update_fields=['mandate'])
        with self.assertRaisesRegex(c.Refused, 'run-local-replacement-scope-uncovered'):
            reconcile_local(self.actor, data, apply=True)
        old.refresh_from_db()
        self.assertEqual((old.state, old.suspension), ('WORKING', 'PAUSE'))
        self.assertFalse(SessionArchive.objects.filter(run=old).exists())


    def test_replacement_refuses_divergent_native_identity_and_unknown_operation(self):
        old, _, data = self.replacement()
        self.native_resolver.return_value = {**self.native, 'inode': 42}
        with self.assertRaisesRegex(c.Refused, 'run-local-replacement-identity-divergent'):
            reconcile_local(self.actor, data, apply=True)
        self.native_resolver.return_value = self.native
        operation = Operation.objects.create(run=old, request_id='unknown-op', input_digest='fixture',
                                              state='UNKNOWN', source_revision='fixture', dispatch_nonce='fixture')
        with self.assertRaisesRegex(c.Refused, 'closure-effects-protected'):
            reconcile_local(self.actor, data, apply=True)
        operation.refresh_from_db()
        old.refresh_from_db()
        self.assertEqual((old.suspension, operation.state), ('PAUSE', 'UNKNOWN'))
