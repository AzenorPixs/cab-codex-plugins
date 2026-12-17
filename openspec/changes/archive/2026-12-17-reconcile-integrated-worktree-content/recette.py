"""Recette Git isolée des preuves et décisions par worktree."""
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch
from types import SimpleNamespace

root = next(path for path in Path(__file__).resolve().parents
            if (path / 'src/cab_platform/branch_alignment.py').is_file())
fixture = root / 'openspec' / 'changes' / 'archive' / '2026-12-16-converge-cab-session-worktrees' / 'recette.py'
previous = runpy.run_path(str(fixture))
branch = previous['branch']
alignment = previous['alignment']


class DecisionsTest(previous['Recette']):
    def add_report(self):
        (self.root / 'rapport').write_text('rapport publié', encoding='utf-8')
        self.git('add', 'rapport')
        self.git('commit', '-m', 'Rapport livré')
        self.delivery = SimpleNamespace(commit_oid=self.git('rev-parse', 'HEAD'))

    def test_mixed_worktree_explains_only_residual_content(self):
        checkout = self.worktree(1)
        self.add_report()
        self.git('read-tree', self.delivery.commit_oid, cwd=checkout)
        local = checkout / 'local'
        local.write_text('travail inédit', encoding='utf-8')
        with patch.object(alignment, 'integrated_report_paths', return_value=['rapport']), \
             patch.object(alignment, 'imported_preimages', return_value={}):
            result = alignment.align(self.project, 'mixte')
            entry = result['inventory'][0]
            self.assertEqual([item['path'] for item in entry['files']], ['local'])
            self.assertEqual(entry['attested_count'], 1)
            self.assertTrue(checkout.exists())
            recovery = self.directory / 'sauvegarde'
            local.rename(recovery)
            final = alignment.align(self.project, 'mixte', resume=1)
        self.assertTrue(final['converged'])
        self.assertFalse(checkout.exists())
        restored = self.directory / 'restaure'
        restored.write_bytes(recovery.read_bytes())
        self.assertEqual(restored.read_text(encoding='utf-8'), 'travail inédit')

    def test_group_revalidates_each_selected_worktree(self):
        first, second = self.worktree(1), self.worktree(2)
        (first / 'local').write_text('premier', encoding='utf-8')
        (second / 'local').write_text('second', encoding='utf-8')
        receipt = alignment.align(self.project, 'groupe')
        choices = {item['branch']:item['decision_digest'] for item in receipt['inventory']}
        (second / 'local').write_text('nouvelle révision', encoding='utf-8')
        result = alignment.align(self.project, 'groupe', resume=1, defer=choices)
        entries = {item['branch']:item for item in result['inventory']}
        self.assertEqual(entries[branch(1)]['decision'], 'DEFERRED')
        self.assertEqual(entries[branch(2)]['decision'], 'STALE')
        self.assertEqual((second / 'local').read_text(encoding='utf-8'), 'nouvelle révision')
        self.assertEqual(alignment.align(self.project, 'groupe', resume=1, defer=choices), result)

    def test_index_inedit_indique_et_conserve(self):
        checkout = self.worktree(1)
        self.add_report()
        (checkout / 'source').write_text('index local inédit', encoding='utf-8')
        self.git('add', 'source', cwd=checkout)
        with patch.object(alignment, 'integrated_report_paths', return_value=['rapport']), \
             patch.object(alignment, 'imported_preimages', return_value={}):
            result = alignment.align(self.project, 'index-local')
        file = next(item for item in result['inventory'][0]['files'] if item['path'] == 'source')
        self.assertEqual(file['reason'], 'index-local')
        self.assertEqual(self.git('show', ':source', cwd=checkout), 'index local inédit')


if __name__ == '__main__':
    unittest.main()
