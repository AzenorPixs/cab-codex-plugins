"""Qualification du catalogue Flatpak sur une base isolée et un client simulé."""

from importlib import import_module
from types import SimpleNamespace
import subprocess
import unittest
from unittest.mock import patch

from django.db import connection
from django.db.migrations.state import ProjectState

from cab_platform import flatpak_packages as engine
from .models import FlatpakPackage


REAL_ENGINE_STATE = engine.engine_state
REAL_REQUIRE_ACCESS = engine.require_application_access
NOTEPAD = 'com.github.dail8859.NotepadNext'
POSTMAN = 'com.getpostman.Postman'
REF = f'app/{NOTEPAD}/x86_64/stable'
LOCAL = {'version': 'v0.15', 'ref': REF, 'origin': 'flathub', 'commit': 'a' * 64}
REMOTE = {**LOCAL, 'commit': 'b' * 64}


class FlatpakPackageTests(unittest.TestCase):
    def setUp(self):
        for mock in (
            patch.object(engine, 'require_application_access'),
            patch.object(engine, 'engine_state', return_value=('active', {})),
            patch('cab_platform.apt_packages.catalog', return_value=SimpleNamespace(data={})),
        ):
            mock.start()
            self.addCleanup(mock.stop)
        migration = import_module('cab_platform.core.migrations.0097_flatpak_packages').Migration
        self.create, seed = migration.operations
        self.before = ProjectState()
        self.after = self.before.clone()
        self.create.state_forwards('cab_core', self.after)
        with connection.schema_editor() as editor:
            self.create.database_forwards('cab_core', editor, self.before, self.after)
            seed.database_forwards('cab_core', editor, self.after, self.after)
        self.addCleanup(self.reverse_migration)

    def reverse_migration(self):
        with connection.schema_editor() as editor:
            self.create.database_backwards('cab_core', editor, self.after, self.before)
        self.assertNotIn('devops_flatpak_packages', connection.introspection.table_names())

    def row(self):
        return FlatpakPackage.objects.get(pk=NOTEPAD)

    def test_seed_and_refresh_preserve_last_valid_observation(self):
        self.assertEqual(dict(FlatpakPackage.objects.values_list('application', 'data')), {
            NOTEPAD: {'name': 'NotepadNext'}, POSTMAN: {'name': 'Postman'},
        })
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(LOCAL, REMOTE))
        self.assertEqual(engine.queue_refresh(NOTEPAD), {'refresh_pending': True})
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(LOCAL, None, remote_error='offline'))
        current = engine.public_row(self.row())
        self.assertEqual(current['remote'], REMOTE)
        self.assertEqual(current['actions'], ['uninstall'])
        self.assertFalse(current['refresh_pending'])
        self.assertEqual(current['error'], 'offline')

    def test_edit_metadata_preserves_reference_observations_and_receipts(self):
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(LOCAL, REMOTE))
        operation = engine.queue_operation(NOTEPAD, 'uninstall', 'pending', True, LOCAL['commit'], None)
        with self.assertRaisesRegex(engine.FlatpakPackageError, 'operation-pending'):
            engine.update_metadata(NOTEPAD, 'Nouveau nom', 0)
        engine.store_result(NOTEPAD, operation={**operation, 'state': 'failed'})
        receipts = self.row().data['operations']
        with patch.object(engine, 'command') as command:
            with self.assertRaisesRegex(engine.FlatpakPackageError, 'flatpak-name-invalid'):
                engine.update_metadata(NOTEPAD, '  ', 0)
            updated = engine.update_metadata(NOTEPAD, 'Nouveau nom', 0)
        command.assert_not_called()
        self.assertEqual(updated['application'], NOTEPAD)
        self.assertEqual(updated['name'], 'Nouveau nom')
        self.assertEqual(updated['metadata_revision'], 1)
        self.assertEqual((updated['local'], updated['remote']), (LOCAL, REMOTE))
        self.assertEqual(self.row().data['operations'], receipts)
        with self.assertRaisesRegex(engine.FlatpakPackageError, 'flatpak-metadata-changed'):
            engine.update_metadata(NOTEPAD, 'Ancien brouillon', 0)

    def test_update_compares_revisions_and_reuses_receipt(self):
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(LOCAL, REMOTE))
        self.assertEqual(engine.public_row(self.row())['actions'], ['update', 'uninstall'])
        with self.assertRaisesRegex(engine.FlatpakPackageError, 'confirmation-required'):
            engine.queue_operation(NOTEPAD, 'update', 'one', False, LOCAL['commit'], REMOTE['commit'])
        operation = engine.queue_operation(NOTEPAD, 'update', 'one', True, LOCAL['commit'], REMOTE['commit'])
        self.assertEqual(engine.queue_operation(NOTEPAD, 'update', 'one', True, LOCAL['commit'], REMOTE['commit']),
                         operation)
        with self.assertRaisesRegex(engine.FlatpakPackageError, 'operation-pending'):
            engine.queue_operation(NOTEPAD, 'uninstall', 'two', True, LOCAL['commit'], None)
        with patch.object(engine, 'observe', side_effect=[
                engine.Snapshot(LOCAL, REMOTE), engine.Snapshot(REMOTE, None)]), \
                patch.object(engine, 'command') as command:
            engine.perform(self.row(), operation)
        command.assert_called_once_with('update', '--system', '--noninteractive',
                                        f"--commit={REMOTE['commit']}", '--', REF, mutation=True)
        final = engine.public_row(self.row())
        self.assertEqual(final['operations'][0]['history'], ['pending', 'running', 'completed'])
        self.assertEqual(final['local'], REMOTE)

    def test_stale_confirmations_and_external_install_are_refused(self):
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(LOCAL, REMOTE))
        with self.assertRaisesRegex(engine.FlatpakPackageError, 'state-changed'):
            engine.queue_operation(NOTEPAD, 'uninstall', 'stale', True, REMOTE['commit'], None)
        operation = engine.queue_operation(NOTEPAD, 'uninstall', 'one', True, LOCAL['commit'], None)
        with patch.object(engine, 'observe', return_value=engine.Snapshot({**LOCAL, 'origin': 'other'}, None)), \
                patch.object(engine, 'command') as command:
            engine.perform(self.row(), operation)
        command.assert_not_called()
        self.assertEqual(engine.public_row(self.row())['operations'][0]['state'], 'failed')

    def test_targeted_install_and_data_preserving_uninstall(self):
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(None, REMOTE))
        operation = engine.queue_operation(NOTEPAD, 'install', 'one', True, None, REMOTE['commit'])
        with patch.object(engine, 'observe', side_effect=[
                engine.Snapshot(None, REMOTE), engine.Snapshot(REMOTE, None)]), \
                patch.object(engine, 'command') as command:
            engine.perform(self.row(), operation)
        command.assert_called_once_with('install', '--system', '--noninteractive', 'flathub',
                                        '--', REF, mutation=True)
        operation = engine.queue_operation(NOTEPAD, 'uninstall', 'two', True, REMOTE['commit'], None)
        with patch.object(engine, 'observe', side_effect=[
                engine.Snapshot(REMOTE, None), engine.Snapshot(None, None)]), \
                patch.object(engine, 'command') as command:
            engine.perform(self.row(), operation)
        command.assert_called_once_with('uninstall', '--system', '--noninteractive', '--no-related',
                                        '--', REF, mutation=True)
        self.assertIsNone(engine.public_row(self.row())['local'])

    def test_already_absent_is_idempotent_and_uncertain_effect_is_not_replayed(self):
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(LOCAL, REMOTE))
        operation = engine.queue_operation(NOTEPAD, 'uninstall', 'one', True, LOCAL['commit'], None)
        with patch.object(engine, 'observe', return_value=engine.Snapshot(None, None)), \
                patch.object(engine, 'command') as command:
            engine.perform(self.row(), operation)
        command.assert_not_called()
        self.assertEqual(engine.public_row(self.row())['operations'][0]['state'], 'completed')

        operation = engine.queue_operation(NOTEPAD, 'install', 'two', True, None, REMOTE['commit'])
        engine.store_result(NOTEPAD, operation={**operation, 'state': 'running'})
        with patch.object(engine, 'observe', return_value=engine.Snapshot(None, REMOTE)), \
                patch.object(engine, 'apply') as apply:
            engine.run_catalog()
            engine.run_catalog()
        apply.assert_not_called()
        self.assertEqual(engine.public_row(self.row())['operations'][0]['state'], 'unknown')
        self.assertEqual(engine.public_row(self.row())['actions'], [])
        engine.queue_refresh(NOTEPAD)
        with patch.object(engine, 'observe', return_value=engine.Snapshot(REMOTE, REMOTE)):
            engine.run_catalog()
        self.assertEqual(engine.public_row(self.row())['operations'][0]['history'],
                         ['pending', 'running', 'unknown', 'completed'])

    def test_command_output_uses_full_revision_and_exact_reference(self):
        with patch.object(engine, 'command', side_effect=[
                'x86_64\n', 'example.Other/x86_64/stable\tflathub\t1\n'
                f'{REF.removeprefix("app/")}\tflathub\tv0.15\n', LOCAL['commit'] + '\n',
                'flathub\n', f'  Ref: {REF}\n  Version: v0.15\n  Commit: {REMOTE["commit"]}\n',
        ]):
            self.assertEqual(engine.observe(NOTEPAD), engine.Snapshot(LOCAL, REMOTE))

    def test_read_only_row_preserves_last_verified_observation(self):
        engine.store_result(NOTEPAD, snapshot=engine.Snapshot(LOCAL, REMOTE))
        view = engine.public_row(self.row(), writable=False)
        self.assertEqual(view['actions'], [])
        self.assertEqual(view['local'], LOCAL)

    def test_switch_uses_observed_package_and_remote(self):
        remote = {'name': 'flathub', 'url': 'https://dl.flathub.org/repo',
                  'active': True, 'signed': True}
        with patch.object(engine.Path, 'is_file', return_value=True), \
                patch.object(engine.subprocess, 'run', return_value=SimpleNamespace(
                    returncode=0, stdout='installed', stderr='')) as dpkg, \
                patch.object(engine, 'system_remotes', return_value={'flathub': remote}) as remotes:
            self.assertEqual(REAL_ENGINE_STATE()[0], 'active')
            remotes.return_value = {'flathub': {**remote, 'active': False}}
            self.assertEqual(REAL_ENGINE_STATE()[0], 'incomplete')
            remotes.return_value = {'flathub': {**remote, 'url': 'https://example.org/repo'}}
            self.assertEqual(REAL_ENGINE_STATE()[0], 'conflict')
            dpkg.return_value = subprocess.CompletedProcess([], 0, stdout='config-files', stderr='')
            self.assertEqual(REAL_ENGINE_STATE(), ('absent', {}))

    def test_absence_blocks_mutations_before_any_catalogue_access(self):
        with patch.object(engine, 'lock_engine'), \
                patch.object(engine, 'engine_state', return_value=('absent', {})), \
                patch('cab_platform.apt_packages.catalog') as catalog:
            with self.assertRaisesRegex(engine.FlatpakPackageError, 'flatpak-engine-inactive'):
                REAL_REQUIRE_ACCESS()
        catalog.assert_not_called()
