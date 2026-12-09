import hashlib
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

root = next(path for path in Path(__file__).resolve().parents
            if (path / 'src/cab_platform/delivery_scope.py').is_file())
sys.dont_write_bytecode = True
sys.path[:0] = [str(root / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale')
django.setup()

from cab_platform.delivery_scope import session_index_in_scope


class CaptureTest(unittest.TestCase):
    def test_index_du_run_cloture_et_sources_admissibles(self):
        own = SimpleNamespace(pk=1, initial_run_id=1)
        closed = SimpleNamespace(state='CLOSED', configuration={})
        active = SimpleNamespace(state='WORKING', configuration={})
        isolated = SimpleNamespace(state='WORKING', configuration={'git_worktree': True})
        cases = ((own, True),
                 (SimpleNamespace(pk=2, initial_run_id=2, initial_run=closed), False),
                 (SimpleNamespace(pk=3, initial_run_id=3, initial_run=active), True),
                 (SimpleNamespace(pk=4, initial_run_id=4, initial_run=isolated), False),
                 (SimpleNamespace(pk=5, initial_run_id=None), True))
        for index, expected in cases:
            with self.subTest(index=index.pk):
                self.assertEqual(session_index_in_scope(index, own), expected)

    def test_documents_publies_retablis(self):
        expected = {'README.md': '37793719d27f758e9bb977e6330266ce599842189f480ee95732c0cd237d10c0', 'openspec/specs/system-platform/spec.md': '881b832b993234e9ff14afce132f32de9cc7489f06bccae60be33739b46f06b3'}
        for path, digest in expected.items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), digest)


if __name__ == '__main__':
    unittest.main(verbosity=2)
