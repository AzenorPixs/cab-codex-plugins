"""Recette Git isolée du groupe implicite et de la reprise du retrait."""
import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

root = next(path for path in Path(__file__).resolve().parents
            if (path / 'src/cab_platform/branch_alignment.py').is_file())
fixture = root / 'openspec' / 'changes' / 'archive' / '2026-12-17-guide-and-recover-branch-alignment' / 'recette.py'
previous = runpy.run_path(str(fixture))
branch = previous['branch']
alignment = previous['alignment']
recovery = previous['recovery']

from cab_platform import git_commit_remove


class RetirementTest(previous['GuidedTest']):
    def remember_backup(self, checkout, request, options):
        plan = alignment.guided_preview(self.project, branch(1))
        applied = {key: plan[key] for key in ('branch', 'target', 'tip', 'primary', 'checkout',
                                               'owner', 'fingerprint', 'merge_tree')}
        self.assertEqual(applied['checkout'], str(checkout))
        backup = recovery.capture(self.project, applied, options, self.env,
                                  alignment.c.digest([request, plan['digest']]))
        self.checkpoint(self.project, request, applied, state='BACKED_UP', backup=backup,
                        choice='REMOVE', digest=plan['digest'])
        return plan, backup

    def test_receipt_with_verified_backup_and_no_explicit_group(self):
        checkout = self.checkout_in_cab(1)
        local_file = checkout / 'local'
        local_file.write_text('octets du worktree', encoding='utf-8')
        self.project.creation_state = 'READY'
        self.project.owner_gid = None
        # Résoudre l’identité comme le service, sans donner de privilèges au banc.
        with patch.object(git_commit_remove, 'probe', return_value=1), \
             patch.object(git_commit_remove.os, 'geteuid', return_value=0):
            resolved, _ = git_commit_remove.context(self.project)
        options = {name: resolved[name] for name in ('user', 'group')}
        self.assertIsInstance(options['group'], int)
        with patch.object(alignment, 'context', return_value=(options, self.env)):
            plan, backup = self.remember_backup(checkout, 'groupe-implicite', options)
            self.git('commit', '--allow-empty', '-m', 'Livraison après la sauvegarde')
            advanced = self.git('rev-parse', 'main')
            with patch.object(recovery, 'capture', side_effect=AssertionError('Sauvegarde déjà vérifiée')), \
                 patch.object(alignment.os, 'chown', wraps=os.chown) as owner:
                final = alignment.guided_apply(self.project, 'groupe-implicite', branch(1), plan['digest'], 'REMOVE')
            self.assertEqual(final['state'], 'COMPLETED', final)
            owner.assert_called_once()
            self.assertEqual(owner.call_args.args[1:], (options['user'], options['group']))
            self.assertEqual(final['backup'], backup)
            self.assertFalse(checkout.exists())
            self.assertNotIn(str(checkout), self.git('worktree', 'list', '--porcelain'))
            self.assertEqual(self.git('branch', '--format=%(refname:short)'), 'main')
            self.assertEqual(self.git('rev-parse', 'main'), advanced)
            restored = Path(alignment.guided_restore(self.project, 'groupe-implicite', branch(1))['worktree'])
            self.assertEqual((restored / 'local').read_text(encoding='utf-8'), 'octets du worktree')

    def test_staging_failure_leaves_backup_and_original_directory(self):
        checkout = self.checkout_in_cab(1)
        options = {'user': os.getuid(), 'group': os.getgid()}
        with patch.object(alignment, 'context', return_value=(options, self.env)):
            plan, backup = self.remember_backup(checkout, 'dossier-refuse', options)
            with patch.object(alignment.os, 'chown', side_effect=PermissionError('recette')):
                final = alignment.guided_apply(self.project, 'dossier-refuse', branch(1), plan['digest'], 'REMOVE')
        self.assertEqual(final['state'], 'PROTECTED', final)
        self.assertEqual(final['backup'], backup)
        self.assertTrue(checkout.is_dir())
        self.assertEqual(list(checkout.parent.glob('.cab-removal-*')), [])

    def test_rewritten_primary_keeps_the_worktree_and_the_backup(self):
        checkout = self.checkout_in_cab(1)
        plan, backup = self.remember_backup(checkout, 'principale-reecrite', {})
        tree = self.git('rev-parse', 'main^{tree}')
        rewritten = self.git('commit-tree', tree, '-m', 'Historique sans lien')
        self.git('update-ref', 'refs/heads/main', rewritten, self.base)
        final = alignment.guided_apply(self.project, 'principale-reecrite', branch(1), plan['digest'], 'REMOVE')
        self.assertEqual(final['state'], 'PROTECTED', final)
        self.assertEqual(final['error'], 'git-alignment-guided-stale')
        self.assertEqual(final['backup'], backup)
        self.assertTrue(checkout.is_dir())
        self.assertEqual(self.git('rev-parse', 'main'), rewritten)


if __name__ == '__main__':
    unittest.main()
