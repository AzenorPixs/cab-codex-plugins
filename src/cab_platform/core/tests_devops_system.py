"""Contrôles de collecte et de persistance sur PostgreSQL isolé."""

from datetime import timedelta
import importlib
import unittest
from unittest.mock import patch

from django.db import connection
from django.db.migrations.state import ProjectState
from django.utils import timezone

from cab_platform import devops_system
from .models import DevOpsInventory


class PackageInventoryTests(unittest.TestCase):
    def test_collection_sources(self):
        with patch.object(devops_system, 'inventory_command',
                          return_value='installed\tpython3:amd64\t3.13\nconfig-files\told:amd64\t1\n'):
            self.assertEqual(devops_system.installed_apt(), [{'name': 'python3:amd64', 'version': '3.13'}])
        with patch.object(devops_system, 'inventory_command',
                          return_value='org.example.App\tx86_64\tstable\t1.2\n') as collect:
            self.assertEqual(devops_system.installed_flatpak(),
                             [{'name': 'org.example.App/x86_64/stable', 'version': '1.2'}])
            self.assertIn('--system', collect.call_args.args)
            self.assertIn('--app', collect.call_args.args)

    def test_migration_and_failed_refresh_preserve_last_snapshot(self):
        migration = importlib.import_module('cab_platform.core.migrations.0095_devops').Migration
        operation = migration.operations[0]
        before = ProjectState()
        after = before.clone()
        operation.state_forwards('cab_core', after)
        with connection.schema_editor() as editor:
            operation.database_forwards('cab_core', editor, before, after)
        try:
            now = timezone.now()
            items = [{'name': 'python3:amd64', 'version': '3.13'}]
            devops_system.record_attempt('apt', now, items)
            connection.close()
            devops_system.record_attempt('apt', now + timedelta(seconds=1), None)
            devops_system.record_attempt('apt', now, [])
            apt = DevOpsInventory.objects.get(category='apt')
            self.assertEqual(apt.inventory, items)
            self.assertEqual(apt.collected_at, now)
            self.assertEqual(apt.source, 'dpkg')
            self.assertTrue(apt.unavailable)
            devops_system.record_attempt('flatpak', now, [])
            empty = DevOpsInventory.objects.get(category='flatpak')
            self.assertEqual(empty.inventory, [])
            self.assertFalse(empty.unavailable)
        finally:
            with connection.schema_editor() as editor:
                operation.database_backwards('cab_core', editor, after, before)
        self.assertNotIn('devops', connection.introspection.table_names())
