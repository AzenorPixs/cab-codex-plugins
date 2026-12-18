import base64
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from cab_platform.core.commands import Refused
from cab_platform.forge_auth import inputs, refresh_one
from cab_platform.forge_publish_artifacts import remote
from cab_platform.forge_push import remote_git
from cab_platform.forge_repository import configured, identity
from cab_platform.forge_settings import edit_values
from cab_platform.project_metadata import read_metadata


class ProjectForgeActivationTests(SimpleTestCase):
    def setUp(self):
        self.values = {
            'REMOTE_GITHUB_BASE_URL': 'https://github.example',
            'REMOTE_GITHUB_OWNER': 'example',
            'REMOTE_GITHUB_REPOSITORY': 'repository',
            'REMOTE_GITHUB_BRANCH': 'main',
        }
        self.project = SimpleNamespace(
            pk='fixture',
            configuration={'forge_tokens_tpm': {'GITHUB': 'encrypted-fixture'}},
            public_metadata={'values': self.values},
        )

    def test_existing_configuration_and_invalid_targets(self):
        self.assertTrue(configured(self.project, self.values, 'GITHUB'))
        for key, invalid in (
            ('REMOTE_GITHUB_ENABLED', '0'),
            ('REMOTE_GITHUB_BASE_URL', 'http://github.example'),
            ('REMOTE_GITHUB_OWNER', '../example'),
            ('REMOTE_GITHUB_REPOSITORY', 'invalid/repository'),
        ):
            with self.subTest(key=key):
                self.assertFalse(configured(self.project, {**self.values, key: invalid}, 'GITHUB'))
        self.assertFalse(configured(self.project, self.values, 'GITLAB'))

    def test_refused_credentials_disable_matching_configuration(self):
        signature = inputs(self.project, self.values, 'GITHUB')[3]
        self.project.configuration['forge_auth'] = {'GITHUB': {'signature': signature, 'state': False}}
        self.assertFalse(configured(self.project, self.values, 'GITHUB'))

    def test_disabled_values_are_saved_but_omitted_from_operational_reads(self):
        data = b'REMOTE_GITHUB_OWNER=example\nREMOTE_GITLAB_OWNER=other\n'
        source = {'content': base64.b64encode(data).decode(), 'digest': 'fixture'}
        with patch('cab_platform.forge_settings.file_operation', side_effect=[source, {}]) as file_operation:
            edit_values(self.project, 'GITHUB', {}, None, 'fixture', enabled=False)
        written = base64.b64decode(file_operation.call_args.args[1]['content'])
        self.assertIn(b'REMOTE_GITHUB_ENABLED="0"\n', written)
        with TemporaryDirectory() as directory:
            Path(directory, 'project.env').write_bytes(written)
            editor = read_metadata(directory, include_inactive_forges=True)['values']
            operations = read_metadata(directory)['values']
        self.assertEqual(editor['REMOTE_GITHUB_OWNER'], 'example')
        self.assertEqual(editor['REMOTE_GITHUB_ENABLED'], '0')
        self.assertEqual(operations, {'REMOTE_GITLAB_OWNER': 'other'})

    def test_git_transport_rechecks_source_before_loading_credentials(self):
        with TemporaryDirectory() as directory:
            self.project.root = directory
            current = {**self.values, 'REMOTE_GITHUB_ENABLED': '0'}
            Path(directory, 'project.env').write_text(
                ''.join(f'{key}={value}\n' for key, value in current.items()), encoding='utf-8')
            with patch('cab_platform.forge_settings.Project.objects.filter') as stored, \
                    patch('cab_platform.forge_push.git_credentials') as credentials:
                stored.return_value.first.return_value = self.project
                with self.assertRaisesRegex(Refused, 'forge-disabled'):
                    remote_git(self.project, 'GITHUB', 'example', 1000, {}, {}, 'ls-remote', 'https://github.example')
            credentials.assert_not_called()

    def test_activation_epoch_invalidates_frozen_identity(self):
        original = identity(self.project, self.values, 'GITHUB')
        self.project.configuration['forge_activation_epochs'] = {'GITHUB': 'new-activation'}
        self.assertNotEqual(original, identity(self.project, self.values, 'GITHUB'))

    def test_deferred_authentication_omits_disabled_forge(self):
        self.values['REMOTE_GITHUB_ENABLED'] = '0'
        with patch('cab_platform.forge_auth.Project.objects.get', return_value=self.project), \
                patch('cab_platform.forge_auth.observe') as observe:
            self.assertIsNone(refresh_one(self.project.pk, 'GITHUB', managed=False))
        observe.assert_not_called()

    def test_disabled_artifact_target_is_refused_before_http(self):
        self.values['REMOTE_GITHUB_ENABLED'] = '0'
        with patch('cab_platform.forge_publish_artifacts.forge_client') as client:
            with self.assertRaisesRegex(Refused, 'artifact-forge-unconfigured'):
                with remote(self.project, self.values, 'GITHUB'):
                    self.fail('La forge désactivée a été admise.')
        client.assert_not_called()
