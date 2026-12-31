"""Qualifie le transfert dans PostgreSQL et des worktrees Git isolés."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import runpy
import unittest

archive = Path(__file__).resolve().parents[1]
if archive.name != 'archive':
    archive /= 'archive'
fixture = runpy.run_path(str(archive / '2026-12-22-remove-superseded-preflight-runs' / 'verify-replacement.py'))

from django.db import close_old_connections
from cab_platform import git_workspaces
from cab_platform.core.models import Event, Operation

ReplacementTests = fixture['ReplacementTests']
replacement = fixture['replacement']
Refused = fixture['commands'].Refused


class WorktreeTransferTests(ReplacementTests):
    def private_worktree(self, run):
        from cab_platform.core.session_git_cleanup import preview

        project = run.project
        self.git(project, 'init', '-b', 'main')
        self.git(project, '-c', 'user.name=CAB Fixture', '-c', 'user.email=cab@example.test',
                 'commit', '--allow-empty', '-m', 'Fixture')
        self.git(project, 'branch', 'shared-fixture')
        tip = self.git(project, 'rev-parse', 'HEAD').stdout.strip()
        leaf = sha256(project.pk.encode()).hexdigest()[:32]
        branch = 'cab/change/' + leaf
        root = Path(project.root) / '.git' / 'cab-change-worktrees' / leaf
        root.parent.mkdir()
        self.git(project, 'worktree', 'add', '-b', branch, str(root))
        info = root.stat()
        run.configuration = {**run.configuration, 'git_worktree': {
            'state': 'PREPARED', 'root': str(root), 'branch': branch, 'target': 'refs/heads/main',
            'base': tip, 'identity': {'device': info.st_dev, 'inode': info.st_ino},
        }}
        run.save(update_fields=['configuration'])
        proof = preview(run)
        self.assertEqual(proof['state'], 'eligible', proof.get('reason'))
        return branch, root, tip

    def cancelled_pair(self, label, *, ted=True):
        old, new = self.pair(label, ted=ted)
        branch, root, tip = self.private_worktree(old)
        new.mandate = {'paths': ['README.md'], 'mandates': ['CAB', 'GIT']}
        new.save(update_fields=['mandate'])
        if ted:
            old.mandate = {'mandates': ['CAB', 'TED', 'GIT']}
            old.save(update_fields=['mandate'])
        proof = replacement.cancelled(old, new, old.actor, 'replace-' + label, preflight=True)
        return old, new, branch, root, tip, proof

    def prepare(self, new):
        return git_workspaces.prepare(new.actor, {'run_id': new.run_id, 'project_id': new.project_id})

    def test_ted_transfer_is_idempotent_under_concurrent_preparations(self):
        old, new, branch, root, tip, proof = self.cancelled_pair('ted-transfer')

        def prepare(_):
            try:
                return self.prepare(new)
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            receipts = list(pool.map(prepare, range(2)))
        self.assertEqual(receipts[0], receipts[1])
        self.assertEqual(receipts[0]['root'], str(root))
        self.assertEqual(receipts[0]['branch'], branch)
        self.assertEqual(receipts[0]['base'], tip)
        self.assertEqual(receipts[0]['run_id'], new.run_id)
        old.refresh_from_db()
        self.assertEqual(old.state, replacement.CANCELLED)
        self.assertEqual(old.configuration['git_worktree']['state'], 'TRANSFERRED')
        self.assertEqual(old.configuration['replacement'], proof)
        self.assertEqual(Event.objects.filter(run=new, kind='git-worktree-adopted').count(), 1)
        self.assertEqual(self.git(new.project, 'rev-parse', branch).stdout.strip(), tip)

    def test_ordinary_transfer_uses_the_same_worktree(self):
        old, new, branch, root, tip, _ = self.cancelled_pair('direct-transfer', ted=False)
        self.assertEqual(self.prepare(new)['root'], str(root))
        self.assertEqual(self.prepare(new)['branch'], branch)
        old.refresh_from_db()
        self.assertEqual(old.configuration['git_worktree']['destination_run'], new.run_id)
        self.assertEqual(self.git(new.project, 'rev-parse', branch).stdout.strip(), tip)

    def test_dirty_worktree_is_protected_after_cancellation(self):
        old, new, _, root, _, _ = self.cancelled_pair('dirty-transfer')
        (root / 'untracked').write_text('travail concurrent', encoding='utf-8')
        with self.assertRaisesRegex(Refused, 'run-replacement-preflight-worktree-protected'):
            self.prepare(new)
        self.assertEqual((root / 'untracked').read_text(encoding='utf-8'), 'travail concurrent')
        self.assert_still_owned(old, new)

    def test_missing_cancellation_event_prevents_transfer(self):
        old, new, _, _, _, _ = self.cancelled_pair('divergent-transfer')
        Event.objects.filter(run=old, kind='run-cancelled-before-start').delete()
        with self.assertRaisesRegex(Refused, 'run-replacement-proof-divergent'):
            self.prepare(new)
        self.assert_still_owned(old, new)

    def test_unknown_effect_prevents_transfer(self):
        old, new, _, _, _, _ = self.cancelled_pair('unknown-transfer')
        Operation.objects.create(run=old, request_id='unknown-transfer', state='UNKNOWN', dispatched=True)
        with self.assertRaisesRegex(Refused, 'closure-effects-protected'):
            self.prepare(new)
        self.assert_still_owned(old, new)

    def assert_still_owned(self, old, new):
        old.refresh_from_db()
        new.refresh_from_db()
        self.assertEqual(old.configuration['git_worktree']['state'], 'PREPARED')
        self.assertNotIn('git_worktree', new.configuration)


if __name__ == '__main__':
    with fixture['connection'].schema_editor() as editor:
        for model in fixture['apps'].get_models():
            if model._meta.managed and not model._meta.proxy:
                editor.create_model(model)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(WorktreeTransferTests)
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
