"""Recette Git de la concordance entre un worktree qualifié et sa cible."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

source = next(path for path in Path(__file__).resolve().parents
              if (path / 'src/cab_platform/session_delivery.py').is_file())
sys.dont_write_bytecode = True
sys.path[:0] = [str(source / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale')
django.setup()

from cab_platform.core.commands import Refused
from cab_platform.session_delivery import check_worktree_publication
from cab_platform.session_git import shared_entry_matches, shared_index_allowed, shared_scope_digest


class ConcordanceTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = SimpleNamespace(root=str(self.root))
        self.env = {'PATH': '/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM': '1',
                    'GIT_CONFIG_GLOBAL': '/dev/null', 'LANG': 'C'}
        self.git('init', '--template=')
        self.git('config', 'user.name', 'CAB')
        self.git('config', 'user.email', 'cab@recette.invalid')
        self.base = self.commit('code', 'origine')
        self.branch = self.git('symbolic-ref', 'HEAD')
        self.run = SimpleNamespace(configuration={'git_worktree': {'base': self.base, 'target': self.branch}})
        self.index = SimpleNamespace(initial_run=self.run, base_head=self.base)
        isolated = SimpleNamespace(root=str(self.root / 'isole'))
        resolver = patch('cab_platform.git_workspaces.source_project', return_value=isolated)
        resolver.start()
        self.addCleanup(resolver.stop)

    def git(self, *args):
        return subprocess.check_output(['/usr/bin/git', '-C', str(self.root), *args],
                                       env=self.env, stderr=subprocess.PIPE).decode().strip()

    def commit(self, path, text):
        (self.root / path).write_text(text, encoding='utf-8')
        self.git('add', '--', path)
        self.git('commit', '-m', 'Recette')
        return self.git('rev-parse', 'HEAD')

    def test_avancee_compatible(self):
        head = self.commit('autre', 'livré')
        self.assertEqual(check_worktree_publication(self.project, self.index, {}, self.env,
                                                    self.branch, head, ['code'], True), (True, True))

    def test_avancee_avec_conflit(self):
        head = self.commit('code', 'modification concurrente')
        with self.assertRaisesRegex(Refused, 'git-worktree-requalification-required'):
            check_worktree_publication(self.project, self.index, {}, self.env, self.branch, head, ['code'], True)

    def test_autre_branche_refusee(self):
        head = self.commit('autre', 'livré')
        with self.assertRaisesRegex(Refused, 'git-worktree-target-divergent'):
            check_worktree_publication(self.project, self.index, {}, self.env, 'refs/heads/autre',
                                       head, ['code'], True)

    def test_journal_sur_la_tete_courante(self):
        head = self.commit('CHANGELOG.md', 'historique courant')
        with patch('cab_platform.stage_reservations.current', return_value={'changelog': {}}):
            with self.assertRaisesRegex(Refused, 'git-worktree-changelog-base-changed'):
                check_worktree_publication(self.project, self.index, {}, self.env, self.branch,
                                           head, ['CHANGELOG.md'], True)
        journal = {'changelog': {'state': 'COMPLETED', 'history_commit': head}}
        with patch('cab_platform.stage_reservations.current', return_value=journal):
            self.assertEqual(check_worktree_publication(self.project, self.index, {}, self.env,
                                                        self.branch, head, ['CHANGELOG.md'], True), (True, True))

    def test_index_ancien_propre_et_index_concurrent(self):
        before = shared_scope_digest(self.project, {}, self.env, ['code'])
        head = self.commit('code', 'nouvelle base')
        capture = {'code': {'shared_index_digest': before}}

        def equivalent(path):
            return shared_entry_matches(self.project, {}, self.env, path, commit=head)

        self.assertTrue(shared_index_allowed(self.project, {}, self.env, ['code'], [], git_capture=capture,
                                             equivalent=equivalent))
        (self.root / 'code').write_text('écriture extérieure', encoding='utf-8')
        self.git('add', '--', 'code')
        self.assertFalse(shared_index_allowed(self.project, {}, self.env, ['code'], ['code'],
                                              git_capture=capture, equivalent=equivalent))


if __name__ == '__main__':
    unittest.main(verbosity=2)
