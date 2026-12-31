"""Contrôles du catalogue Github sur PostgreSQL et fichiers isolés."""

from importlib import import_module
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from django.db import connection
from django.db.migrations.state import ProjectState
from django.utils import timezone

from cab_platform import github_packages as engine
from .models import GithubPackage


class ContainerCatalogueDefaultsTests(unittest.TestCase):
    def test_dive_checksum_fallback_is_bound_to_the_upstream_release(self):
        asset = {'name': 'dive_0.13.1_linux_amd64.tar.gz', 'digest': None, 'size': 25}
        release = {'tag_name': 'v0.13.1', 'assets': [asset]}
        config = engine.DEFAULTS['wagoodman/dive']
        with patch.object(engine.platform, 'machine', return_value='x86_64'):
            selected = engine.selected_release(config, [release], repository='wagoodman/dive')
            self.assertEqual(selected['name'], asset['name'])
            self.assertEqual(selected['sha256'], engine.DIVE_0131_DIGESTS[asset['name']])
            self.assertIsNone(engine.selected_release(config, [release], repository='another/dive'))
            self.assertEqual(engine.release_options([{**release, 'tag_name': 'v0.13.2'}],
                                                    repository='wagoodman/dive'), [])

    def test_compose_selects_linux_raw_binary_for_each_architecture(self):
        config = engine.DEFAULTS['docker/compose']
        assets = [{'name': f'docker-compose-linux-{arch}', 'digest': 'sha256:' + 'a' * 64, 'size': 25}
                  for arch in ('x86_64', 'aarch64')]
        for arch in ('x86_64', 'aarch64'):
            with self.subTest(arch=arch), patch.object(engine.platform, 'machine', return_value=arch):
                selected = engine.selected_release(config, [{'tag_name': 'v5.8.1', 'assets': assets}],
                                                   repository='docker/compose')
                self.assertEqual(selected['name'], f'docker-compose-linux-{arch}')
                self.assertEqual(config['member'], 'docker-compose')


    def test_compose_publishes_command_and_rolls_back_a_failed_upgrade(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            local, system = root / 'local-bin', root / 'system-bin'
            first, second = root / 'first', root / 'second'
            first.mkdir()
            second.mkdir()
            for release, version in ((first, '5.8.1'), (second, '5.8.0')):
                executable = release / 'docker-compose'
                executable.write_text(f'#!/bin/sh\nprintf "Docker Compose version v{version}\\n"\n', encoding='utf-8')
                executable.chmod(0o755)
            with patch.object(engine, 'COMPOSE_LOCAL', local), patch.object(engine, 'COMPOSE_SYSTEM', system):
                engine.activate_compose(root, Path('first'), 'docker-compose', '5.8.1')
                self.assertEqual(local.readlink(), root / 'current/docker-compose')
                self.assertEqual(system.readlink(), local)
                with self.assertRaisesRegex(engine.GithubPackageError, 'compose-version-unverified'):
                    engine.activate_compose(root, Path('second'), 'docker-compose', '5.8.2')
                self.assertEqual((root / 'current').readlink(), Path('first'))
                engine.verify_compose_version('5.8.1')
                system.unlink()
                system.write_text('fichier tiers', encoding='utf-8')
                engine.remove_compose_links(root / 'current/docker-compose')
                self.assertFalse(local.is_symlink())
                self.assertEqual(system.read_text(encoding='utf-8'), 'fichier tiers')

    def test_compose_preserves_diu_or_other_existing_commands(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            local, system = root / 'local-bin', root / 'system-bin'
            local.write_text('copie DIU', encoding='utf-8')
            system.symlink_to(local)
            with patch.object(engine, 'COMPOSE_LOCAL', local), patch.object(engine, 'COMPOSE_SYSTEM', system):
                with self.assertRaisesRegex(engine.GithubPackageError, 'compose-command-conflict'):
                    engine.activate_compose(root, Path('new-release'), 'docker-compose', '5.8.1')
                self.assertFalse((root / 'current').exists())
                self.assertEqual(local.read_text(encoding='utf-8'), 'copie DIU')
                self.assertEqual(system.readlink(), local)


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
            self.exercise_refresh()
            self.exercise_metadata_edit()
        finally:
            with connection.schema_editor() as editor:
                operation.database_backwards('cab_core', editor, after, before)
        self.assertNotIn('devops_github_packages', connection.introspection.table_names())

    def exercise_metadata_edit(self):
        repository = 'example/metadata'
        config = {'name': 'Tool', 'asset': 'tool', 'member': 'bin/application', 'major': None}
        local = {'managed': True, 'version': '2.1.0', 'path': '/managed/tool'}
        receipts = [{'id': 'earlier', 'state': 'completed'}]
        row = GithubPackage.objects.create(repository=repository, data={
            'config': config, 'local': local, 'operations': receipts,
        })
        with patch.object(engine, 'remote_release') as release:
            updated = engine.update_metadata(repository, 'New label', 'tool', 'bin/application', None, 0)
            release.assert_not_called()
        self.assertEqual(updated['metadata_revision'], 1)
        with patch.object(engine, 'remote_release', return_value=None):
            with self.assertRaisesRegex(engine.GithubPackageError, 'asset-unavailable'):
                engine.update_metadata(repository, 'New label', 'tool-v3', 'bin/tool', 3, 1)
        remote = {'name': 'tool-v3', 'version': '3.0.0', 'sha256': 'a' * 64}
        with patch.object(engine, 'remote_release', return_value=remote):
            updated = engine.update_metadata(repository, 'New label', 'tool-v3', 'bin/tool', 3, 1)
        self.assertEqual((updated['major'], updated['asset'], updated['member']), (3, 'tool-v3', 'bin/tool'))
        self.assertEqual(updated['metadata_revision'], 2)
        self.assertEqual((updated['local'], updated['remote']), (local, remote))
        self.assertEqual(updated['operations'], receipts)
        self.assertTrue(updated['refresh_pending'])
        with self.assertRaisesRegex(engine.GithubPackageError, 'metadata-changed'):
            engine.update_metadata(repository, 'Stale', 'tool', 'bin/application', None, 1)
        engine.queue_operation(repository, 'uninstall', 'remove', True, None)
        with self.assertRaisesRegex(engine.GithubPackageError, 'operation-pending'):
            engine.update_metadata(repository, 'Busy', 'tool-v3', 'bin/tool', 3, 2)
        row.refresh_from_db()
        self.assertEqual(row.data['config']['name'], 'New label')

    def exercise_refresh(self):
        repository = 'example/refresh'
        config = {'name': 'Refresh', 'asset': 'opencode-linux-x64.tar.gz', 'major': 2}
        checked_at = timezone.now().isoformat()
        known = {'name': 'opencode-linux-x64.tar.gz', 'tag': 'v2.1.0', 'version': '2.1.0'}
        row = GithubPackage.objects.create(repository=repository, data={
            'config': config, 'checked_at': checked_at, 'remote': known,
            'lookup_revision': engine.LOOKUP_REVISION,
        })
        other = GithubPackage.objects.create(repository='example/untouched', data=row.data)
        with patch.object(engine, 'read_release', return_value=self.fixtures('v2.2.0')[0]) as read, \
                patch.object(engine, 'local_state', return_value=None) as local, \
                patch.object(engine, 'download') as download:
            engine.refresh_row(row)
            read.assert_not_called()
            self.assertEqual(engine.queue_refresh(repository), {'refresh_pending': True})
            self.assertEqual(engine.queue_refresh(repository), {'refresh_pending': True})
            row.refresh_from_db()
            self.assertTrue(engine.public_row(row)['refresh_pending'])
            engine.refresh_row(row)
            read.assert_called_once_with(repository)
            local.assert_called_once_with(row)
            download.assert_not_called()
        row.refresh_from_db()
        current = engine.public_row(row)
        self.assertEqual(current['remote']['version'], '2.2.0')
        self.assertFalse(current['refresh_pending'])
        self.assertNotEqual(current['checked_at'], checked_at)
        self.assertEqual(current['operations'], [])
        other.refresh_from_db()
        self.assertEqual(other.data['checked_at'], checked_at)
        self.assertEqual(other.data['remote'], known)

        engine.queue_refresh(repository)
        row.refresh_from_db()
        with patch.object(engine, 'local_state', return_value=None), \
                patch.object(engine, 'read_release', side_effect=OSError):
            engine.refresh_row(row)
        row.refresh_from_db()
        failed = engine.public_row(row)
        self.assertFalse(failed['refresh_pending'])
        self.assertEqual(failed['remote'], current['remote'])
        self.assertEqual(failed['error'], 'github-package-refresh-unavailable')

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
