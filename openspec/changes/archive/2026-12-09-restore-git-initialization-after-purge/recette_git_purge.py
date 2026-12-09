"""Recette du changement d’état après purge d’un dépôt Git local."""

from contextlib import nullcontext
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


SOURCE_ROOT = next(parent for parent in Path(__file__).resolve().parents
                   if (parent / 'src' / 'cab_platform' / 'project_git.py').is_file())
deployment = os.environ.get('CAB_TEST_DEPLOYMENT')
runtime = Path(deployment) / 'python' if deployment else SOURCE_ROOT / 'src'
sys.dont_write_bytecode = True
sys.path[:0] = [str(runtime), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale')
django.setup()

from cab_platform import project_git
from cab_platform.core.commands import Refused
from cab_platform.core.models import GitProject, ProjectMetadataProjection


class GitPurgeTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.git = self.root / '.git'
        self.project = SimpleNamespace(
            pk='recette', root=str(self.root), owner_uid=os.getuid(),
            owner_gid=os.getgid(), creation_state='READY',
        )

    def init_git(self):
        subprocess.run(
            ['/usr/bin/git', 'init', '--template=', str(self.root)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            env={'PATH': '/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM': '1',
                 'GIT_CONFIG_GLOBAL': '/dev/null'},
        )

    def purge(self):
        for entry in self.git.iterdir():
            if entry.is_dir():
                shutil.rmtree(entry)
            else:
                entry.unlink()

    def test_sonde_apres_purge(self):
        self.assertEqual(project_git.probe(self.project), 0)
        self.init_git()
        self.assertEqual(project_git.probe(self.project), 1)
        self.purge()
        self.assertEqual(project_git.probe(self.project), 0)

    def test_depots_invalides_proteges(self):
        self.git.mkdir()
        marker = self.git / '.entree'
        marker.touch()
        self.assertIsNone(project_git.probe(self.project))
        with (
            patch.object(project_git.transaction, 'atomic', return_value=nullcontext()),
            patch.object(project_git.Project.objects, 'select_for_update') as locked,
        ):
            locked.return_value.get.return_value = self.project
            with self.assertRaises(Refused):
                project_git.initialize(self.project.pk)
        self.assertEqual(list(self.git.iterdir()), [marker])

    def test_sonde_refuse_un_lien(self):
        other = self.root / 'autre'
        other.mkdir()
        self.git.symlink_to(other, target_is_directory=True)
        self.assertIsNone(project_git.probe(self.project))

    @unittest.skipIf(os.geteuid() == 0, 'Ce contrôle exige un propriétaire sans privilège root')
    def test_sonde_refuse_un_dossier_illisible(self):
        self.git.mkdir(mode=0o300)
        self.addCleanup(self.git.chmod, 0o700)
        self.assertIsNone(project_git.probe(self.project))

    def test_publication_et_reinitialisation(self):
        self.init_git()
        self.purge()
        self.project.configuration = {'git_initialized': 1}
        self.project.public_metadata = {'git_initialized': 1, 'revision': 7}
        self.project.save = lambda **kwargs: None
        row = SimpleNamespace(state={'available': True}, save=lambda **kwargs: None)
        with (
            patch.object(project_git.transaction, 'atomic', return_value=nullcontext()),
            patch.object(project_git.transaction, 'on_commit'),
            patch.object(project_git.Project.objects, 'get', return_value=self.project),
            patch.object(project_git.Project.objects, 'select_for_update') as locked,
            patch.object(GitProject.objects, 'get_or_create', return_value=(row, False)),
            patch.object(ProjectMetadataProjection.objects, 'update_or_create') as electric,
            patch('cab_platform.project_metadata.synchronize',
                  side_effect=lambda project_id: self.refresh_metadata(project_id)),
        ):
            locked.return_value.get.return_value = self.project
            project_git._refresh_status(self.project.pk)
            self.assertEqual(self.project.configuration['git_initialized'], 0)
            self.assertEqual(electric.call_args.kwargs['defaults']['public_metadata']['git_initialized'], 0)
            self.assertEqual(self.project.public_metadata['revision'], 8)
            response = project_git.initialize(self.project.pk)
            self.assertEqual(project_git.probe(self.project), 1)
            self.assertEqual(response['public_metadata']['git_initialized'], 1)
            self.assertEqual(electric.call_args.kwargs['defaults']['public_metadata']['git_initialized'], 1)

    def refresh_metadata(self, project_id):
        project_git._refresh_status(project_id)
        return self.project.public_metadata


if __name__ == '__main__':
    unittest.main(verbosity=2)
