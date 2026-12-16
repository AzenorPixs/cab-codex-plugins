"""Recette de l’alignement sur un dépôt Git jetable."""
from contextlib import ExitStack, nullcontext
from pathlib import Path
from types import SimpleNamespace
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

source = next(path for path in Path(__file__).resolve().parents
              if (path / 'src/cab_platform/branch_alignment.py').is_file())
sys.dont_write_bytecode = True
sys.path[:0] = [str(source / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale')
django.setup()

from cab_platform import branch_alignment as alignment


def branch(number):
    return 'cab/change/' + format(number, '032x')


class Recette(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.directory = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.root = self.directory / 'depot'
        self.root.mkdir()
        self.project = SimpleNamespace(root=str(self.root), public_metadata={'values': {'LOCAL_DEFAULT_BRANCH': 'main'}})
        self.env = {'PATH': '/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM': '1',
                    'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_OPTIONAL_LOCKS': '0', 'LANG': 'C'}
        self.git('init', '--template=', '-b', 'main')
        self.git('config', 'user.name', 'CAB')
        self.git('config', 'user.email', 'cab@recette.invalid')
        (self.root / 'source').write_text('base', encoding='utf-8')
        self.git('add', 'source')
        self.git('commit', '-m', 'Base')
        self.base = self.git('rev-parse', 'HEAD')
        self.runs = []
        self.receipts = {}
        self.delivery = None
        stack.enter_context(patch.object(alignment, 'context', return_value=({}, self.env)))
        stack.enter_context(patch.object(alignment, 'git_guard', side_effect=nullcontext))
        stack.enter_context(patch.object(alignment.transaction, 'atomic', side_effect=nullcontext))
        stack.enter_context(patch.object(alignment, '_owners', side_effect=self.owners))
        stack.enter_context(patch.object(alignment, '_archived', return_value=True))
        stack.enter_context(patch.object(alignment, '_shared_workspace', return_value=False))
        stack.enter_context(patch.object(alignment.c, 'no_pending', return_value=True))
        stack.enter_context(patch.object(alignment.Run.objects, 'select_for_update',
                                         return_value=SimpleNamespace(get=self.find_run)))
        stack.enter_context(patch.object(alignment.Event.objects, 'create', side_effect=self.event))
        stack.enter_context(patch.object(alignment, 'status', side_effect=self.status))
        stack.enter_context(patch.object(alignment, '_delivery_proof', side_effect=lambda *args: self.delivery))
        stack.enter_context(patch('cab_platform.git_workspaces.source_project', side_effect=self.checkout))

    def git(self, *args, cwd=None):
        return subprocess.check_output(['/usr/bin/git', '-C', str(cwd or self.root), *args],
                                       env=self.env, stderr=subprocess.PIPE).decode().strip()

    def status(self, project, request):
        return self.receipts.get(request, {'state': 'PENDING'})

    def event(self, *, project, kind, data):
        import copy
        self.receipts[data['request_id']] = copy.deepcopy(data)
        return SimpleNamespace(data=data)

    def checkout(self, run):
        return SimpleNamespace(root=run.configuration['git_worktree']['root'])

    def find_run(self, *, pk):
        return next(run for run in self.runs if run.pk == pk)

    def owners(self, project):
        by_ref, by_root = {}, {}
        for run in self.runs:
            workspace = run.configuration['git_worktree']
            if workspace['state'] == 'RETIRED':
                continue
            by_ref['refs/heads/' + workspace['branch']] = [run]
            by_root[workspace['root']] = [run]
        return by_ref, by_root

    def worktree(self, number, state='CLOSED', suspension=''):
        root = self.directory / f'worktree-{number}'
        self.git('worktree', 'add', '-b', branch(number), str(root), self.base)
        run = SimpleNamespace(pk=number, project=self.project, change=f'change-{number}', state=state,
                              suspension=suspension, refresh_from_db=lambda **kwargs: None,
                              save=lambda **kwargs: None, configuration={'git_worktree': {
                                  'state': 'PREPARED', 'branch': branch(number), 'root': str(root),
                                  'target': 'refs/heads/main',
                              }})
        self.runs.append(run)
        return root

    def test_convergence_and_exact_orphan_decision(self):
        retired = self.worktree(1)
        self.git('branch', branch(2))
        preview = alignment.preview(self.project)
        self.assertEqual(preview['worktree_count'], 1)
        self.assertTrue(retired.is_dir())
        result = alignment.align(self.project, 'recette')
        self.assertEqual(result['state'], 'WARNING')
        self.assertFalse(retired.exists())
        self.assertEqual(result['inventory'][0]['action'], 'RETIRE_MERGED_REF')
        with self.assertRaisesRegex(alignment.c.Refused, 'git-alignment-decision-stale'):
            alignment.align(self.project, 'recette', resume=1, retire_branch=branch(2),
                            expected_commit='0' * 40)
        result = alignment.align(self.project, 'recette', resume=1, retire_branch=branch(2),
                                 expected_commit=self.base)
        self.assertTrue(result['converged'])
        self.assertEqual(result['worktree_count'], 0)
        self.assertEqual(self.git('branch', '--format=%(refname:short)'), 'main')
        self.assertEqual(alignment.align(self.project, 'recette', resume=1), result)

    def test_protect_open_paused_active_and_preserve_untracked(self):
        active = self.worktree(1, 'WORKING')
        paused = self.worktree(2, 'BLOCKED', 'PAUSE')
        opened = self.worktree(3)
        (self.root / 'openspec' / 'changes' / 'change-3').mkdir(parents=True)
        dirty = self.worktree(4)
        local = dirty / 'local'
        local.write_text('à préserver', encoding='utf-8')
        result = alignment.align(self.project, 'protection')
        self.assertEqual(result['remaining'], 1)
        self.assertEqual(local.read_text(encoding='utf-8'), 'à préserver')
        self.assertTrue(all(path.is_dir() for path in (active, paused, opened)))
        local.rename(self.directory / 'local')
        result = alignment.align(self.project, 'protection', resume=1)
        self.assertTrue(result['converged'])
        self.assertEqual(result['worktree_count'], 3)
        self.assertFalse(dirty.exists())

    def test_divergence_and_detached_tree_are_inventoried(self):
        diverged = self.worktree(1)
        (diverged / 'local').write_text('branche', encoding='utf-8')
        self.git('add', 'local', cwd=diverged)
        self.git('commit', '-m', 'Divergence', cwd=diverged)
        self.git('commit', '--allow-empty', '-m', 'Avance principale')
        checkout = self.directory / 'détaché'
        self.git('worktree', 'add', '--detach', str(checkout), 'HEAD')
        result = alignment.align(self.project, 'divergence')
        self.assertFalse(result['converged'])
        self.assertEqual(result['remaining'], 2)
        self.assertEqual({item['relation'] for item in result['inventory']}, {'DIVERGENT', 'WORKTREE'})
        self.assertTrue(diverged.is_dir() and checkout.is_dir())

    def test_delivery_proof_reused_to_reconcile_reports(self):
        checkout = self.worktree(1)
        report = self.root / 'rapport'
        report.write_text('rapport de livraison', encoding='utf-8')
        self.git('add', 'rapport')
        self.git('commit', '-m', 'Rapport livré')
        self.delivery = SimpleNamespace(commit_oid=self.git('rev-parse', 'HEAD'))
        self.git('read-tree', self.delivery.commit_oid, cwd=checkout)
        with patch.object(alignment, 'integrated_report_paths', return_value=['rapport']) as proof:
            result = alignment.align(self.project, 'preuve')
        self.assertTrue(result['converged'])
        self.assertFalse(checkout.exists())
        self.assertEqual(proof.call_args.args[0], self.delivery)


if __name__ == '__main__':
    unittest.main()
