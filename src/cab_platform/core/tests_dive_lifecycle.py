"""Dive provisioning and GitHub download cleanup without host writes."""

from contextlib import nullcontext
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from cab_platform import docker_engine, docker_package_adoption as adoption, github_packages as github


class DiveLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.row = SimpleNamespace(repository=adoption.DIVE, data={
            'remote': {'name': 'dive_0.13.1_linux_amd64.tar.gz', 'version': '0.13.1'},
            'debian_remote': {'name': 'dive_0.13.1_linux_amd64.deb', 'version': '0.13.1'},
        })

    def test_absent_dive_uses_the_debian_release(self):
        self.assertEqual(github.effective_remote(self.row.data, None, adoption.DIVE),
                         self.row.data['debian_remote'])
        self.assertEqual(github.effective_remote(self.row.data, {'managed': True}, adoption.DIVE),
                         self.row.data['remote'])

    def test_dive_projection_follows_local_changes(self):
        current = {'version': '0.13.1', 'path': '/usr/bin/dive', 'adoption': {'kind': 'debian'}}
        with (patch.object(github.GithubPackage.objects, 'filter') as rows,
              patch.object(github, 'local_state', side_effect=[None, current, None])):
            rows.return_value.first.return_value = self.row
            first, installed, removed = (docker_engine.dive_state() for _ in range(3))
        self.assertFalse(first['installed'])
        self.assertTrue(first['can_install'])
        self.assertTrue(installed['installed'])
        self.assertTrue(installed['can_remove'])
        self.assertFalse(removed['installed'])

    def test_unverifiable_local_version_is_not_absence(self):
        current = {'version': None, 'path': '/usr/bin/dive'}
        with (patch.object(github.GithubPackage.objects, 'filter') as rows,
              patch.object(github, 'local_state', return_value=current)):
            rows.return_value.first.return_value = self.row
            state = docker_engine.dive_state()
        self.assertIsNone(state['installed'])
        self.assertFalse(state['can_install'])

    def test_deb_install_uses_apt_and_verifies_the_installed_command(self):
        asset = {'version': '0.13.1'}
        artifact = Path('/fixture/dive_0.13.1_linux_amd64.deb')
        change = {'action': 'Inst', 'package': 'dive', 'version': '0.13.1'}
        with (patch.object(adoption, 'require_dive_absent') as absent,
              patch.object(adoption.source, 'run', side_effect=['amd64', 'dive\t0.13.1\tamd64']),
              patch.object(adoption.apt, 'simulate', return_value=[change]),
              patch.object(adoption.apt, 'execute_package') as execute,
              patch.object(adoption.apt, 'installed', return_value={'dive': '0.13.1'}),
              patch.object(adoption, 'package_owner', return_value='dive'),
              patch.object(github, 'probe_version', return_value='0.13.1') as probe):
            adoption.debian_operation(None, 'install', artifact, asset)
        self.assertEqual(absent.call_count, 2)
        execute.assert_called_once_with({'action': 'install', 'targets': [str(artifact)], 'changes': [change]})
        probe.assert_called_once_with(Path('/usr/bin/dive'))

    def test_worker_installs_the_deb_before_recording_completion(self):
        asset = {'name': 'dive_0.13.1_linux_amd64.deb', 'tag': 'v0.13.1', 'version': '0.13.1'}
        with TemporaryDirectory() as work:
            root = Path(work) / 'downloads'
            with (patch.object(github, 'DOWNLOAD_ROOT', root),
                  patch.object(github.platform, 'machine', return_value='x86_64'),
                  patch.object(adoption, 'apt_worker_lock', return_value=nullcontext(True)),
                  patch.object(adoption, 'debian_operation') as execute,
                  patch.object(github, 'download', side_effect=lambda repo, asset, target: target.write_bytes(b'deb')),
                  patch.object(github, 'local_state', return_value={'version': '0.13.1'}),
                  patch.object(github, 'progress') as progress):
                github.perform(self.row, {'id': 'test', 'intent': {'action': 'install'},
                                          'debian_install': True, 'release': asset})
            self.assertEqual(list(root.iterdir()), [])
        self.assertEqual(execute.call_args.args[:2], (None, 'install'))
        progress.assert_called_with(adoption.DIVE, 'test', 'completed', local={'version': '0.13.1'})

    def test_actual_deb_identity_and_apt_simulation_on_empty_test_status(self):
        with TemporaryDirectory() as work:
            folder = Path(work)
            source = folder / 'pkg'
            (source / 'DEBIAN').mkdir(parents=True)
            (source / 'DEBIAN').chmod(0o755)
            architecture = subprocess.check_output(['/usr/bin/dpkg', '--print-architecture'], text=True).strip()
            (source / 'DEBIAN/control').write_text(
                f'Package: dive\nVersion: 0.13.1\nArchitecture: {architecture}\n'
                'Maintainer: Test <test@example.test>\nDescription: CAB Dive test fixture\n')
            binary = source / 'usr/bin/dive'
            binary.parent.mkdir(parents=True)
            binary.write_text('#!/bin/sh\nprintf "dive 0.13.1\\n"\n')
            binary.chmod(0o755)
            deb = folder / 'dive.deb'
            package = subprocess.run(['/usr/bin/dpkg-deb', '--root-owner-group',
                                      '--threads-max=1', '-Zgzip', '--build', str(source), str(deb)],
                                     capture_output=True, text=True)
            self.assertEqual(package.returncode, 0, package.stderr)
            status = folder / 'status'
            status.touch()
            result = subprocess.run(['/usr/bin/apt-get', '-s', '-o', 'Dir::State::status=' + str(status),
                                     '--no-remove', 'install', str(deb)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('Inst dive (0.13.1 ', result.stdout)
            self.assertEqual(status.read_bytes(), b'')


class GithubDownloadTests(unittest.TestCase):
    def test_workspace_is_cleaned_after_success_and_failure(self):
        with TemporaryDirectory() as work:
            root = Path(work) / 'downloads'
            with patch.object(github, 'DOWNLOAD_ROOT', root):
                with github.download_workspace() as scratch:
                    Path(scratch, 'release.deb').write_bytes(b'payload')
                with self.assertRaises(RuntimeError):
                    with github.download_workspace() as scratch:
                        Path(scratch, 'release.tar.gz').write_bytes(b'partial')
                        raise RuntimeError('download interrupted')
            self.assertEqual(list(root.iterdir()), [])

    def test_worker_reclaims_only_its_abandoned_directories(self):
        with TemporaryDirectory() as work:
            root = Path(work) / 'downloads'
            with patch.object(github, 'DOWNLOAD_ROOT', root):
                github.download_root()
                stale = root / 'asset-12345678'
                stale.mkdir()
                (stale / 'asset').write_bytes(b'partial')
                unrelated = root / 'unrelated'
                unrelated.mkdir()
                symlink = root / 'asset-abcdefgh'
                symlink.symlink_to(unrelated)
                github.cleanup_downloads()
                self.assertFalse(stale.exists())
                self.assertTrue(unrelated.is_dir())
                self.assertTrue(symlink.is_symlink())
