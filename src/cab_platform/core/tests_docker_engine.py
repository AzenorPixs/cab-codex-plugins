"""Docker host management without effects on the system running the tests."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cab_platform.settings')
django.setup()

from cab_platform import docker_engine as docker


class DockerEngineTests(unittest.TestCase):
    def test_new_defaults_match_diu(self):
        actual = docker.configured_daemon(None, {}, {}, True)
        self.assertEqual(actual, {
            'log-driver': 'syslog',
            'log-opts': {'tag': 'docker-{{.Name}}', 'mode': 'non-blocking'},
            'runtimes': {'nvidia': {'path': 'nvidia-container-runtime', 'args': []}}
        })

    def test_existing_defaults_and_other_runtimes_are_preserved(self):
        config = {'data-root': '/srv/engine', 'runtimes': {'custom': {'path': '/custom'}},
                  'insecure-registries': ['example.test:5000'], 'log-driver': 'json-file',
                  'log-opts': {'max-size': '20m'}}
        self.assertEqual(docker.configured_daemon(b'existing', config, {}, False), config)
        updated = docker.configured_daemon(b'existing', config, {'insecure_registries': []}, True)
        self.assertEqual(updated['insecure-registries'], [])
        self.assertEqual(updated['runtimes']['custom'], config['runtimes']['custom'])
        self.assertEqual(updated['log-opts'], config['log-opts'])
        self.assertEqual(config['insecure-registries'], ['example.test:5000'])

    def test_registry_changes_can_only_restrict_the_observed_list(self):
        config = {'insecure-registries': ['registry.example.test:5000']}
        with self.assertRaisesRegex(docker.apt.AptError, 'docker-insecure-registry-addition-unavailable'):
            docker.configured_daemon(b'existing', config, {'insecure_registries': [
                'registry.example.test:5000', 'other.example.test:5000',
            ]}, False)
        actual = docker.configured_daemon(b'existing', config, {'insecure_registries': []}, False)
        self.assertEqual(actual['insecure-registries'], [])

    def test_unchanged_config_does_not_restart_or_write(self):
        with patch.object(docker, 'write_daemon') as write, patch.object(docker, 'local_command') as command:
            docker.apply_daemon(b'previous', {'log-driver': 'syslog'}, {'log-driver': 'syslog'})
        write.assert_not_called()
        command.assert_not_called()

    def test_validation_retains_existing_file(self):
        with TemporaryDirectory() as work:
            target = Path(work) / 'daemon.json'
            target.write_bytes(b'{}')
            with patch.object(docker, 'DAEMON', target), patch.object(docker, 'local_command', return_value=None):
                with self.assertRaisesRegex(docker.apt.AptError, 'docker-config-validation-failed'):
                    docker.write_daemon(b'{"log-driver": "syslog"}', 0o644, validate=True)
            self.assertEqual(target.read_bytes(), b'{}')

    def test_restart_failure_restores_previous_file(self):
        with TemporaryDirectory() as work:
            target = Path(work) / 'daemon.json'
            initial = b'{"insecure-registries": []}\n'
            target.write_bytes(initial)
            with (patch.object(docker, 'DAEMON', target),
                  patch.object(docker, 'service_state', return_value='active'),
                  patch.object(docker, 'local_command', side_effect=[
                      SimpleNamespace(returncode=0), SimpleNamespace(returncode=1), SimpleNamespace(returncode=0),
                  ]) as command):
                with self.assertRaisesRegex(docker.apt.AptError, 'docker-config-activation-failed'):
                    docker.apply_daemon(initial, {'insecure-registries': []}, {'log-driver': 'syslog'})
            self.assertEqual(target.read_bytes(), initial)
            self.assertEqual(command.call_count, 3)

    def test_toolkit_is_not_a_driver(self):
        row = 'nvidia-container-toolkit\tamd64\t1.20.3-1\tnvidia-container-toolkit\tinstalled'
        with patch.object(docker.source, 'run', return_value=row):
            self.assertFalse(docker.nvidia_inventory()['present'])

    def test_driver_inventory_includes_local_versions_when_kernel_is_inactive(self):
        rows = ('nvidia-kernel-open-dkms\tamd64\t620.1\tnvidia-kmod-open\tinstalled\n'
                'libnvidia-ml1\tamd64\t620.1\tnvidia-graphics-drivers\tinstalled\n'
                'unrelated\tall\t1\tunrelated\tinstalled')
        with patch.object(docker.source, 'run', return_value=rows), patch.object(docker, 'local_command', return_value=None):
            state = docker.nvidia_inventory()
        self.assertTrue(state['present'])
        self.assertIsNone(state['active_version'])
        self.assertEqual([item['version'] for item in state['packages']], ['620.1', '620.1'])

    def test_apt_refuses_removal_outside_docker_packages(self):
        change = [{'action': 'Remv', 'package': 'consumer', 'version': None}]
        with patch.object(docker.apt, 'simulate', return_value=change):
            with self.assertRaisesRegex(docker.apt.AptError, 'docker-package-removal-outside-plan'):
                docker.package_candidate('uninstall', ['docker-ce'])

    def test_install_reuses_existing_compose_and_leaves_third_party_files(self):
        compose = {'version': '5.8.1', 'path': '/usr/local/bin/docker-compose', 'managed': False, 'remote': None}
        self.assertIsNone(docker.compose_plan(True, compose))
        with self.assertRaisesRegex(docker.apt.AptError, 'docker-compose-unmanaged'):
            docker.compose_plan(False, compose)

    def test_uninstall_preserves_compose_and_toolkit(self):
        local = dict.fromkeys(('docker-ce', 'containerd.io', docker.TOOLKIT), '1')
        with (patch.object(docker.apt, 'installed', return_value=local),
              patch.object(docker.apt, 'simulate', return_value=[]),
              patch.object(docker, 'containers', return_value=[]),
              patch.object(docker, 'local_command', return_value=SimpleNamespace(returncode=1)),
              patch.object(docker, 'compose_state') as compose):
            plan = docker.plan('uninstall', {'compose': True}, {})
        self.assertEqual(set(plan['packages']), {'docker-ce', 'containerd.io'})
        self.assertIsNone(plan['compose'])
        compose.assert_not_called()
