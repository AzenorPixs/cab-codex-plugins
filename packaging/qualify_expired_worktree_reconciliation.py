"""Recette Git isolée pour la preuve de reprise d'écritures expirées."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes',
                                   'cab_platform.core'], SECRET_KEY='ccab-expiry-fixture')
django.setup()

from cab_platform.core.commands import Refused
from cab_platform.session_git import _written_fingerprint
from cab_platform.stage_reservations import expired_worktree_merge


class ExpiredWorktreeMergeTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory(prefix='cab-expiry-')
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.main = self.root / 'primary'
        self.private = self.root / 'private'
        self.main.mkdir()
        self.env = {**os.environ, 'GIT_CONFIG_NOSYSTEM': '1',
                    'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_OPTIONAL_LOCKS': '0'}
        self.git(self.main, 'init', '--initial-branch=main')
        self.path = 'documentation.txt'
        self.base_lines = [f'ligne {number}\n' for number in range(25)]
        self.write(self.main, self.base_lines)
        self.base = self.commit(self.main)
        self.git(self.main, 'worktree', 'add', '-b', 'cab/change/fixture', str(self.private), self.base)
        lines = list(self.base_lines)
        lines[2] = 'publication de l’équipe amont\n'
        self.write(self.main, lines)
        self.head = self.commit(self.main)
        self.project = SimpleNamespace(root=str(self.main), owner_uid=os.getuid())
        self.source = SimpleNamespace(root=str(self.private), owner_uid=os.getuid())
        self.run = SimpleNamespace(project=self.project)
        self.index = SimpleNamespace(base_head=self.base, origin={})

    def git(self, directory, *args):
        return subprocess.check_output(['/usr/bin/git', '-C', directory, *args], env=self.env,
                                       stderr=subprocess.DEVNULL, text=True, timeout=15).strip()

    def write(self, directory, lines):
        (directory / self.path).write_text(''.join(lines), encoding='utf-8')

    def commit(self, directory):
        self.git(directory, 'add', self.path)
        self.git(directory, '-c', 'user.name=CAB Fixture', '-c', 'user.email=cab@example.invalid',
                 'commit', '-m', 'fixture')
        return self.git(directory, 'rev-parse', 'HEAD')

    def preview(self):
        workspace = {'state': 'PREPARED', 'target': 'refs/heads/main',
                     'branch': 'cab/change/fixture', 'base': self.base}
        observed = {self.path: {'file': _written_fingerprint(self.source, self.path)}}
        with patch('cab_platform.git_workspaces.view', return_value=workspace):
            return expired_worktree_merge(self.run, self.index, self.source, {}, self.env,
                                          workspace['target'], self.head, observed, {self.path})

    def test_disjoint_changes_get_a_stable_proof_without_moving_the_worktree(self):
        lines = list(self.base_lines)
        lines[20] = 'contribution du RUN privé\n'
        self.write(self.private, lines)
        before = (self.private / self.path).read_bytes()
        first = self.preview()
        self.assertEqual(self.preview(), first)
        self.assertEqual(first['paths'], [self.path])
        self.assertEqual(first['base'], self.base)
        self.assertEqual(first['target'], self.head)
        self.assertEqual((self.private / self.path).read_bytes(), before)
        self.assertEqual(self.git(self.private, 'rev-parse', 'HEAD'), self.base)

    def test_overlapping_changes_keep_the_run_protected(self):
        lines = list(self.base_lines)
        lines[2] = 'choix concurrent du RUN privé\n'
        self.write(self.private, lines)
        before = (self.private / self.path).read_bytes()
        with self.assertRaisesRegex(Refused, 'stage-write-recovery-upstream-conflict'):
            self.preview()
        self.assertEqual((self.private / self.path).read_bytes(), before)

    def test_already_converged_content_is_admissible(self):
        (self.private / self.path).write_bytes((self.main / self.path).read_bytes())
        self.assertEqual(self.preview()['target'], self.head)

    def test_changed_index_base_is_not_admissible(self):
        self.index.base_head = self.head
        with self.assertRaisesRegex(Refused, 'stage-write-recovery-worktree-divergent'):
            self.preview()


if __name__ == '__main__':
    unittest.main()
