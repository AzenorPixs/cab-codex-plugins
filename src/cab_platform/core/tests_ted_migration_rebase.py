"""Conservation d'une migration avant report avec une base PostgreSQL isolée."""

from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import psycopg
from psycopg import sql

from cab_platform import ted_migration_retention as retention, ted_package, ted_stateful_plan
from cab_platform.ted_web import WebDeploymentError


class TedMigrationRebaseTests(unittest.TestCase):
    def setUp(self):
        self.name = '9001_trial_retained'
        self.source = ted_stateful_plan.MIGRATION_PATH + self.name + '.py'
        self.relative = self.source.removeprefix('src/')
        self.payload = b'# Attested migration fixture\n'
        self.checksum = sha256(self.payload).hexdigest()
        self.plan = {'migration': self.name, 'files': {self.source: self.checksum}, 'operations': [
            {'kind': 'add-columns', 'table': 'business', 'columns': {'added_value': 'text'}, 'electric': False},
        ]}
        self.record = {'files': {self.source: {'baseline': None, 'current': self.checksum}}}
        self.runtime = {'baseline': {'schema': 'before'}, 'candidate': {'schema': 'after'},
                        'plan': self.plan, 'changes': {
                            'python/' + self.relative: {'before': None, 'after': self.payload.decode()},
                        }}
        self.migration = retention.applied_migration(self.record, self.runtime)

    def test_incomplete_runtime_receipt_is_refused(self):
        self.runtime['changes'] = {}
        with self.assertRaisesRegex(WebDeploymentError, 'migration-unverified'):
            retention.applied_migration(self.record, self.runtime)

    def test_package_keeps_original_bytes_and_repeats_same_intent(self):
        with TemporaryDirectory() as directory:
            self.exercise_package(Path(directory))

    def exercise_package(self, directory):
        root, slot = directory / 'runtime', directory / 'old-point'
        slot.mkdir(mode=0o700)
        official = root / 'python/cab_platform/__init__.py'
        official.parent.mkdir(parents=True)
        official.write_text('# verified package\n')
        target = root / 'python' / self.relative
        target.parent.mkdir(parents=True)
        target.write_bytes(self.payload)
        files = {'cab_platform/__init__.py': sha256(official.read_bytes()).hexdigest()}
        manifest = {'version': '4.30.0', 'payload_sha256': {'python': ted_package.payload_digest(files)}}
        (root / ted_package.MARKER).write_text(json.dumps(manifest))
        with patch.object(ted_package, 'OWNER_UID', os.geteuid()):
            initial = ted_package.observe_installed(root)
            retention.preserve_unowned(root, slot, initial, self.migration,
                                       operation='operation', point={'runtime': 'original-point'})
            installed = ted_package.installed(root)
            self.assertEqual(installed['files'], files)
            self.assertEqual((slot / ('retained-' + self.name + '.py')).read_bytes(), self.payload)
            self.assertFalse(target.exists())
            retention.preserve_unowned(root, slot, installed, self.migration,
                                       operation='operation', point={'runtime': 'original-point'})
            with self.assertRaisesRegex(WebDeploymentError, 'intent-divergent'):
                retention.preserve_unowned(root, slot, installed, self.migration,
                                           operation='other-operation', point={'runtime': 'original-point'})

    def test_database_keeps_data_and_the_original_migration_row(self):
        location = os.environ.get('CAB_TED_RETAINED_TEST_SOCKET')
        if not location:
            self.skipTest('PostgreSQL éphémère requis pour ce contrôle')
        connect = {'host': location, 'port': os.environ['CAB_TED_RETAINED_TEST_PORT'], 'dbname': 'postgres'}
        # Le cluster indépendant est créé par l’atelier du RUN.
        with psycopg.connect(**connect) as db:
            with db.cursor() as cursor:
                cursor.execute("""
                    CREATE ROLE trial_app;
                    CREATE ROLE trial_migrate;
                    CREATE ROLE trial_electric;
                    GRANT USAGE, CREATE ON SCHEMA public TO trial_migrate;
                    GRANT USAGE ON SCHEMA public TO trial_app, trial_electric;
                    CREATE TABLE business(id bigint PRIMARY KEY);
                    ALTER TABLE business OWNER TO trial_migrate;
                    GRANT SELECT ON business TO trial_app, trial_electric;
                    CREATE TABLE django_migrations(app text, name text, applied timestamptz);
                    CREATE PUBLICATION electric_publication_default;
                """)
        before_files = {'python/cab_platform/__init__.py': 'old'}
        changed_files = {**before_files, 'python/' + self.relative: self.checksum}
        upstream_files = {'python/cab_platform/__init__.py': 'new CABU package'}
        roles = {'application_role': 'trial_app', 'migration_role': 'trial_migrate',
                 'electric_role': 'trial_electric'}

        def database(mode, files, plan=None, expected=None, baseline_runtime=None):
            request = {'mode': mode, 'runtime': files, **roles, **(plan or {}),
                       'expected': expected, 'baseline_runtime': baseline_runtime}
            with psycopg.connect(**connect) as db:
                return ted_stateful_plan.apply_database(db, request, sql)

        baseline = database('observe', before_files)
        preview = database('preview', changed_files, self.plan, baseline, before_files)
        applied = database('apply', changed_files, self.plan, preview)
        with psycopg.connect(**connect) as db:
            db.execute("INSERT INTO business VALUES (1, 'donnée préservée')")
            first_receipt = db.execute("SELECT app,name,applied FROM django_migrations").fetchall()
        self.assertEqual(len(first_receipt), 1)
        with patch.object(retention.ted_stateful_cab.CabAdapter, 'database', side_effect=database) as observer:
            retention.observe_acquired(self.migration, applied['schema'],
                                      {k.removeprefix('python/'): v for k, v in upstream_files.items()})
            observer.assert_called_once()
            self.assertEqual(observer.call_args.args[0], 'observe')
        with psycopg.connect(**connect) as db:
            self.assertEqual(db.execute("SELECT app,name,applied FROM django_migrations").fetchall(), first_receipt)
            self.assertEqual(db.execute("SELECT added_value FROM business WHERE id=1").fetchone(),
                             ('donnée préservée',))
        with patch.object(retention.ted_stateful_cab.CabAdapter, 'database', side_effect=database):
            with self.assertRaisesRegex(WebDeploymentError, 'schema-divergent'):
                retention.observe_acquired(self.migration, baseline['schema'],
                                          {k.removeprefix('python/'): v for k, v in upstream_files.items()})
