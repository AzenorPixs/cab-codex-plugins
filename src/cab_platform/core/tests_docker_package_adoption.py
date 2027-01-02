"""Qualify local Compose and Dive adoption without package or host effects."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from cab_platform import docker_engine, docker_package_adoption as adoption, github_packages as github


class AdoptionFilesTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        folder = Path(directory)
        self.compose = folder / 'docker-compose'
        self.alias = folder / 'system-compose'
        self.release = folder / 'release'
        self.compose.write_text('previous')
        self.compose.chmod(0o755)
        self.release.write_text('candidate')
        self.enterContext(patch.object(github, 'COMPOSE_LOCAL', self.compose))
        self.enterContext(patch.object(github, 'COMPOSE_SYSTEM', self.alias))
        self.enterContext(patch.object(adoption, 'package_owner', return_value=None))

    def observe(self):
        return adoption.observe(github.COMPOSE_REPOSITORY, self.compose)

    def test_confirmed_remove_retires_only_the_command_and_matching_link(self):
        self.alias.symlink_to(self.compose)
        unrelated = self.alias.parent / 'unrelated'
        unrelated.write_text('keep')
        adoption.change_binary(github.COMPOSE_REPOSITORY, self.observe())
        self.assertFalse(self.compose.exists())
        self.assertFalse(self.alias.is_symlink())
        self.assertEqual(unrelated.read_text(), 'keep')

    def test_update_restores_the_original_binary_and_removes_new_link_on_failure(self):
        with patch.object(github, 'probe_version', return_value=None):
            with self.assertRaisesRegex(github.GithubPackageError, 'adopted-version-unverified'):
                adoption.change_binary(github.COMPOSE_REPOSITORY, self.observe(), self.release, '5.8.2')
        self.assertEqual(self.compose.read_text(), 'previous')
        self.assertFalse(self.alias.is_symlink())

    def test_update_validates_the_system_command_and_keeps_link(self):
        self.alias.symlink_to(self.compose)
        with patch.object(github, 'probe_version', return_value='5.8.2') as verify:
            adoption.change_binary(github.COMPOSE_REPOSITORY, self.observe(), self.release, '5.8.2')
        verify.assert_called_once_with(self.alias)
        self.assertEqual(self.alias.read_text(), 'candidate')

    def test_preimage_changes_refuse_removal(self):
        sealed = self.observe()
        self.compose.write_text('changed')
        with self.assertRaisesRegex(github.GithubPackageError, 'local-changed'):
            adoption.change_binary(github.COMPOSE_REPOSITORY, sealed)
        self.assertEqual(self.compose.read_text(), 'changed')

    def test_unrelated_system_link_blocks_adoption(self):
        self.alias.symlink_to(self.release)
        with self.assertRaisesRegex(github.GithubPackageError, 'local-conflict'):
            self.observe()
        self.assertEqual(self.alias.read_text(), 'candidate')

    def test_unowned_dive_can_be_removed_at_detected_location(self):
        self.enterContext(patch.object(adoption, 'DIVE_LOCAL', self.compose))
        snapshot = adoption.observe(adoption.DIVE, self.compose)
        adoption.change_binary(adoption.DIVE, snapshot)
        self.assertFalse(self.compose.exists())

    def test_docker_plan_passes_confirmed_removal_fingerprint(self):
        plan = docker_engine.compose_plan(False, {'managed': False, 'path': str(self.compose),
            'can_remove': True, 'version': '5.8.1', 'remove_digest': 'sealed'})
        self.assertEqual(plan, {'action': 'uninstall', 'version': '5.8.1', 'sha256': 'sealed'})


class DebianDiveTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = {'path': '/usr/bin/dive', 'kind': 'debian', 'version': '0.13.1'}
        self.current = self.enterContext(patch.object(adoption, 'require_current'))
        self.simulate = self.enterContext(patch.object(adoption.apt, 'simulate'))
        self.execute = self.enterContext(patch.object(adoption.apt, 'execute_package'))
        self.installed = self.enterContext(patch.object(adoption.apt, 'installed'))

    def test_remove_uses_apt_and_leaves_the_metadata_owned_by_dpkg(self):
        change = {'action': 'Remv', 'package': 'dive', 'version': None}
        self.simulate.return_value = [change]
        self.installed.return_value = {}
        adoption.debian_operation(self.snapshot, 'uninstall')
        self.execute.assert_called_once_with({'action': 'uninstall', 'targets': ['dive'], 'changes': [change]})

    def test_remove_refuses_unrelated_packages(self):
        self.simulate.return_value = [
            {'action': 'Remv', 'package': name, 'version': None} for name in ('dive', 'other')]
        with self.assertRaisesRegex(github.GithubPackageError, 'debian-plan-changed'):
            adoption.debian_operation(self.snapshot, 'uninstall')
        self.execute.assert_not_called()

    def test_update_checks_deb_identity_and_keeps_dpkg_ownership(self):
        artifact = Path('/fixture/dive_0.14.0_linux_amd64.deb')
        change = {'action': 'Inst', 'package': 'dive', 'version': '0.14.0'}
        self.simulate.return_value = [change]
        self.installed.return_value = {'dive': '0.14.0'}
        with (patch.object(adoption.source, 'run', side_effect=['amd64', 'dive\t0.14.0\tamd64', '']),
              patch.object(adoption, 'package_owner', return_value='dive'),
              patch.object(github, 'probe_version', return_value='0.14.0')):
            adoption.debian_operation(self.snapshot, 'update', artifact, {'version': '0.14.0'})
        self.execute.assert_called_once_with({'action': 'update', 'targets': [str(artifact)], 'changes': [change]})

    def test_wrong_deb_identity_never_reaches_apt(self):
        with patch.object(adoption.source, 'run', side_effect=['amd64', 'other\t0.14.0\tamd64']):
            with self.assertRaisesRegex(github.GithubPackageError, 'debian-asset-invalid'):
                adoption.debian_operation(self.snapshot, 'update', Path('/fixture/dive.deb'),
                                          {'version': '0.14.0'})
        self.simulate.assert_not_called()
        self.execute.assert_not_called()

    def test_historical_deb_digest_is_only_used_for_the_official_dive_release(self):
        name = 'dive_0.13.1_linux_amd64.deb'
        release = {'tag_name': 'v0.13.1', 'assets': [{'name': name, 'size': 25}]}
        result = github.release_options([release], repository=adoption.DIVE)
        self.assertEqual(result[0]['sha256'], github.DIVE_0131_DIGESTS[name])
        self.assertEqual(github.release_options([release], repository='other/dive'), [])
