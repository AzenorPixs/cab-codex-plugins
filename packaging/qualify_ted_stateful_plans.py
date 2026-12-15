"""Recette de l’adaptateur TED livré sur deux migrations d’une base isolée."""

from contextlib import contextmanager
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import psycopg
from psycopg import sql

from cab_platform import ted_package, ted_stateful, ted_stateful_cab, ted_stateful_plan
from cab_platform.ted_web import WebDeploymentError

RECIPE = ROOT / ('openspec/changes/archive/2026-12-13-support-ted-stateful-deployments/qualification.py')
spec = importlib.util.spec_from_file_location('stateful_fixture', RECIPE)
fixture_module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(fixture_module)


class LocalAdapter(ted_stateful_cab.CabAdapter):
    def __init__(self, fixture):
        self.fixture = fixture
        self.loaded = self.runtime_files()
        self.restarts = 0

    def database(self, mode, files, plan=None, expected=None, baseline_runtime=None, *, initial_schema=None):
        request = {'mode': mode, 'runtime': files, 'expected': expected,
                   'baseline_runtime': baseline_runtime, 'initial_schema': initial_schema,
                   'application_role': 'trial_app',
                   'migration_role': 'trial_migrate', 'electric_role': 'trial_electric'}
        if plan:
            request.update(migration=plan['migration'], operations=plan['operations'])
        with psycopg.connect(host=str(self.fixture.path), port=self.fixture.pg_port, dbname='postgres') as db:
            return ted_stateful_plan.apply_database(db, request, sql)

    def witness(self):
        return self.database('observe', self.loaded)

    def reload(self):
        self.loaded = self.runtime_files()
        self.restarts += 1


def receipt_scope(operation):
    return {'target': 'cab', 'adapter': 'cab-postgresql', 'operation': operation}


def wait_for_state(controller, operation, state):
    deadline = time.monotonic() + 10
    while True:
        response = controller.dispatch('status', receipt_scope(operation))
        if response['state'] == state:
            return response
        if time.monotonic() >= deadline:
            raise AssertionError(response['state'])
        time.sleep(0.05)


def plan_packet(directory, count, baseline, *operations):
    scope = {'project': 'a' * 64, 'run': f'ted-recipe-{count}', 'generation': 1}
    name = f'900{count}_trial_ted'
    path = ted_stateful_plan.MIGRATION_PATH + name + '.py'
    code = f'# Candidate de recette {count}\n'
    checksum = sha256(code.encode()).hexdigest()
    source = {'source': '1' * 64, 'web': '2' * 64}
    packet = {
        **receipt_scope(ted_stateful_plan.canonical_digest({**scope, **source})),
        **source, 'identity': scope, 'baseline': baseline,
        'files': {path: {'content': code, 'sha256': checksum}},
    }
    approval = directory / (ted_stateful_plan.canonical_digest(scope) + '.json')
    approval.write_text(json.dumps({'identity': scope, 'files': {path: checksum},
                                   'migration': name, 'operations': operations}), encoding='utf-8')
    approval.chmod(0o600)
    return packet


@contextmanager
def local_target(directory, fixture):
    root, approvals, operations = (directory / name for name in ('root', 'plans', 'operations'))
    for path in (root / 'python/cab_platform/core/migrations', approvals):
        path.mkdir(parents=True)
    (root / 'python/cab_platform/core/migrations/initial.py').write_text('# initial\n', encoding='utf-8')
    with patch.object(ted_stateful_cab, 'ROOT', root), patch.object(ted_package, 'OWNER_UID', os.geteuid()), \
            patch.object(ted_stateful_cab, 'APPROVALS', approvals), \
            patch.object(ted_stateful_cab, 'OPERATIONS', operations):
        yield LocalAdapter(fixture), approvals


class Qualification(unittest.TestCase):
    def test_successive_migrations_and_restoration(self):
        with tempfile.TemporaryDirectory(prefix='ted-plan-') as tmp:
            directory = Path(tmp)
            fixture = fixture_module.Fixture(directory)
            with fixture.postgres(), fixture.electric() as electric, local_target(directory, fixture) as target:
                self.exercise(directory, fixture, target, electric)

    def exercise(self, directory, fixture, target, electric):
        fixture.sql("""
            CREATE ROLE trial_app; CREATE ROLE trial_migrate; CREATE ROLE trial_electric;
            GRANT USAGE, CREATE ON SCHEMA public TO trial_migrate;
            GRANT USAGE ON SCHEMA public TO trial_app, trial_electric;
            CREATE TABLE django_migrations (app text, name text, applied timestamptz);
            ALTER TABLE business OWNER TO trial_migrate;
            GRANT SELECT ON business TO trial_app, trial_electric;
        """)
        adapter, approvals = target
        state = directory / 'controller'
        adapters = {('cab', 'cab-postgresql'): (adapter, adapter.fingerprint())}
        controller = ted_stateful.Controller(directory / 'external', state, adapters)
        scope = {'target': 'cab', 'adapter': 'cab-postgresql'}

        first = controller.dispatch('preflight', scope)
        first = {key: first[key] for key in ('runtime', 'schema')}
        create = {'kind': 'create-table', 'table': 'trial_projection', 'primary_key': 'id',
                  'columns': {'id': 'bigint'}, 'electric': True}
        packet = plan_packet(approvals, 1, first, create)
        with self.assertRaisesRegex(WebDeploymentError, 'plan-divergent'):
            controller.dispatch('prepare', {**packet, 'operation': '4' * 64})
        initial = controller.dispatch('prepare', packet)
        self.assertEqual(adapter.witness(), first)
        operation = packet['operation']
        controller.dispatch('apply', receipt_scope(operation))
        self.assertEqual(wait_for_state(controller, operation, 'APPLIED')['schema'], initial['schema'])
        controller.dispatch('complete', receipt_scope(operation))

        next_controller = ted_stateful.Controller(directory / 'external', state, adapters)
        second = next_controller.dispatch('preflight', scope)
        self.assertEqual(second['schema'], initial['schema'])
        second = {key: second[key] for key in ('runtime', 'schema')}
        add = {'kind': 'add-columns', 'table': 'trial_projection',
               'columns': {'lot': 'text'}, 'electric': True}
        packet = plan_packet(approvals, 2, second, add)
        expected = next_controller.dispatch('prepare', packet)
        operation = packet['operation']
        next_controller.dispatch('apply', receipt_scope(operation))
        self.assertEqual(wait_for_state(next_controller, operation, 'APPLIED')['schema'], expected['schema'])
        self.assertEqual(adapter.restarts, 2)

        fixture.sql("INSERT INTO trial_projection VALUES (1, 'C08'); INSERT INTO business VALUES (2)")
        self.assert_electric(electric)
        with self.assertRaisesRegex(WebDeploymentError, 'restore-protected'):
            adapter.database('restore', adapter.runtime_files(),
                             {'migration': '9002_trial_ted', 'operations': [add]}, second)
        self.assertEqual(fixture.sql('SELECT lot FROM trial_projection WHERE id = 1'), 'C08')

        fixture.sql('UPDATE trial_projection SET lot = NULL WHERE id = 1')
        restarted = ted_stateful.Controller(directory / 'external', state, adapters)
        self.assertEqual(restarted.dispatch('status', receipt_scope(operation))['state'], 'APPLIED')
        self.assertEqual(adapter.restarts, 2)
        restarted.dispatch('restore', receipt_scope(operation))
        self.assertEqual(wait_for_state(restarted, operation, 'RESTORED')['schema'], second['schema'])
        restarted.dispatch('complete', receipt_scope(operation))
        self.assertEqual(adapter.restarts, 3)
        self.assertEqual(fixture.sql('SELECT id FROM trial_projection'), '1')
        self.assertEqual(fixture.sql('SELECT id FROM business ORDER BY id'), '1\n2')
        self.exercise_existing_table(directory, fixture, target, electric, state)

    def exercise_existing_table(self, directory, fixture, target, electric, state):
        fixture.sql("""
            CREATE TABLE business_record (id bigint PRIMARY KEY, private_value text, public_label text);
            ALTER TABLE business_record OWNER TO trial_migrate;
            GRANT SELECT ON business_record TO trial_app;
            INSERT INTO business_record VALUES (3, 'valeur métier', 'exemple');
        """)
        adapter, approvals = target
        adapters = {('cab', 'cab-postgresql'): (adapter, adapter.fingerprint())}
        controller = ted_stateful.Controller(directory / 'external', state, adapters)
        initial = adapter.witness()
        add = {'kind': 'add-columns', 'table': 'business_record', 'electric': False,
               'columns': {'calculated_value': 'text', 'manual_value': 'text'},
               'derived_columns': ['calculated_value']}
        projection = {'kind': 'create-table', 'table': 'derived_projection',
                      'primary_key': 'id', 'electric': True, 'derived_projection': True,
                      'columns': {'id': 'bigint', 'public_label': 'text', 'calculated_value': 'text'}}
        for invalid in (
            {**add, 'derived_columns': ['private_value']},
            {**projection, 'electric': False},
            {**projection, 'derived_projection': 'true'},
        ):
            with self.subTest(invalid=invalid), self.assertRaises(WebDeploymentError):
                ted_stateful_plan.validate_operations([invalid])

        packet = plan_packet(approvals, 3, initial, add, projection)
        receipt = receipt_scope(packet['operation'])
        expected = controller.dispatch('prepare', packet)
        self.assertEqual(adapter.witness(), initial)
        controller.dispatch('apply', receipt)
        self.assertEqual(wait_for_state(controller, packet['operation'], 'APPLIED')['schema'],
                         expected['schema'])
        self.assertEqual(fixture.sql("""
            SELECT tablename, ARRAY(SELECT name FROM unnest(attnames) AS name ORDER BY name)::text
              FROM pg_publication_tables
             WHERE pubname = 'electric_publication_default'
               AND tablename IN ('business_record', 'derived_projection')
        """), 'derived_projection|{calculated_value,id,public_label}')
        self.assertEqual(fixture.sql("""
            SELECT has_table_privilege('trial_electric', 'business_record', 'SELECT'),
                   has_column_privilege('trial_electric', 'derived_projection', 'public_label', 'SELECT')
        """), 'f|t')
        fixture.sql("""
            UPDATE business_record SET calculated_value = 'C07', manual_value = 'conserver';
            INSERT INTO derived_projection (id, public_label, calculated_value)
                SELECT id, public_label, calculated_value FROM business_record
        """)
        handle, offset = self.assert_electric(electric, table='derived_projection',
                                              field='calculated_value', value='C07')
        fixture.sql("""
            UPDATE business_record SET calculated_value = 'C08';
            UPDATE derived_projection SET calculated_value = 'C08' WHERE id = 3
        """)
        self.assert_electric(electric, table='derived_projection', field='calculated_value',
                             handle=handle, offset=offset)
        plan = {'migration': '9003_trial_ted', 'operations': [add, projection]}
        with self.assertRaisesRegex(WebDeploymentError, 'schema-divergent'):
            adapter.database('restore', adapter.runtime_files(), plan, initial, initial_schema=initial['schema'])
        with self.assertRaisesRegex(WebDeploymentError, 'restore-protected'):
            adapter.database('restore', adapter.runtime_files(), plan, initial,
                             initial_schema=expected['schema'])
        self.assertEqual(fixture.sql("SELECT manual_value, calculated_value FROM business_record"),
                         'conserver|C08')
        self.assertEqual(fixture.sql("SELECT calculated_value FROM derived_projection"), 'C08')
        fixture.sql("UPDATE business_record SET manual_value = NULL")

        restarted = ted_stateful.Controller(directory / 'external', state, adapters)
        self.assertEqual(restarted.dispatch('status', receipt)['state'], 'APPLIED')
        restarted.dispatch('restore', receipt)
        self.assertEqual(wait_for_state(restarted, packet['operation'], 'RESTORED')['schema'],
                         initial['schema'])
        restarted.dispatch('complete', receipt)
        self.assertEqual(fixture.sql("SELECT id, private_value, public_label FROM business_record"),
                         '3|valeur métier|exemple')
        self.assertEqual(fixture.sql("SELECT to_regclass('derived_projection') IS NULL"), 't')
        self.assertEqual(fixture.sql("SELECT count(*) FROM pg_publication_tables "
                                     "WHERE tablename IN ('business_record', 'derived_projection')"), '0')

    def assert_electric(self, electric, *, table='trial_projection', field='lot', value='C08',
                        offset='-1', handle=None):
        origin, secret = electric
        deadline = time.monotonic() + 12
        params = {'offset': offset, 'table': table, 'secret': secret}
        if handle:
            params['handle'] = handle
        url = origin + '/v1/shape?' + urllib.parse.urlencode(params)
        while True:
            try:
                with urllib.request.urlopen(url, timeout=3) as response:
                    events = json.load(response)
                    next_handle = response.headers.get('electric-handle')
                    next_offset = response.headers.get('electric-offset')
                    if any(event.get('value', {}).get(field) == value for event in events):
                        self.assertTrue(all('private_value' not in event.get('value', {}) for event in events))
                        return next_handle, next_offset
            except urllib.error.HTTPError as error:
                if error.code != 503:
                    raise
            if time.monotonic() >= deadline:
                self.fail(f'Electric ne diffuse pas la valeur attendue pour {table}.{field}')
            time.sleep(0.1)


if __name__ == '__main__':
    unittest.main()
