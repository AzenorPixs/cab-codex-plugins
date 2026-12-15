"""Vérifications Git locales de la reprise du premier commit."""

import hashlib
import os
from contextlib import ExitStack, nullcontext
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from cab_platform import unborn_index_recovery as recovery
from cab_platform.core.commands import Refused
from cab_platform.git_commit_remove import context
from cab_platform.session_git import _written_fingerprint


class FirstCommitRecoveryTests(SimpleTestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.git('init', '--initial-branch=main')
        self.gitdir = self.root / '.git'
        self.private_dir = self.gitdir / 'cab-session-index'
        self.private_dir.mkdir(mode=0o700)
        token = hashlib.sha256(b'1:session').hexdigest()
        self.private = self.private_dir / (token + '.index')
        self.private_env = {**os.environ, 'GIT_INDEX_FILE': str(self.private)}
        self.git('read-tree', '--empty', env=self.private_env)
        self.source = 'openspec/changes/example/proposal.md'
        self.archive = 'openspec/changes/archive/2026-12-15-example/proposal.md'
        self.write(self.source, 'Proposition\n')
        self.write('README.md', 'Base\n')
        self.write('.gitignore', 'secret.env\n')
        self.write('secret.env', 'local\n')
        self.git('add', self.source, env=self.private_env)
        self.git('add', '--all')
        self.git('-c', 'user.name=CAB', '-c', 'user.email=cab@example.invalid', 'commit', '-m', 'Initialisation')
        self.head = self.git('rev-parse', 'HEAD')
        self.write(self.archive, 'Proposition\n')
        (self.root / self.source).unlink()
        self.write('CHANGELOG.md', 'Journal qualifié\n')
        self.write('README.md', 'Modification concurrente\n')
        self.git('add', 'README.md')
        self.git('add', 'CHANGELOG.md', env=self.private_env)
        keep = self.git('write-tree', env=self.private_env)
        keep_ref = 'refs/cab/session-index/' + token
        self.git('update-ref', keep_ref, keep)
        self.project = SimpleNamespace(root=str(self.root), owner_uid=os.getuid(),
                                       owner_gid=os.getgid(), creation_state='READY')
        self.run = SimpleNamespace(pk=17, project=self.project, configuration={}, state='WORKING')
        self.index = SimpleNamespace(
            pk=4, change_id=1, session_id='session', state='OPEN', base_head='', initial_run_id=None,
            index_path=str(self.private), keep_ref=keep_ref, keep_oid=keep,
            origin={'staged_sources': [self.source, 'CHANGELOG.md'],
                    'finished_writes': {self.source: None, self.archive: _written_fingerprint(self.project, self.archive)},
                    'archive_publication_moves': {self.archive: _written_fingerprint(self.project, self.archive)}},
            save=Mock(),
        )
        self.options, self.env = context(self.project)

    def git(self, *args, env=None):
        return subprocess.check_output(['/usr/bin/git', '-C', str(self.root), *args], env=env,
                                       stderr=subprocess.PIPE).decode().strip()

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def entries(self, ref=None, env=None):
        args = ('ls-tree', '-rz', ref) if ref else ('ls-files', '--stage', '-z')
        return recovery._entries(self.project, self.options, env or self.env, *args, indexed=ref is None)

    def changes(self):
        with patch.object(recovery.Event.objects, 'filter') as events:
            events.return_value.order_by.return_value.first.return_value = SimpleNamespace(
                data={'source': 'openspec/changes/example', 'archive': str(Path(self.archive).parent)})
            return recovery._qualified_entries(
                self.run, self.index, self.entries(ref=self.head),
                self.entries(env=self.private_env), self.entries(), self.project, self.options, self.env)

    def test_exact_archive_and_journal_delta_preserves_concurrent_entries(self):
        changes = self.changes()
        self.assertEqual(set(changes), {self.source, self.archive, 'CHANGELOG.md'})
        self.assertIsNone(changes[self.source]['after'])
        self.assertEqual(changes[self.source]['archive_destination'], self.archive)
        self.assertIn('README.md', self.entries())
        self.assertNotIn('secret.env', self.entries())
        self.assertEqual((self.root / 'README.md').read_text(), 'Modification concurrente\n')

    def test_qualified_file_divergence_refuses(self):
        self.write(self.archive, 'Archive altérée\n')
        with self.assertRaises(Refused) as refused:
            self.changes()
        self.assertEqual(refused.exception.code, 'unborn-index-qualified-file-changed')

    def test_competing_shared_entry_refuses(self):
        self.write('CHANGELOG.md', 'Journal concurrent\n')
        self.git('add', 'CHANGELOG.md')
        self.write('CHANGELOG.md', 'Journal qualifié\n')
        with self.assertRaises(Refused) as refused:
            self.changes()
        self.assertEqual(refused.exception.code, 'unborn-index-shared-entry-changed')

    def test_unqualified_private_entry_refuses(self):
        self.write('other.md', 'Index privé altéré\n')
        self.git('add', 'other.md', env=self.private_env)
        with self.assertRaises(Refused) as refused:
            self.changes()
        self.assertEqual(refused.exception.code, 'unborn-index-unqualified-entries')

    def test_concurrent_index_lock_is_preserved(self):
        lock = self.gitdir / 'index.lock'
        lock.write_text('propriétaire concurrent', encoding='utf-8')
        with self.assertRaises(FileExistsError):
            with recovery._lock_file(lock):
                self.fail('La réservation Git concurrente devait bloquer la reprise.')
        self.assertEqual(lock.read_text(), 'propriétaire concurrent')

    def snapshot_dependencies(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(recovery.c, 'working'))
        stack.enter_context(patch.object(recovery.c, 'revision', return_value='a' * 64))
        stack.enter_context(patch.object(recovery.c, 'no_pending', return_value=True))
        stack.enter_context(patch.object(recovery, '_stage', return_value={
            'attempt': 14, 'cab': {'reference': 'publication-stage-14', 'source_revision': 'a' * 64}}))
        deliveries = stack.enter_context(patch.object(recovery.GitDelivery.objects, 'filter'))
        deliveries.return_value.exists.return_value = False
        for model in (recovery.ProjectArtifactBuild, recovery.ProjectForgeArtifactPublication):
            artifacts = stack.enter_context(patch.object(model.objects, 'filter'))
            artifacts.return_value.exists.return_value = False
        effects = stack.enter_context(patch.object(recovery.GitSessionEffect.objects, 'filter'))
        effects.return_value.exists.return_value = False
        return effects

    def test_snapshot_refuses_private_index_altered_since_retention(self):
        self.snapshot_dependencies()
        self.write('extra.md', 'Autre contenu\n')
        self.git('add', 'extra.md', env=self.private_env)
        with self.assertRaises(Refused) as refused:
            recovery._snapshot(self.run, self.index, '0.0.1', self.head)
        self.assertEqual(refused.exception.code, 'unborn-index-keep-divergent')

    def test_snapshot_refuses_different_head(self):
        self.snapshot_dependencies()
        with self.assertRaises(Refused) as refused:
            recovery._snapshot(self.run, self.index, '0.0.1', 'a' * 40)
        self.assertEqual(refused.exception.code, 'unborn-index-first-head-divergent')

    def test_snapshot_refuses_unresolved_effect(self):
        effects = self.snapshot_dependencies()
        effects.return_value.exists.return_value = True
        with self.assertRaises(Refused) as refused:
            recovery._snapshot(self.run, self.index, '0.0.1', self.head)
        self.assertEqual(refused.exception.code, 'unborn-index-effects-protected')
        self.assertIn('UNKNOWN', effects.call_args.kwargs['state__in'])

    def test_application_refuses_stale_preview_and_reuses_completed_receipt(self):
        actor = SimpleNamespace(active=True, pk='system-admin', uid=0, role='admin')
        arguments = {'project_id': 'project', 'run_id': 'run', 'version': '0.0.1',
                     'expected_head': self.head, 'request_id': 'recovery', 'preview_sha256': 'b' * 64}
        self.index.effects = Mock()
        lookup = self.index.effects.filter.return_value.first
        lookup.return_value = None
        with (patch.object(recovery, 'git_guard', side_effect=nullcontext),
              patch.object(recovery.transaction, 'atomic', side_effect=nullcontext),
              patch.object(recovery.c, 'run_scope', return_value=SimpleNamespace(
                  change_record_id=1, coding_session_id='session')),
              patch.object(recovery.GitSessionIndex.objects, 'select_for_update') as indexes,
              patch.object(recovery, '_snapshot', return_value={'head': self.head}),
              patch.object(recovery, '_install') as install):
            indexes.return_value.filter.return_value.first.return_value = self.index
            with self.assertRaises(Refused) as refused:
                recovery.dispatch(actor, arguments, apply=True)
            self.assertEqual(refused.exception.code, 'unborn-index-preview-stale')
            lookup.return_value = SimpleNamespace(
                request_digest=recovery.c.digest(arguments), state='COMPLETED', receipt={'state': 'COMPLETED'})
            self.assertEqual(recovery.dispatch(actor, arguments, apply=True), lookup.return_value.receipt)
            install.assert_not_called()

    def test_apply_builds_candidate_for_the_cicdf_git_path(self):
        from cab_platform.core.models import GitSessionEffect, GitSessionIndex
        from cab_platform.session_delivery import preflight_commit, prepare_commit

        before = self.private.read_bytes()
        shared = (self.gitdir / 'index').read_bytes()
        token = self.private.stem
        proof = {'head': self.head, 'branch': 'refs/heads/main', 'version': '0.0.1',
                 'attempt': 14, 'publication': 'publication-stage-14', 'source_revision': 'a' * 64,
                 'private_sha256': hashlib.sha256(before).hexdigest(),
                 'keep_ref': self.index.keep_ref, 'keep_oid': self.index.keep_oid,
                 'base_ref': 'refs/cab/session-base/' + token, 'forges': {},
                 'changes': self.changes()}
        operation = SimpleNamespace(pk=6, receipt={}, state='RUNNING', save=Mock())
        with (patch.object(recovery.transaction, 'atomic', side_effect=nullcontext),
              patch.object(recovery.Run.objects, 'select_for_update') as runs,
              patch.object(GitSessionIndex.objects, 'select_for_update') as indexes,
              patch.object(GitSessionEffect.objects, 'create', return_value=operation),
              patch.object(recovery, '_snapshot', return_value=proof),
              patch.object(recovery.c, 'event')):
            runs.return_value.get.return_value = self.run
            indexes.return_value.get.return_value = self.index
            receipt = recovery._install(self.run, self.index, proof, 'repair', 'b' * 64)
        self.assertEqual(receipt['state'], 'COMPLETED')
        self.assertEqual((self.private_dir / receipt['backup']).read_bytes(), before)
        self.assertEqual((self.gitdir / 'index').read_bytes(), shared)
        self.assertEqual(self.git('rev-parse', receipt['retained_ref']), proof['keep_oid'])
        self.assertEqual(self.git('rev-parse', proof['base_ref']), self.head)
        self.assertNotIn(self.source, self.entries(env=self.private_env))
        self.assertNotIn('secret.env', self.entries(env=self.private_env))

        self.project.public_metadata = {'values': {'GIT_USER_NAME': 'CAB', 'GIT_USER_EMAIL': 'cab@example.invalid'}}
        with (patch.object(GitSessionEffect.objects, 'filter') as effects,
              patch.object(GitSessionIndex.objects, 'filter') as indexes,
              patch('cab_platform.session_delivery.require_delivery_runtime'),
              patch('cab_platform.package_versions.require_aligned')):
            effects.return_value.exclude.return_value.exists.return_value = False
            indexes.return_value.select_related.return_value.order_by.return_value = [self.index]
            plan = preflight_commit(self.project, self.index, '0.0.1', receipt['paths'], complete=True)
            delivery = prepare_commit(self.project, self.index, '0.0.1', receipt['paths'],
                                      full=plan['full'], separate_reports=True)
        self.assertEqual(set(delivery['paths']), {self.source, self.archive, 'README.md', 'CHANGELOG.md'})
        self.assertEqual(self.git('show', delivery['commit'] + ':CHANGELOG.md'), 'Journal qualifié')
        self.assertEqual(self.git('show', delivery['commit'] + ':' + self.archive), 'Proposition')
        self.assertNotIn(self.source, self.entries(ref=delivery['commit']))
        self.assertNotIn('secret.env', self.entries(ref=delivery['commit']))
        with TemporaryDirectory() as target:
            subprocess.run(['/usr/bin/git', 'init', '--bare', target], check=True, capture_output=True)
            self.git('push', '--atomic', target, delivery['commit'] + ':refs/heads/main',
                     delivery['tag'] + ':refs/tags/0.0.1')
            self.assertEqual(self.git('ls-remote', '--refs', target).splitlines(),
                             [delivery['commit'] + '\trefs/heads/main', delivery['tag'] + '\trefs/tags/0.0.1'])
        self.assertEqual((self.gitdir / 'index').read_bytes(), shared)
