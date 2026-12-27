"""Contrôles du catalogue Flatpak sur PostgreSQL isolé."""

from importlib import import_module
import subprocess
import unittest
from unittest.mock import patch

from django.db import connection
from django.db.migrations.state import ProjectState

from cab_platform import flatpak_packages as engine
from .models import FlatpakPackage


APP = 'org.gimp.GIMP'
REVISION = {'ref': f'app/{APP}/x86_64/stable', 'version': '3.0', 'commit': 'a' * 64, 'origin': 'flathub'}


class FlatpakRegistrationTests(unittest.TestCase):
    def setUp(self):
        access = patch.object(engine, 'require_application_access', return_value={
            'example': {'active': True, 'signed': True, 'url': 'https://example.org/repo'},
        })
        access.start()
        self.addCleanup(access.stop)
        migration = import_module('cab_platform.core.migrations.0097_flatpak_packages').Migration
        self.create, seed = migration.operations
        self.before = ProjectState()
        self.after = self.before.clone()
        self.create.state_forwards('cab_core', self.after)
        with connection.schema_editor() as editor:
            self.create.database_forwards('cab_core', editor, self.before, self.after)
            seed.database_forwards('cab_core', editor, self.after, self.after)
        self.addCleanup(self.remove_catalogue)

    def remove_catalogue(self):
        with connection.schema_editor() as editor:
            self.create.database_backwards('cab_core', editor, self.after, self.before)

    def test_records_reference_without_installation(self):
        result = engine.Snapshot(None, REVISION)
        with patch.object(engine, 'observe', return_value=result) as observe, \
                patch.object(engine, 'apply') as apply:
            entry = engine.register(' ' + APP + ' ', ' GIMP ')
        observe.assert_called_once_with(APP, origin='flathub', source_url=None)
        apply.assert_not_called()
        self.assertEqual(entry['name'], 'GIMP')
        self.assertEqual(entry['remote'], REVISION)
        self.assertEqual(entry['actions'], ['install'])
        self.assertTrue(FlatpakPackage.objects.filter(pk='com.getpostman.Postman').exists())

    def test_duplicate_preserves_the_original_entry(self):
        with patch.object(engine, 'observe', return_value=engine.Snapshot(REVISION, REVISION)) as observe:
            engine.register(APP, 'GIMP')
            with self.assertRaisesRegex(engine.FlatpakPackageError, 'flatpak-already-registered'):
                engine.register(APP, 'Nouveau libellé')
        observe.assert_called_once_with(APP, origin='flathub', source_url=None)
        row = FlatpakPackage.objects.get(pk=APP)
        self.assertEqual(row.data['name'], 'GIMP')
        self.assertEqual(engine.public_row(row)['actions'], ['uninstall'])

    def test_malformed_reference_and_unavailable_source_leave_catalogue_intact(self):
        with patch.object(engine, 'observe') as observe:
            with self.assertRaisesRegex(engine.FlatpakPackageError, 'flatpak-application-invalid'):
                engine.register('org.example.App//beta', 'Exemple')
            with self.assertRaisesRegex(engine.FlatpakPackageError, 'flatpak-name-invalid'):
                engine.register(APP, ' ')
        observe.assert_not_called()
        for error in ('flatpak-remote-unavailable', 'flatpak-application-not-found'):
            with self.subTest(error=error), patch.object(
                    engine, 'observe', return_value=engine.Snapshot(None, None, remote_error=error)):
                with self.assertRaisesRegex(engine.FlatpakPackageError, error):
                    engine.register(APP, 'GIMP')
        self.assertEqual(FlatpakPackage.objects.count(), 2)

    def test_remote_ref_not_found_is_distinct_from_an_unavailable_remote(self):
        missing = subprocess.CalledProcessError(
            1, ['flatpak'], stderr=f"error: No such ref '{REVISION['ref']}' in remote flathub\n",
        )
        with patch.object(engine.subprocess, 'run', side_effect=[
                subprocess.CompletedProcess(['remotes'], 0, stdout='flathub\n'), missing]):
            with self.assertRaisesRegex(engine.FlatpakPackageError, 'flatpak-application-not-found'):
                engine.published(REVISION['ref'])

    def test_registration_pins_the_selected_system_origin(self):
        revision = {**REVISION, 'origin': 'example'}
        with patch.object(engine, 'observe', return_value=engine.Snapshot(None, revision)) as observe:
            entry = engine.register(APP, 'GIMP', 'example')
        observe.assert_called_once_with(APP, origin='example', source_url='https://example.org/repo')
        self.assertEqual(entry['origin'], 'example')
        self.assertEqual(FlatpakPackage.objects.get(pk=APP).data['source_url'], 'https://example.org/repo')
