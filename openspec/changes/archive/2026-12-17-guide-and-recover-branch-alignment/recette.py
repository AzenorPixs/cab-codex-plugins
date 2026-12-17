"""Recette Git isolée du retrait et de la restauration guidés."""
import runpy
from subprocess import CompletedProcess
import unittest
from pathlib import Path
from unittest.mock import patch

root = next(path for path in Path(__file__).resolve().parents
            if (path / 'src/cab_platform/branch_alignment.py').is_file())
fixture = root / 'openspec' / 'changes' / 'archive' / '2026-12-16-converge-cab-session-worktrees' / 'recette.py'
previous = runpy.run_path(str(fixture))
branch = previous['branch']
alignment = previous['alignment']
from cab_platform import branch_alignment_recovery as recovery


class GuidedTest(previous['Recette']):
    def setUp(self):
        super().setUp()
        self.project.pk = 'recette'
        self.project.owner_uid = __import__('os').getuid()
        self.project.owner_gid = __import__('os').getgid()
        self.saved = {}
        for mock in (
            patch.object(recovery, 'STATE', self.directory / 'private'),
            patch.object(alignment.Event.objects, 'filter'),
            patch.object(alignment, 'guided_status', side_effect=lambda project, request: [
                row for (key, _branch), row in self.saved.items() if key == request
            ]),
            patch.object(alignment, '_guided_evidence', side_effect=self.checkpoint),
            patch.object(alignment.Run.objects, 'get', side_effect=lambda pk, project: self.find_run(pk=pk)),
            patch.object(alignment.Run.objects, 'filter'),
        ):
            active = mock.start()
            self.addCleanup(mock.stop)
            if mock.attribute == 'filter':
                active.return_value.exclude.return_value.exists.return_value = False
                active.return_value.order_by.return_value.first.return_value = None

    def checkpoint(self, project, request, plan, **fields):
        row = {'request_id': request, 'branch': plan['branch'], 'plan': plan, **fields}
        self.saved[request, plan['branch']] = row
        return row

    def checkout_in_cab(self, number, state='CLOSED'):
        source = self.worktree(number, state)
        target = self.root / '.git' / 'cab-change-worktrees' / format(number, '032x')
        target.parent.mkdir(exist_ok=True)
        self.git('worktree', 'move', str(source), str(target))
        self.runs[-1].configuration['git_worktree']['root'] = str(target)
        return target

    def test_remove_preserves_commits_index_and_local_files(self):
        checkout = self.checkout_in_cab(1)
        (checkout / 'branche').write_text('commit exclusif', encoding='utf-8')
        self.git('add', 'branche', cwd=checkout)
        self.git('commit', '-m', 'Commit privé', cwd=checkout)
        tip = self.git('rev-parse', 'HEAD', cwd=checkout)
        (checkout / 'source').write_text('index local', encoding='utf-8')
        self.git('add', 'source', cwd=checkout)
        (checkout / 'source').write_text('modification non indexée', encoding='utf-8')
        (checkout / 'local').write_text('non suivi', encoding='utf-8')
        (checkout / 'local').chmod(0o751)
        (checkout / 'lien').symlink_to('local')
        plan = alignment.guided_preview(self.project, branch(1))
        self.assertEqual(plan['commits'], 1)
        self.assertIn('branche', {entry['path'] for entry in plan['branch_files']})
        receipt = alignment.guided_apply(self.project, 'sauver', branch(1), plan['digest'], 'REMOVE')
        self.assertEqual(receipt['state'], 'COMPLETED', receipt)
        self.assertEqual(self.git('rev-parse', 'main'), self.base)
        self.assertFalse(checkout.exists())
        self.assertEqual(self.git('branch', '--format=%(refname:short)'), 'main')
        self.assertNotIn(str(checkout), self.git('worktree', 'list', '--porcelain'))
        restored = Path(alignment.guided_restore(self.project, 'sauver', branch(1))['worktree'])
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=restored), tip)
        self.assertEqual(self.git('show', ':source', cwd=restored), 'index local')
        self.assertEqual((restored / 'source').read_text(encoding='utf-8'), 'modification non indexée')
        self.assertEqual((restored / 'local').stat().st_mode & 0o777, 0o751)
        self.assertEqual((restored / 'lien').readlink(), Path('local'))
        self.assertEqual(alignment.guided_apply(self.project, 'sauver', branch(1), plan['digest'], 'REMOVE'), receipt)

    def test_divergence_merge_preview_and_retirement(self):
        checkout = self.checkout_in_cab(1)
        (checkout / 'branche').write_text('branche', encoding='utf-8')
        self.git('add', 'branche', cwd=checkout)
        self.git('commit', '-m', 'Branche', cwd=checkout)
        self.git('commit', '--allow-empty', '-m', 'Avance principale')
        plan = alignment.guided_preview(self.project, branch(1))
        self.assertIn('branche', {entry['path'] for entry in plan['merge_files']})
        receipt = alignment.guided_apply(self.project, 'fusion', branch(1), plan['digest'], 'MERGE_REMOVE')
        self.assertEqual(receipt['state'], 'COMPLETED', receipt)
        self.assertEqual((self.root / 'branche').read_text(encoding='utf-8'), 'branche')
        self.assertFalse(checkout.exists())

    def test_stale_and_protected(self):
        checkout = self.checkout_in_cab(1)
        plan = alignment.guided_preview(self.project, branch(1))
        (checkout / 'local').write_text('nouveau fichier', encoding='utf-8')
        with self.assertRaisesRegex(alignment.c.Refused, 'git-alignment-guided-stale'):
            alignment.guided_apply(self.project, 'stale', branch(1), plan['digest'], 'REMOVE')
        self.assertTrue(checkout.exists())
        self.runs[-1].state = 'WORKING'
        with self.assertRaisesRegex(alignment.c.Refused, 'git-alignment-guided-protected'):
            alignment.guided_preview(self.project, branch(1))

    def test_conflict_prevents_fusion_and_leaves_existing_directory(self):
        checkout = self.checkout_in_cab(1)
        (checkout / 'source').write_text('branche\\n', encoding='utf-8')
        self.git('commit', '-am', 'Divergence privée', cwd=checkout)
        (self.root / 'source').write_text('principale différente\\n', encoding='utf-8')
        self.git('commit', '-am', 'Divergence principale')
        plan = alignment.guided_preview(self.project, branch(1))
        self.assertIsNone(plan['merge_tree'])
        with self.assertRaisesRegex(alignment.c.Refused, 'git-alignment-guided-merge-conflict'):
            alignment.guided_apply(self.project, 'conflit', branch(1), plan['digest'], 'MERGE_REMOVE')
        self.assertTrue(checkout.exists())

    def test_interruption_after_move_recovers_same_receipt(self):
        from cab_platform import session_delivery

        checkout = self.checkout_in_cab(1)
        (checkout / 'local').write_text('intact', encoding='utf-8')
        plan = alignment.guided_preview(self.project, branch(1))
        git = session_delivery._git

        def interrupted(project, options, env, *args, **kwargs):
            if args[:3] == ('worktree', 'remove', '--force'):
                return CompletedProcess(args, 1, b'', b'')
            return git(project, options, env, *args, **kwargs)

        with patch.object(session_delivery, '_git', side_effect=interrupted):
            pending = alignment.guided_apply(self.project, 'interrompu', branch(1), plan['digest'], 'REMOVE')
        self.assertEqual(pending['state'], 'PROTECTED', pending)
        self.assertEqual((Path(pending['staging']) / 'local').read_text(encoding='utf-8'), 'intact')
        final = alignment.guided_apply(self.project, 'interrompu', branch(1), plan['digest'], 'REMOVE')
        self.assertEqual(final['state'], 'COMPLETED', final)
        self.assertEqual(final['backup'], pending['backup'])
        self.assertFalse(checkout.exists())
        self.assertFalse(Path(pending['staging']).exists())

    def test_backup_failure_and_retry(self):
        checkout = self.checkout_in_cab(1)
        plan = alignment.guided_preview(self.project, branch(1))
        with patch.object(recovery, '_reconstruct', side_effect=alignment.c.Refused('recette-restauration-refusée')):
            failed = alignment.guided_apply(self.project, 'reprise', branch(1), plan['digest'], 'REMOVE')
        self.assertEqual(failed['state'], 'PROTECTED')
        self.assertTrue(checkout.exists())
        result = alignment.guided_apply(self.project, 'reprise', branch(1), plan['digest'], 'REMOVE')
        self.assertEqual(result['state'], 'COMPLETED', result)
        self.assertFalse(checkout.exists())


if __name__ == '__main__':
    unittest.main()
