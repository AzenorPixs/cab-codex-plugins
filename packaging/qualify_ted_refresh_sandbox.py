"""Qualification du montage privé d’un candidat TED renouvelé."""

import os
from pathlib import Path
import tempfile
import unittest

from cab_platform import ted_package
from cab_platform.transports.sandbox import AtelierError, sandbox_command


class RenewedCandidate(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(dir=os.environ.get('CAB_RECIPE_ATELIER', '/tmp'))
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.project = base / 'projet'
        self.atelier = base / 'atelier'
        self.project.mkdir()
        self.atelier.mkdir()
        self.args = {
            'request_id': 'qualification', 'run_id': 'run', 'session_id': 'session',
            'change_id': 'change', 'reservation_version': 1,
            'directory': str(self.project), 'argv': ['/usr/bin/true'],
        }
        self.grant = {
            'status': 'AUTHORIZED_ATELIER', 'directory': str(self.project),
            'atelier': str(self.atelier), 'runtimeRoots': [],
            'projectReadOnly': True, 'testWorkspace': True,
        }

    def command(self, target):
        return sandbox_command(self.args, {**self.grant, 'testDeployment': str(target)})['argv']

    def test_initial_and_renewed_candidates_are_mounted_read_only(self):
        for name in (ted_package.CANDIDATE, ted_package.CANDIDATE + '-refresh-' + 'a' * 32):
            with self.subTest(name=name):
                candidate = self.atelier / name
                candidate.mkdir()
                argv = self.command(candidate)
                mounts = [argv[index:index + 3] for index, value in enumerate(argv)
                          if value in ('--bind', '--ro-bind')]
                self.assertIn(['--ro-bind', str(candidate), str(candidate)], mounts)
                self.assertNotIn(['--bind', str(candidate), str(candidate)], mounts)

    def test_arbitrary_and_linked_candidates_are_rejected(self):
        for name in (ted_package.CANDIDATE + '-refresh-invalide', 'autre'):
            candidate = self.atelier / name
            candidate.mkdir()
            with self.subTest(name=name), self.assertRaisesRegex(AtelierError, 'ted-test-deployment-unsafe'):
                self.command(candidate)
        linked = self.atelier / (ted_package.CANDIDATE + '-refresh-' + 'b' * 32)
        linked.symlink_to(candidate, target_is_directory=True)
        with self.assertRaisesRegex(AtelierError, 'ted-test-deployment-unsafe'):
            self.command(linked)


if __name__ == '__main__':
    unittest.main(verbosity=2)
