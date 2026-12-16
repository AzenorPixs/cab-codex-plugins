"""Recette de la reprise versionnée avec préimage importée."""
import hashlib
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

root = Path.cwd()
sys.path.insert(0, str(root / 'src'))
history = root / 'openspec/changes/archive/2026-12-16-recover-postcommit-worktree-projection/qualification.py'
spec = importlib.util.spec_from_file_location('projection_recovery', history)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
legacy = previous.legacy

HistoricalAdmission = previous.HistoricalAdmission
HistoricalProofs = previous.HistoricalProofs
HistoricalGit = previous.HistoricalGit
ProjectionBoundary = previous.ProjectionBoundary
ConcurrentAdmission = previous.ConcurrentAdmission
WorktreeReports = previous.WorktreeReports


class ImportedPreimages(unittest.TestCase):
    def test_only_captured_preimage_from_verified_previous_commit_is_admitted(self):
        from cab_platform import branch_alignment as alignment, git_workspaces
        from cab_platform.core import models

        with tempfile.TemporaryDirectory(prefix='cab-cleanup-import-') as name:
            main = Path(name) / 'main'
            private = Path(name) / 'private'
            main.mkdir()

            def git(directory, *args):
                return subprocess.check_output(['/usr/bin/git', '-C', str(directory), *args],
                                               env=legacy.GIT_ENV, stderr=subprocess.PIPE).decode().strip()

            git(main, 'init', '--template=', '-b', 'main')
            git(main, 'config', 'user.name', 'CAB')
            git(main, 'config', 'user.email', 'cab@recette.invalid')
            (main / 'BUILD.md').write_text('préimage préexistante\\n')
            (main / 'app.py').write_text('v1\\n')
            git(main, 'add', '.')
            git(main, 'commit', '-m', 'Base')
            base = git(main, 'rev-parse', 'HEAD')
            (main / 'BUILD.md').write_text('projection attestée\\n')
            git(main, 'add', '.')
            git(main, 'commit', '-m', 'Projection')
            projected = git(main, 'rev-parse', 'HEAD')
            git(main, 'worktree', 'add', '-b', 'cab/change/fixture', str(private))
            (main / 'app.py').write_text('v2\\n')
            git(main, 'add', '.')
            git(main, 'commit', '-m', 'Candidat')
            integrated = git(main, 'rev-parse', 'HEAD')
            (private / 'app.py').write_text('v2\\n')
            imported = private / 'BUILD.md'
            imported.write_text('préimage préexistante\\n')
            project = SimpleNamespace(root=str(main), owner_uid=os.getuid())
            source = SimpleNamespace(root=str(private), owner_uid=os.getuid())
            run = SimpleNamespace(project=project, configuration={'git_worktree': {
                'branch': 'cab/change/fixture', 'base': projected, 'initial_files': {
                    'BUILD.md': {'sha256': hashlib.sha256(imported.read_bytes()).hexdigest(),
                                 'mode': imported.stat().st_mode & 0o777},
                },
            }})
            old = SimpleNamespace(plan={'workspace_projection': {'parent': base, 'paths': ['BUILD.md']},
                                       'forges': [{'name': 'FORGEJO'}]}, steps=SimpleNamespace(all=lambda: [
                                           SimpleNamespace(key='verify:FORGEJO', state='COMPLETED',
                                                           receipt={'verified': True}),
                                       ]))
            delivery = SimpleNamespace(pk=2, project=project, run=run, commit_oid=integrated, plan={'git': {}})
            with (
                patch.object(models.GitDelivery.objects, 'filter') as rows,
                patch.object(git_workspaces, 'source_project', return_value=source),
            ):
                rows.return_value.exclude.return_value.order_by.return_value.first.return_value = old
                self.assertEqual(list(alignment.imported_preimages(delivery, projected, {}, legacy.GIT_ENV)),
                                 ['BUILD.md'])
                imported.write_text('édition locale\\n')
                self.assertEqual(alignment.imported_preimages(delivery, projected, {}, legacy.GIT_ENV), {})
                with self.assertRaisesRegex(legacy.commands.Refused, 'git-alignment-worktree-local-content'):
                    alignment._clean_checkout(run, str(private), {}, legacy.GIT_ENV, projected, integrated,
                                              delivery=delivery)
                self.assertEqual(imported.read_text(), 'édition locale\\n')
                imported.write_text('préimage préexistante\\n')
                alignment._clean_checkout(run, str(private), {}, legacy.GIT_ENV, projected, integrated,
                                          delivery=delivery)
            self.assertEqual(git(private, 'rev-parse', 'HEAD'), integrated)
            self.assertEqual(git(private, 'status', '--porcelain'), '')


if __name__ == '__main__':
    legacy.main()
