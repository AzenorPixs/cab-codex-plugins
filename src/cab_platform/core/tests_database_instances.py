from unittest.mock import call, patch

from django.test import SimpleTestCase, TestCase

from cab_platform import database_instances as engine
from cab_platform.core.models import DatabaseInstance


CLUSTER = {'major': '17', 'name': 'main', 'owner': 'postgres', 'port': '5433',
           'status': 'online', 'directory': '/var/lib/postgresql/17/main'}


class DatabaseInstanceHostTests(SimpleTestCase):
    def test_selects_first_port_after_consecutive_listeners(self):
        with patch.object(engine, 'occupied', side_effect=[True, True, False]) as occupied:
            self.assertEqual(engine.available_port(), 5434)
        self.assertEqual(occupied.call_args_list, [call(port, skip=None) for port in range(5432, 5435)])

    def test_conflict_precedes_any_configuration_change(self):
        with (patch.object(engine, 'uses_cab', return_value=False),
              patch.object(engine, 'command', return_value='127.0.0.1'),
              patch.object(engine, 'occupied', return_value=True),
              patch.object(engine, 'configure') as configure):
            with self.assertRaisesRegex(engine.InstanceError, 'database-instance-port-occupied'):
                engine.switch(CLUSTER, '127.0.0.1', 5432)
        configure.assert_not_called()

    def test_failed_restart_restores_original_port_and_server(self):
        restored = {'settings': {'server': '127.0.0.1', 'port': 5433}, 'observed': {'port': 5433}}
        with (patch.object(engine, 'command', return_value='127.0.0.1'),
              patch.object(engine, 'occupied', return_value=False),
              patch.object(engine, 'uses_cab', return_value=False),
              patch.object(engine.socket, 'socket') as bind,
              patch.object(engine, 'configure') as configure,
              patch.object(engine, 'control', side_effect=[engine.InstanceError('restart'), None]) as control,
              patch.object(engine, 'resolve', return_value=CLUSTER),
              patch.object(engine, 'observe', return_value=restored)):
            with self.assertRaisesRegex(engine.InstanceError, 'database-instance-switch-restored'):
                engine.switch(CLUSTER, '127.0.0.1', 5434)
        bind.return_value.__enter__.return_value.bind.assert_called_once_with(('127.0.0.1', 0))
        self.assertEqual(configure.call_args_list, [
            call(CLUSTER, 'listen_addresses', '127.0.0.1'), call(CLUSTER, 'port', 5434),
            call(CLUSTER, 'listen_addresses', '127.0.0.1'), call(CLUSTER, 'port', 5433),
        ])
        self.assertEqual(control.call_args_list, [call(CLUSTER, 'restart')] * 2)

    def test_per_database_paths_and_sizes_are_preserved(self):
        rows = [
            {'name': 'a', 'oid': 16384, 'size': 2048, 'connectable': True, 'tablespace': 'pg_default'},
            {'name': 'b', 'oid': 16385, 'size': 4096, 'connectable': True, 'tablespace': 'other'},
        ]
        first = ['/var/lib/postgresql/17/main/base/16384']
        second = ['/var/lib/postgresql/17/main/pg_tblspc/4000/PG_17_202406281/16385']
        with (patch.object(engine, 'resolve', return_value=CLUSTER),
              patch.object(engine, 'query', side_effect=[rows, first, second]) as query):
            result = engine.database_list('17', 'main')
        self.assertEqual([(row['paths'], row['size']) for row in result['databases']], [
            (first, 2048), (second, 4096),
        ])
        self.assertEqual([item.kwargs.get('database') for item in query.call_args_list], [None, 'a', 'b'])


class DatabaseInstancePersistenceTests(TestCase):
    def test_cab_cluster_rejects_all_instance_mutations_before_side_effects(self):
        for operation, arguments in (
            (engine.update, ('17', 'main', '127.0.0.1', 5434, '127.0.0.1', 5433)),
            (engine.change_privilege, ('17', 'main', 'other', 'fixture', 'CONNECT', True)),
            (engine.change_role, ('17', 'main', 'fixture', 'other', None)),
        ):
            with (self.subTest(operation=operation.__name__),
                  patch.object(engine, 'lock_host'),
                  patch.object(engine, 'resolve', return_value=CLUSTER),
                  patch.object(engine, 'uses_cab', return_value=True),
                  patch.object(engine, 'observe') as observe,
                  patch.object(engine, 'query') as query,
                  patch.object(engine, 'configure') as configure):
                self.assertTrue(engine.public(CLUSTER, {})['protected'])
                with self.assertRaisesRegex(engine.InstanceError, 'database-instance-protected'):
                    operation(*arguments)
                observe.assert_not_called()
                query.assert_not_called()
                configure.assert_not_called()

    def test_observation_is_persisted_by_cluster(self):
        observed = {'server': '127.0.0.1', 'port': 5433, 'directory': CLUSTER['directory']}
        with (patch.object(engine, 'command', return_value='127.0.0.1'),
              patch.object(engine, 'query', return_value=observed)):
            result = engine.observe(CLUSTER)
        row = DatabaseInstance.objects.get(pk='postgresql-17/main')
        self.assertEqual(row.data['observed'], {'server': '127.0.0.1', 'port': 5433})
        self.assertEqual(result['observed_at'], row.data['observed_at'])

    def test_privilege_revocation_targets_the_database_only(self):
        with (patch.object(engine, 'lock_host'),
              patch.object(engine, 'resolve', return_value=CLUSTER),
              patch.object(engine, 'uses_cab', return_value=False),
              patch.object(engine, 'target_role'),
              patch.object(engine, 'query') as query,
              patch.object(engine, 'database_roles')):
            engine.change_privilege('17', 'main', 'testing', 'fixture', 'CONNECT', False)
        query.assert_called_once_with(CLUSTER, 'REVOKE CONNECT ON DATABASE "testing" FROM "fixture"')

    def test_role_rename_uses_a_quoted_identifier(self):
        with (patch.object(engine, 'lock_host'),
              patch.object(engine, 'resolve', return_value=CLUSTER),
              patch.object(engine, 'uses_cab', return_value=False),
              patch.object(engine, 'target_role'),
              patch.object(engine, 'query') as query):
            result = engine.change_role('17', 'main', 'fixture', 'fixture"new', None)
        self.assertEqual(result, {'identifier': 'fixture"new'})
        self.assertIn('ALTER ROLE "fixture" RENAME TO "fixture""new"', query.call_args.args[1])
