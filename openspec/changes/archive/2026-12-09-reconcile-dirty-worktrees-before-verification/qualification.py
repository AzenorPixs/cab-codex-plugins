"""Recette Git isolée de la réconciliation avant Vérifications."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

from django.conf import settings

sys.path.insert(0, str(Path.cwd() / 'src'))
settings.configure(
    SECRET_KEY='recette',
    INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes', 'cab_platform.core'],
    DEFAULT_AUTO_FIELD='django.db.models.BigAutoField',
)

import django
django.setup()
from cab_platform.core.commands import Refused
from cab_platform.session_git import _written_fingerprint
from cab_platform.worktree_reconciliation import checkout


def git(root, *args):
    return subprocess.run(
        ['/usr/bin/git', '-C', str(root), *args], check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout.decode().strip()


BASE = 'début\n\nligne 1\nligne 2\nligne 3\nligne 4\nligne 5\n\nfin\n'


class Qualification(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name)
        self.main = home / 'main'
        self.worktree = home / 'worktree'
        self.main.mkdir()
        git(self.main, 'init', '-b', 'main')
        git(self.main, 'config', 'user.name', 'CAB')
        git(self.main, 'config', 'user.email', 'cab@localhost')
        (self.main / 'guide.md').write_text(BASE, encoding='utf-8')
        git(self.main, 'add', 'guide.md')
        git(self.main, 'commit', '-m', 'Base')
        self.base = git(self.main, 'rev-parse', 'HEAD')
        git(self.main, 'worktree', 'add', '-b', 'private', str(self.worktree))
        self.project = SimpleNamespace(root=str(self.worktree), owner_uid=os.getuid(), owner_gid=os.getgid())
        self.shared = SimpleNamespace(root=str(self.main))
        self.local = self.worktree / 'guide.md'

    def advance(self, line):
        (self.main / 'guide.md').write_text(BASE.replace(line, 'tête'), encoding='utf-8')
        (self.main / 'nouveau.md').write_text('autre fichier\n', encoding='utf-8')
        git(self.main, 'add', '.')
        git(self.main, 'commit', '-m', 'Avance')
        self.target = git(self.main, 'rev-parse', 'HEAD')
        self.local.write_text(BASE.replace('début', 'RUN'), encoding='utf-8')
        (self.worktree / 'hors-diff.md').write_text('conservé\n', encoding='utf-8')

    def reconcile(self, **args):
        return checkout(
            self.project, self.shared, {}, os.environ, 'refs/heads/main',
            self.base, self.target, 'refs/heads/private',
            {'guide.md': _written_fingerprint(self.project, 'guide.md')},
            **args,
        )

    def move(self):
        git(self.worktree, 'update-ref', 'refs/heads/private', self.target, self.base)

    def test_modifications_compatibles_dans_le_meme_fichier(self):
        self.advance('fin')
        with self.reconcile() as result:
            self.move()
        self.assertEqual(self.local.read_text(), BASE.replace('début', 'RUN').replace('fin', 'tête'))
        self.assertEqual((self.worktree / 'hors-diff.md').read_text(), 'conservé\n')
        self.assertEqual((self.worktree / 'nouveau.md').read_text(), 'autre fichier\n')
        self.assertEqual(git(self.worktree, 'diff', '--cached', '--name-only'), '')
        self.assertEqual(git(self.worktree, 'rev-parse', 'HEAD'), self.target)
        self.assertNotEqual(result['before']['guide.md']['sha256'], result['after']['guide.md']['sha256'])

    def test_conflit_reel_et_resolution_revue(self):
        self.advance('début')
        before = self.local.read_bytes()
        with self.assertRaisesRegex(Refused, 'git-worktree-content-conflict'):
            with self.reconcile():
                self.fail('La fusion a traversé un conflit')
        self.assertEqual(self.local.read_bytes(), before)
        self.assertEqual(git(self.worktree, 'rev-parse', 'HEAD'), self.base)
        self.assertEqual(git(self.worktree, 'diff', '--cached', '--name-only'), '')
        with self.reconcile(preview=True) as diagnostic:
            self.assertEqual(diagnostic['state'], 'CONFLICT')
            self.assertEqual(set(diagnostic['conflicts']), {'guide.md'})
        resolutions = {'guide.md': BASE.replace('début', 'tête et RUN')}
        with self.reconcile(preview=True, resolutions=resolutions) as preview:
            self.assertIn('+tête et RUN', preview['diffs']['guide.md']['target'])
        with self.assertRaisesRegex(Refused, 'git-worktree-reconciliation-preview-stale'):
            with self.reconcile(resolutions={'guide.md': 'autre'}, expected_digest=preview['digest']):
                self.fail('Le résultat périmé a été appliqué')
        self.assertEqual(self.local.read_bytes(), before)
        with self.reconcile(resolutions=resolutions, expected_digest=preview['digest']):
            self.move()
        self.assertEqual(self.local.read_text(), resolutions['guide.md'])

    def test_refus_si_la_preuve_du_fichier_ne_correspond_plus(self):
        self.advance('fin')
        recorded = _written_fingerprint(self.project, 'guide.md')
        self.local.write_text('modification concurrente\n', encoding='utf-8')
        with self.assertRaisesRegex(Refused, 'git-worktree-content-conflict'):
            with checkout(self.project, self.shared, {}, os.environ, 'refs/heads/main', self.base, self.target,
                          'refs/heads/private', {'guide.md': recorded}):
                self.fail('Les octets externes ont été admis')
        self.assertEqual(self.local.read_text(), 'modification concurrente\n')
        self.assertEqual(git(self.worktree, 'rev-parse', 'HEAD'), self.base)

    def test_restaure_les_preimages_si_la_reference_ne_bascule_pas(self):
        self.advance('fin')
        before = self.local.read_bytes()
        with self.assertRaisesRegex(Refused, 'reference-refusee'):
            with self.reconcile():
                raise Refused('reference-refusee')
        self.assertEqual(self.local.read_bytes(), before)
        self.assertEqual(git(self.worktree, 'rev-parse', 'HEAD'), self.base)
        self.assertFalse((self.worktree / 'nouveau.md').exists())
        self.assertEqual(git(self.worktree, 'diff', '--cached', '--name-only'), '')


if __name__ == '__main__':
    unittest.main(verbosity=2)
