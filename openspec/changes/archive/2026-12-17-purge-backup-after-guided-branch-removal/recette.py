"""Recette Git isolée de la suppression avec purge de la sauvegarde."""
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


class PurgeTest(previous['GuidedTest']):
    def test_confirmed_purge_only_removes_its_backup(self):
        checkout = self.checkout_in_cab(1)
        other = self.checkout_in_cab(2)
        (checkout / 'local').write_text('travail local', encoding='utf-8')
        (other / 'local').write_text('autre travail', encoding='utf-8')
        other_id = 'b' * 64
        other_plan = alignment.guided_preview(self.project, branch(2))
        other_backup = recovery.capture(self.project, other_plan, {}, self.env, other_id)
        inspected = alignment.guided_preview(self.project, branch(1))
        purge = recovery.purge

        def observe_purge(project, backup_id, proof):
            self.assertFalse(checkout.exists())
            self.assertNotIn(str(checkout), self.git('worktree', 'list', '--porcelain'))
            self.assertNotIn(branch(1), self.git('branch', '--format=%(refname:short)'))
            self.assertTrue(recovery.verify(project, backup_id, self.env)['verified'])
            self.restored = Path(recovery.verify(project, backup_id, self.env, restore=True)['worktree'])
            return purge(project, backup_id, proof)

        with patch.object(recovery, 'purge', side_effect=observe_purge):
            result = alignment.guided_apply(self.project, 'purge-ciblee', branch(1),
                                            inspected['digest'], 'REMOVE_PURGE')
        self.assertEqual(result['state'], 'COMPLETED', result)
        self.assertTrue(result['backup_purged'])
        directory = recovery.storage(self.project)
        self.assertFalse((directory / result['backup']['id']).exists())
        self.assertTrue(other.is_dir())
        self.assertEqual(recovery.verify(self.project, other_id, self.env), other_backup)
        self.assertEqual((self.restored / 'local').read_text(encoding='utf-8'), 'travail local')
        self.assertEqual(self.git('rev-parse', 'main'), self.base)
        with self.assertRaisesRegex(alignment.c.Refused, 'git-alignment-recovery-purge-selected'):
            alignment.guided_restore(self.project, 'purge-ciblee', branch(1))

    def test_partial_purge_resumes_without_repeating_retirement(self):
        checkout = self.checkout_in_cab(1)
        (checkout / 'local').write_text('à purger après retrait', encoding='utf-8')
        inspected = alignment.guided_preview(self.project, branch(1))
        directory = recovery.storage(self.project)
        rmtree = recovery.shutil.rmtree

        def interrupted(path, *args, **kwargs):
            if str(path).endswith('-purging'):
                (directory / path / 'index').unlink()
                raise PermissionError('interruption de recette')
            return rmtree(path, *args, **kwargs)

        with patch.object(recovery.shutil, 'rmtree', side_effect=interrupted):
            pending = alignment.guided_apply(self.project, 'purge-reprise', branch(1),
                                             inspected['digest'], 'REMOVE_PURGE')
        self.assertEqual(pending['state'], 'PURGE_PENDING', pending)
        self.assertFalse(checkout.exists())
        self.assertNotIn(str(checkout), self.git('worktree', 'list', '--porcelain'))
        self.assertNotIn(branch(1), self.git('branch', '--format=%(refname:short)'))
        backup_id = pending['backup']['id']
        temporary = directory / (backup_id + '-purging')
        self.assertTrue(temporary.is_dir())
        foreign = temporary / 'intrus'
        foreign.write_text('donnée non autorisée', encoding='utf-8')
        refused = alignment.guided_apply(self.project, 'purge-reprise', branch(1),
                                         inspected['digest'], 'REMOVE_PURGE')
        self.assertEqual(refused['state'], 'PURGE_PENDING', refused)
        self.assertEqual(refused['error'], 'git-alignment-recovery-purge-divergent')
        self.assertTrue(foreign.is_file())
        foreign.unlink()
        with patch.object(recovery, 'capture', side_effect=AssertionError('Sauvegarde déjà vérifiée')), \
             patch.object(alignment, '_guided_staging', side_effect=AssertionError('Retrait déjà vérifié')):
            result = alignment.guided_apply(self.project, 'purge-reprise', branch(1),
                                            inspected['digest'], 'REMOVE_PURGE')
        self.assertEqual(result['state'], 'COMPLETED', result)
        self.assertTrue(result['backup_purged'])
        self.assertEqual(result['backup'], pending['backup'])
        self.assertEqual(result['request_id'], pending['request_id'])
        self.assertFalse(temporary.exists())
        self.assertFalse((directory / backup_id).exists())
        self.assertEqual(alignment.guided_apply(self.project, 'purge-reprise', branch(1),
                                                inspected['digest'], 'REMOVE_PURGE'), result)

    def test_backup_failure_prevents_removal_and_purge(self):
        checkout = self.checkout_in_cab(1)
        inspected = alignment.guided_preview(self.project, branch(1))
        with patch.object(recovery, 'capture', side_effect=PermissionError('recette')), \
             patch.object(recovery, 'purge', side_effect=AssertionError('La sauvegarde manque')):
            result = alignment.guided_apply(self.project, 'purge-protegee', branch(1),
                                            inspected['digest'], 'REMOVE_PURGE')
        self.assertEqual(result['state'], 'PROTECTED', result)
        self.assertTrue(checkout.is_dir())
        self.assertIn(branch(1), self.git('branch', '--format=%(refname:short)'))


if __name__ == '__main__':
    unittest.main()
