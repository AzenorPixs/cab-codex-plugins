"""Qualification de la révision active associée au reçu TED."""

import ast
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

DEPLOYED = Path('/usr/lib/cab')
RUNTIME = DEPLOYED / 'python' / 'cab_platform'


class PinsTest(unittest.TestCase):
    def test_archive_attested_and_homonyms(self):
        path = RUNTIME / 'change_catalogue.py'
        original = ast.parse(path.read_text(encoding='utf-8'))
        names = {'directory_identity', 'public_projection'}
        selected = [node for node in original.body if isinstance(node, ast.FunctionDef) and node.name in names]
        scope = {'identity': lambda value: sha256(json.dumps(value).encode()).hexdigest(),
                 'redact': lambda value, **_: value,
                 'datetime': datetime, 'utc': timezone}
        exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), scope)
        project = scope['public_projection']
        date = datetime(2026, 12, 13, tzinfo=timezone.utc)
        record = SimpleNamespace(pk='change-id', identifier='mon-change', catalogue=[], catalogue_hashes={})

        def source(path, inode, archived):
            return {'path': path, 'archived': archived, 'archived_at': date.isoformat() if archived else None,
                    'directory_mtime': 1000000000, 'metadata': {'title': 'Change'},
                    'manifest': {'_directory': {'device': 1, 'inode': inode},
                                 'proposal.md': {'sha256': 'proposal', 'mtime': 1000000000}}}

        active = source('openspec/changes/mon-change', 1, False)
        record.catalogue, record.catalogue_hashes = project(record, [active], date)
        prior = record.catalogue[0]['pin_identity']
        archived = source('openspec/changes/archive/2026-12-13-mon-change', 1, True)
        homonym = source('openspec/changes/archive/2026-12-12-mon-change', 2, True)
        rows, _ = project(record, [archived, homonym], date)
        by_source = {row['source']: row['pin_identity'] for row in rows}
        self.assertEqual(by_source[archived['path']], prior)
        self.assertNotEqual(by_source[homonym['path']], prior)

    def test_installed_api_schema_and_web(self):
        for name in ('core/api.py', 'session_pins.py', 'web_views.py', 'urls.py', 'core/migrations/0088_change_pins.py'):
            path = RUNTIME / name
            compile(path.read_bytes(), str(path), 'exec')
        schema = (RUNTIME / 'core/migrations/0088_change_pins.py').read_text(encoding='utf-8')
        self.assertIn('CREATE TABLE public.change_pin_projection', schema)
        self.assertIn('REPLICA IDENTITY FULL', schema)
        assets = list((DEPLOYED / 'web' / 'assets').glob('*.js'))
        self.assertTrue(any('/api/v1/sync/change-pins' in f.read_text(encoding='utf-8') for f in assets))
        self.assertTrue(any('Désépingler le change' in f.read_text(encoding='utf-8') for f in assets))


if __name__ == '__main__':
    unittest.main(verbosity=2)
