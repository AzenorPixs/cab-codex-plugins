"""Contrôles du catalogue Github sur PostgreSQL et fichiers isolés."""

from importlib import import_module
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from django.db import connection
from django.db.migrations.state import ProjectState

from cab_platform import github_packages as engine
from .models import GithubPackage


class GithubPackageTests(unittest.TestCase):
    def fixtures(self, *tags):
        return [{'tag_name': tag, 'draft': False, 'prerelease': False, 'assets': [{
            'name': 'opencode-linux-x64.tar.gz', 'digest': 'sha256:' + 'a' * 64, 'size': 25,
        }]} for tag in tags]

    def test_selects_latest_opencode_v2_without_v1_or_prereleases(self):
        releases = self.fixtures('v1.30.0', 'v2.2.1', 'v2.12.0', 'v2.89.0', 'v3.0.0')
        releases[3]['prerelease'] = True
        config = engine.DEFAULTS['anomalyco/opencode']
        with patch.object(engine.platform, 'machine', return_value='x86_64'):
            result = engine.selected_release(config, releases)
        self.assertEqual(result['version'], '2.12.0')

    def test_github_url_and_member_boundaries(self):
        self.assertEqual(engine.repository_key('https://github.com/OpenAI/Codex'), 'openai/codex')
        self.assertEqual(engine.require_member('bin/application'), 'bin/application')
        for url in ('https://github.com@example.org/a/b', 'https://github.com/a/../', 'https://github.com/a/b?secret=x'):
            with self.assertRaises(engine.GithubPackageError):
                engine.repository_key(url)
        for member in ('../etc/test', '/bin/test', 'bin//test'):
            with self.assertRaises(engine.GithubPackageError):
                engine.require_member(member)

    def test_direct_release_uses_no_tags_or_download_for_a_compatible_package(self):
        config = {'asset': 'opencode-linux-x64.tar.gz', 'major': None}
        latest = self.fixtures('v0.179.0')[0]
        with patch.object(engine, 'read_release', return_value=latest) as http, \
                patch.object(engine, 'remote_tags') as tags, patch.object(engine, 'download') as download:
            result = engine.remote_release('example/generic', config)
        self.assertEqual(result['version'], '0.179.0')
        http.assert_called_once_with('example/generic')
        tags.assert_not_called()
        download.assert_not_called()

    def test_incompatible_latest_uses_filtered_tags_and_individual_releases(self):
        latest, wrong_asset, stable = self.fixtures('v3.0.0', 'v2.13.0', 'v2.12.0')
        wrong_asset['assets'] = []
        config = {'asset': 'opencode-linux-x64.tar.gz', 'major': 2}
        with patch.object(engine, 'read_release', side_effect=[latest, wrong_asset, stable]) as http, \
                patch.object(engine, 'remote_tags', return_value=iter(['v2.13.0', 'v2.12.0'])) as tags, \
                patch.object(engine, 'download') as download:
            result = engine.remote_release('example/other-tool', config)
        self.assertEqual(result['version'], '2.12.0')
        tags.assert_called_once_with('example/other-tool', 2)
        self.assertEqual([item.args for item in http.call_args_list], [
            ('example/other-tool',), ('example/other-tool', 'v2.13.0'), ('example/other-tool', 'v2.12.0'),
        ])
        download.assert_not_called()

    def test_postgresql_receipts_and_uninstall_preserve_data(self):
        migration = import_module('cab_platform.core.migrations.0096_github_packages').Migration
        operation = migration.operations[0]
        before = ProjectState()
        after = before.clone()
        operation.state_forwards('cab_core', after)
        with connection.schema_editor() as editor:
            operation.database_forwards('cab_core', editor, before, after)
        try:
            self.exercise_catalog()
        finally:
            with connection.schema_editor() as editor:
                operation.database_backwards('cab_core', editor, after, before)
        self.assertNotIn('devops_github_packages', connection.introspection.table_names())

    def exercise_catalog(self):
        repository = 'example/tool'
        binary = b'\x7fELF\x02\x01' + b'\x00' * 12 + b'\x3e\x00'
        import hashlib
        digest = hashlib.sha256(binary).hexdigest()
        asset = {'name': 'tool', 'tag': 'v2.1.0', 'version': '2.1.0',
                 'sha256': digest, 'size': len(binary)}
        row = GithubPackage.objects.create(repository=repository, data={
            'config': {'name': 'Outil', 'member': '', 'asset': 'tool'},
            'remote': asset,
        })
        action = engine.queue_operation(repository, 'install', 'install-1', True, digest)
        self.assertEqual(engine.queue_operation(repository, 'install', 'install-1', True, digest), action)
        with self.assertRaisesRegex(engine.GithubPackageError, 'operation-pending'):
            engine.queue_operation(repository, 'install', 'install-2', True, digest)
        def download(_repository, _asset, target):
            target.write_bytes(binary)
        with tempfile.TemporaryDirectory() as tmp, patch.object(engine, 'INSTALLATIONS', Path(tmp) / 'install'), \
                patch.object(engine, 'download', side_effect=download), \
                patch.object(engine.platform, 'machine', return_value='x86_64'):
            saved_data = Path(tmp) / 'user-data'
            saved_data.write_text('data', encoding='utf-8')
            row.refresh_from_db()
            engine.perform(row, row.data['operations'][0])
            row.refresh_from_db()
            self.assertEqual(row.data['local']['version'], '2.1.0')
            self.assertEqual(row.data['operations'][0]['history'],
                             ['pending', 'downloading', 'verifying', 'installing', 'completed'])
            retained = engine.queue_operation(repository, 'install', 'install-1', True, digest)
            self.assertEqual(retained['state'], 'completed')
            engine.queue_operation(repository, 'uninstall', 'remove-1', True, None)
            row.refresh_from_db()
            engine.perform(row, row.data['operations'][0])
            row.refresh_from_db()
            self.assertIsNone(row.data['local'])
            self.assertEqual(saved_data.read_text(encoding='utf-8'), 'data')
            self.assertEqual(row.data['operations'][0]['history'], ['pending', 'removing', 'completed'])
