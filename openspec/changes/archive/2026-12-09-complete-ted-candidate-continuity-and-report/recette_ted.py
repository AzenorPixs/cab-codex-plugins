"""Vérifications ciblées du lecteur, du report et des preuves TED."""

import hashlib
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


SOURCE_ROOT = next(parent for parent in Path(__file__).resolve().parents
                   if (parent / 'src/cab_platform/ted_host.py').is_file())
sys.dont_write_bytecode = True
sys.path[:0] = [str(SOURCE_ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale')
django.setup()

from cab_platform import ted_host, ted_package
from cab_platform.core.commands import Refused
from cab_platform.core.models import GitFileReservation
from cab_platform.reservation_file_view import FileRefused, edit_file


def digest(content):
    return hashlib.sha256(content.encode()).hexdigest()


class TedTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_traversee_edition_et_restauration(self):
        parent = self.root / 'traversee'
        candidate = parent / 'candidat'
        candidate.mkdir(parents=True)
        (candidate / 'module').write_text('reference', encoding='utf-8')
        parent.chmod(0o100)
        self.addCleanup(parent.chmod, 0o700)
        self.assertFalse(os.access(parent, os.R_OK))
        flags = {'directory': str(candidate), 'path': 'module'}
        initial = edit_file(flags)
        self.assertTrue(initial['editable'])
        self.assertEqual(initial['digest'], digest('reference'))
        updated = edit_file({**flags, 'digest': initial['digest'], 'content': 'édition',
                             'deadline': time.time() + 10})
        with self.assertRaisesRegex(FileRefused, 'reservation-expired'):
            edit_file({**flags, 'digest': updated['digest'], 'content': 'reference', 'deadline': 0})
        with self.assertRaisesRegex(FileRefused, 'reservation-file-changed'):
            edit_file({**flags, 'digest': initial['digest'], 'content': 'reference',
                       'deadline': time.time() + 10})
        restored = edit_file({**flags, 'digest': updated['digest'], 'content': 'reference',
                              'deadline': time.time() + 10})
        self.assertEqual(restored['digest'], initial['digest'])

        (candidate / 'lien').symlink_to('module')
        with self.assertRaises(OSError):
            edit_file({**flags, 'path': 'lien'})
        os.link(candidate / 'module', candidate / 'lien-dur')
        with self.assertRaisesRegex(FileRefused, 'reservation-file-unavailable'):
            edit_file(flags)
        parent.chmod(0)
        with self.assertRaises(PermissionError):
            edit_file(flags)

    def test_preuve_de_payload_admis(self):
        target = self.root / 'ted-package'
        modules = target / 'python'
        modules.mkdir(parents=True)
        marker = target / ted_package.MARKER
        marker.write_text('manifeste initial', encoding='utf-8')
        edited = modules / 'modifie.py'
        edited.write_text('modification', encoding='utf-8')
        stable = modules / 'stable.py'
        stable.write_text('stable', encoding='utf-8')
        initial = {'modifie.py': digest('origine'), 'stable.py': digest('stable')}
        reference = {'marker_digest': digest('manifeste initial'),
                     'payload_digest': ted_package.payload_digest(initial)}
        overrides = {'modifie.py': digest('modification')}
        baselines = {'modifie.py': initial['modifie.py']}

        ted_package.verify_candidate(target, reference, overrides, baselines=baselines)
        for path, invalid, valid in (
                (marker, 'autre manifeste', 'manifeste initial'),
                (edited, 'autre modification', 'modification'),
                (stable, 'dérive', 'stable')):
            with self.subTest(path=path):
                path.write_text(invalid, encoding='utf-8')
                with self.assertRaisesRegex(FileRefused, 'ted-package-candidate-divergent'):
                    ted_package.verify_candidate(target, reference, overrides, baselines=baselines)
                path.write_text(valid, encoding='utf-8')
        with self.assertRaisesRegex(FileRefused, 'ted-package-candidate-divergent'):
            ted_package.verify_candidate(target, reference, overrides, baselines={})
        (modules / 'ajout.py').touch()
        with self.assertRaisesRegex(FileRefused, 'ted-package-candidate-divergent'):
            ted_package.verify_candidate(target, reference, overrides, baselines=baselines)

    def test_empreinte_de_qualification_apres_mise_a_jour(self):
        record = {'profile': 'cab-package', 'root': '/candidat', 'version': '2.1.0',
                  'marker_digest': digest('manifeste'), 'payload_digest': digest('payload'),
                  'files': {}}
        with patch('cab_platform.__version__', '2.1.0'):
            first = ted_host.deployment_digest(record)
        with patch('cab_platform.__version__', '2.1.1'):
            second = ted_host.deployment_digest(record)
            self.assertEqual(second, ted_host.deployment_digest(record))
        self.assertNotEqual(first, second)

    def test_report_dans_la_racine_reservee(self):
        source = 'module.py'
        for profile in (None, 'cab-package'):
            with self.subTest(profile=profile):
                shared = self.root / 'commun'
                isolated = self.root / 'isole'
                candidate = self.root / 'candidat'
                for directory in (shared, isolated, candidate):
                    directory.mkdir(exist_ok=True)
                for directory in (shared, isolated):
                    (directory / source).write_text('origine', encoding='utf-8')
                (candidate / source).write_text('qualifié', encoding='utf-8')
                project = SimpleNamespace(root=str(shared), owner_uid=os.getuid())
                workspace = {'root': str(isolated), 'identity': {'device': 1, 'inode': 2}}
                run = SimpleNamespace(project=project, actor=SimpleNamespace(uid=os.getuid()),
                                      coding_session=object(), mandate={'mandates': ['GIT']},
                                      configuration={'git_worktree': workspace})
                record = {'profile': profile, 'root': str(candidate), 'review': 'revision',
                          'files': {source: {'deployed': source, 'baseline': digest('origine'),
                                             'current': digest('qualifié')}}}

                def read_file(_run, root, name, *, catalogue_source=False, **update):
                    return edit_file({'directory': root, 'path': name, **update})

                lease = Mock()
                lease.filter.return_value.first.return_value.expires.timestamp.return_value = time.time() + 10
                with (patch('cab_platform.git_workspaces.identity', return_value=workspace['identity']),
                      patch.object(ted_host, 'inspect_deployment', return_value='revision'),
                      patch.object(ted_host, 'passed', return_value=True),
                      patch.object(ted_host, 'file', side_effect=read_file),
                      patch.object(GitFileReservation.objects, 'filter') as reservation,
                      patch('cab_platform.resource_reservations.live', return_value=lease)):
                    reservation.return_value.first.return_value = SimpleNamespace(pk=1)
                    run.configuration['ted'] = ted_host.report(run, record)
                    self.assertEqual(run.configuration['ted']['state'], 'REPORTED')
                    ted_host.require_reported_sources(run, [source])
                    self.assertEqual((shared / source).read_text(encoding='utf-8'), 'origine')
                    self.assertEqual((isolated / source).read_text(encoding='utf-8'), 'qualifié')
                    reservation.return_value.first.return_value = None
                    with self.assertRaisesRegex(Refused, 'ted-source-reservation-required'):
                        ted_host.report(run, record)
                with patch('cab_platform.git_workspaces.identity', return_value=None):
                    with self.assertRaisesRegex(Refused, 'git-worktree-identity-changed'):
                        ted_host.deployment_source_root(run)


if __name__ == '__main__':
    unittest.main(verbosity=2)
