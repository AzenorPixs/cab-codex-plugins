from datetime import datetime, timedelta, timezone
from pathlib import Path
from subprocess import CalledProcessError
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import call, patch

import psycopg
from django.conf import settings
from django.db import connection
from psycopg import sql

from django.test import SimpleTestCase, TestCase

from cab_platform import apt_packages, database_instances as engine
from cab_platform.core.models import DatabaseInstance


CLUSTER = {'major': '17', 'name': 'main', 'owner': 'postgres', 'port': '5433',
           'status': 'online', 'directory': '/var/lib/postgresql/17/main'}


class DatabaseInstanceHostTests(SimpleTestCase):
    def test_cab_protection_matches_the_effective_server_and_port(self):
        cluster = {**CLUSTER, 'status': 'down'}
        with (patch.dict(settings.DATABASES['default'], HOST='127.0.0.1', PORT=5433),
              patch.object(engine, 'configured_listen_addresses', return_value='localhost') as server):
            self.assertTrue(apt_packages.postgres_cluster_serves_cab(cluster))
            self.assertFalse(apt_packages.postgres_cluster_serves_cab({**cluster, 'port': '5434'}))
            server.return_value = '::1'
            self.assertFalse(apt_packages.postgres_cluster_serves_cab(cluster))
            server.return_value = '0.0.0.0'
            self.assertTrue(apt_packages.postgres_cluster_serves_cab(cluster))
        with (patch.dict(settings.DATABASES['default'], HOST='192.0.2.31', PORT=5433),
              patch.object(apt_packages, 'local_address', return_value=False)):
            self.assertFalse(apt_packages.postgres_cluster_serves_cab(cluster))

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
              patch.object(engine, 'query', side_effect=[rows, first, second]) as query,
              patch.object(DatabaseInstance.objects, 'filter') as metadata):
            metadata.return_value.values_list.return_value.first.return_value = None
            result = engine.database_list('17', 'main')
        self.assertEqual([(row['paths'], row['size']) for row in result['databases']], [
            (first, 2048), (second, 4096),
        ])
        self.assertEqual([item.kwargs.get('database') for item in query.call_args_list], [None, 'a', 'b'])


class DatabaseInstancePersistenceTests(TestCase):
    def test_service_lifecycle_is_per_cluster_and_idempotent(self):
        state = dict(CLUSTER)

        def service(_, action):
            state['status'] = 'online' if action == 'start' else 'down'

        with (patch.object(engine, 'resolve', side_effect=lambda *args: dict(state)),
              patch.object(engine, 'uses_cab', return_value=False),
              patch.object(engine, 'occupied', return_value=False),
              patch.object(engine, 'observe', side_effect=lambda row: row),
              patch.object(engine, 'control', side_effect=service) as control):
            self.assertEqual(engine.set_instance_active('17', 'main', False)['status'], 'down')
            self.assertEqual(engine.set_instance_active('17', 'main', False)['status'], 'down')
            self.assertEqual(engine.set_instance_active('17', 'main', True)['status'], 'online')
        self.assertEqual([entry.args[1] for entry in control.call_args_list], ['stop', 'start'])

    def test_service_protection_precedes_systemd(self):
        with (patch.object(engine, 'resolve', return_value=CLUSTER),
              patch.object(engine, 'uses_cab', return_value=True),
              patch.object(engine, 'control') as control):
            with self.assertRaisesRegex(engine.InstanceError, 'database-instance-protected'):
                engine.set_instance_active('17', 'main', False)
        control.assert_not_called()

    def test_creates_the_requested_named_cluster(self):
        requested = {'name': 'recette', 'server': '127.0.0.1', 'port': 5438}
        cluster = {**CLUSTER, 'name': 'recette', 'port': '5438'}
        observed = {'server': '127.0.0.1', 'port': 5438}
        with (patch.object(engine, 'clusters', return_value=[]),
              patch.object(engine, 'occupied', return_value=False) as port,
              patch.object(engine, 'resolve', return_value=cluster),
              patch.object(engine, 'command') as command,
              patch.object(engine, 'control') as control,
              patch.object(engine, 'observe', return_value={'observed': observed})):
            self.assertEqual(engine.create_named_instance('17', requested)['observed'], observed)
        port.assert_called_once_with(5438, skip=None)
        command.assert_called_once_with('/usr/bin/pg_createcluster', '--port', '5438',
                                        '--start-conf', 'auto', '--pgoption', 'listen_addresses=127.0.0.1',
                                        '17', 'recette', timeout=120)
        control.assert_called_once_with(cluster, 'start')

    def test_creation_rejects_duplicate_name_and_occupied_port(self):
        with (patch.object(engine, 'clusters', return_value=[CLUSTER]),
              patch.object(engine, 'occupied', return_value=True),
              patch.object(engine, 'command') as command):
            with self.assertRaisesRegex(engine.InstanceError, 'database-instance-name-exists'):
                engine.create_named_instance('17', {'name': 'main', 'server': '127.0.0.1', 'port': 5436})
            with self.assertRaisesRegex(engine.InstanceError, 'database-instance-port-occupied'):
                engine.create_named_instance('17', {'name': 'test', 'server': '127.0.0.1', 'port': 5433})
        command.assert_not_called()

    def test_cab_cluster_rejects_settings_and_role_mutations_before_side_effects(self):
        for operation, arguments in (
            (engine.update, ('17', 'main', '127.0.0.1', 5434, '127.0.0.1', 5433)),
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

    def test_inventory_handles_implicit_explicit_and_unreadable_addresses(self):
        cases = (
            ('implicit', {'output': '# listen_addresses not found in postgresql.conf\n',
                          'stderr': ''}, 'localhost'),
            ('socket_only', None, ''),
            ('unreadable', {'output': '', 'stderr': 'could not read configuration'}, None),
        )
        for offset, (name, failure, expected_server) in enumerate(cases):
            with self.subTest(cluster=name):
                port = 5433 + offset
                cluster = {**CLUSTER, 'name': name, 'port': str(port),
                           'directory': f'/var/lib/postgresql/17/{name}'}
                endpoint = {'server': 'localhost' if expected_server is None else expected_server,
                            'port': port}
                observed = {**endpoint, 'directory': cluster['directory']}
                with (patch.object(engine, 'clusters', return_value=[cluster]),
                      patch.object(engine.subprocess, 'run') as command,
                      patch.object(engine, 'query', return_value=observed)):
                    if failure:
                        command.side_effect = CalledProcessError(1, engine.CONFIG, **failure)
                    else:
                        command.return_value.stdout = '\n'
                    result, = engine.inventory()
                row = DatabaseInstance.objects.get(pk=f'postgresql-17/{name}')
                settings = None if expected_server is None else endpoint
                self.assertEqual(result['settings'], settings)
                self.assertEqual(row.data['settings'], settings)
                self.assertEqual(result['observed'], endpoint)
                self.assertEqual(row.data['observed'], endpoint)
                self.assertEqual(row.data['last_observed'], endpoint)
                self.assertTrue(row.data['observed_at'])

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


    def test_database_users_and_cab_revocation_on_postgresql(self):
        databases = ('cab_acl_a', 'cab_acl_b')
        roles = ('cab_acl_app', 'cab_acl_member', 'cab_acl_unrelated', 'cab_acl_super', 'cab_acl_owner')
        params = {**connection.get_connection_params(), 'dbname': 'postgres'}
        with psycopg.connect(**params, autocommit=True) as maintenance:
            created_databases = []
            created_roles = []
            try:
                for role in roles:
                    attributes = 'LOGIN SUPERUSER' if role == 'cab_acl_super' else 'LOGIN'
                    maintenance.execute(sql.SQL('CREATE ROLE {} {}').format(
                        sql.Identifier(role), sql.SQL(attributes)))
                    created_roles.append(role)
                for database in databases:
                    maintenance.execute(sql.SQL('CREATE DATABASE {} OWNER cab_acl_owner').format(
                        sql.Identifier(database)))
                    created_databases.append(database)
                maintenance.execute('REVOKE CONNECT ON DATABASE cab_acl_a FROM PUBLIC')
                maintenance.execute('GRANT cab_acl_member TO cab_acl_app')
                maintenance.execute('GRANT CONNECT ON DATABASE cab_acl_a TO cab_acl_member')
                maintenance.execute('GRANT CREATE ON DATABASE cab_acl_b TO cab_acl_unrelated')

                def query(_cluster, statement, **kwargs):
                    with maintenance.cursor() as cursor:
                        cursor.execute(statement)
                        while cursor.description is None:
                            if not cursor.nextset():
                                return None
                        return cursor.fetchone()[0]

                def users():
                    rows = query(CLUSTER, engine.DATABASES)
                    return {row['name']: set(row['users']) & set(roles) for row in rows
                            if row['name'] in databases}

                self.assertEqual(users(), {
                    'cab_acl_a': {'cab_acl_owner', 'cab_acl_app', 'cab_acl_member'},
                    'cab_acl_b': {'cab_acl_owner', 'cab_acl_unrelated'},
                })
                configured = engine.settings.DATABASES['default']
                with (patch.dict(configured, {'NAME': 'cab_acl_a', 'USER': 'cab_acl_app'}),
                      patch.object(engine, 'lock_host'),
                      patch.object(engine, 'resolve', return_value=CLUSTER),
                      patch.object(engine, 'uses_cab', return_value=True),
                      patch.object(engine, 'query', side_effect=query)):
                    engine.change_privilege('17', 'main', 'cab_acl_a', 'cab_acl_unrelated',
                                            'TEMPORARY', True)
                    self.assertIn('cab_acl_unrelated', users()['cab_acl_a'])
                    engine.change_privilege('17', 'main', 'cab_acl_a', 'cab_acl_unrelated',
                                            'TEMPORARY', False)
                    self.assertNotIn('cab_acl_unrelated', users()['cab_acl_a'])
                    with self.assertRaisesRegex(engine.InstanceError, 'cab-privilege-protected'):
                        engine.change_privilege('17', 'main', 'cab_acl_a', 'cab_acl_member',
                                                'CONNECT', False)
                    self.assertIn('cab_acl_app', users()['cab_acl_a'])
                    self.assertIn('cab_acl_unrelated', users()['cab_acl_b'])
            finally:
                for database in reversed(created_databases):
                    maintenance.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(database)))
                for role in reversed(created_roles):
                    maintenance.execute(sql.SQL('DROP ROLE {}').format(sql.Identifier(role)))


class DatabaseInstanceDeletionTests(TestCase):
    def test_maintenance_and_stale_targets_are_refused(self):
        for row, oid, diagnostic in (
            ({'name': 'postgres', 'oid': 5, 'template': False}, 5, 'protected'),
            ({'name': 'template0', 'oid': 4, 'template': True}, 4, 'protected'),
            ({'name': 'template1', 'oid': 1, 'template': True}, 1, 'protected'),
            ({'name': 'recette', 'oid': 25, 'template': False}, 24, 'changed'),
        ):
            with (self.subTest(database=row['name']),
                  patch.object(engine, 'resolve', return_value=CLUSTER),
                  patch.object(engine, 'uses_cab', return_value=False),
                  patch.object(engine, 'query', return_value=row) as query):
                with self.assertRaisesRegex(engine.InstanceError, f'database-instance-database-{diagnostic}'):
                    engine.delete_database('17', 'main', row['name'], oid)
                query.assert_called_once()

    def test_cab_application_database_refuses_all_new_mutations(self):
        row = {'name': 'cab', 'oid': 12, 'template': False, 'owner': 'postgres'}
        with (patch.dict(settings.DATABASES['default'], NAME='cab'),
              patch.object(engine, 'resolve', return_value=CLUSTER),
              patch.object(engine, 'uses_cab', return_value=True),
              patch.object(engine, 'query', return_value=row) as query):
            operations = ((engine.change_devops, (True,)),
                          (engine.change_deletion_protection, (False,)),
                          (engine.change_database_owner, ('postgres', 'recette')),
                          (engine.delete_database, ()))
            for operation, extra in operations:
                with self.assertRaisesRegex(engine.InstanceError, 'database-protected'):
                    operation('17', 'main', 'cab', 12, *extra)
            self.assertEqual(query.call_count, len(operations))
            self.assertTrue(all('SELECT json_build_object' in item.args[1] for item in query.call_args_list))

    def test_devops_survives_observation_and_confirmed_delete_drops_the_same_database(self):
        database = 'cab_test_database_table'
        parameters = {**connection.get_connection_params(), 'dbname': 'postgres'}
        with psycopg.connect(**parameters, autocommit=True) as maintenance:
            name = sql.Identifier(database)
            maintenance.execute(sql.SQL('CREATE DATABASE {}').format(name))
            try:
                def query(cluster, statement, *, database='postgres'):
                    try:
                        with psycopg.connect(**{**parameters, 'dbname': database}, autocommit=True) as target:
                            cursor = target.execute(statement)
                            return cursor.fetchone()[0] if cursor.description else None
                    except psycopg.Error:
                        raise engine.InstanceError('database-instance-command-failed') from None

                oid = maintenance.execute('SELECT oid FROM pg_database WHERE datname = %s', (database,)).fetchone()[0]
                cluster = {**CLUSTER, 'status': 'down'}
                with (patch.object(engine, 'resolve', return_value=cluster),
                      patch.object(engine, 'uses_cab', return_value=False),
                      patch.object(engine, 'query', side_effect=query),
                      patch.object(engine, 'command', return_value='127.0.0.1')):
                    self.assertEqual(engine.change_devops('17', 'main', database, oid, True), {'devops': True})
                    engine.observe(cluster)
                    row = next(item for item in engine.database_list('17', 'main')['databases'] if item['name'] == database)
                    self.assertTrue(row['devops'])
                    with psycopg.connect(**{**parameters, 'dbname': database}):
                        with self.assertRaisesRegex(engine.InstanceError, 'database-instance-drop-refused'):
                            engine.delete_database('17', 'main', database, oid)
                    metadata = DatabaseInstance.objects.get(pk='postgresql-17/main').data
                    self.assertEqual(metadata['devops_databases'], {str(oid): database})
                    self.assertEqual(engine.delete_database('17', 'main', database, oid), {'deleted': True})
                    self.assertIsNone(maintenance.execute('SELECT oid FROM pg_database WHERE datname = %s',
                                                          (database,)).fetchone())
                    self.assertEqual(DatabaseInstance.objects.get(pk='postgresql-17/main').data['devops_databases'], {})
            finally:
                maintenance.execute(sql.SQL('DROP DATABASE IF EXISTS {}').format(name))


class DatabaseInstanceCreationTests(TestCase):
    def test_creates_on_cab_with_selected_rights_and_an_encrypted_inventory_entry(self):
        parameters = {**connection.get_connection_params(), 'dbname': 'postgres'}
        password = r"fixture-only-A7!\x"
        name, role = 'cab_created_database', 'cab_created_login'

        def query(cluster, statement, *, database='postgres'):
            try:
                with psycopg.connect(**{**parameters, 'dbname': database}, autocommit=True) as target:
                    cursor = target.execute(statement)
                    row = cursor.fetchone() if cursor.description else None
                    return row[0] if row is not None else None
            except psycopg.Error:
                raise engine.InstanceError('database-instance-command-failed') from None

        with (psycopg.connect(**parameters, autocommit=True) as maintenance,
              patch.object(engine, 'clusters', return_value=[CLUSTER]),
              patch.object(engine, 'uses_cab', return_value=True),
              patch.object(engine, 'query', side_effect=query),
              patch('cab_platform.forge_settings.crypt_credential', return_value=b'encrypted-fixture') as cipher):
            try:
                result = engine.create_database('17', 'main', name.upper(), role, password,
                                                ['CONNECT', 'TEMPORARY'], True, True)
                self.assertEqual(result['name'], name)
                self.assertTrue(result['devops'])
                self.assertNotIn(password, str(result))
                self.assertEqual(cipher.call_args.args[1], password.encode())
                metadata = DatabaseInstance.objects.get(pk='postgresql-17/main').data
                self.assertEqual(metadata['created_databases'][str(result['oid'])]['ciphertext'],
                                 'encrypted-fixture')
                self.assertNotIn(password, str(metadata))
                self.assertEqual([entry[:4] for entry in engine.devops_inventory()], [('17', 'main', '5433', name)])
                rights = {entry['identifier']: entry['direct']
                          for entry in engine.database_roles('17', 'main', name)['roles']}
                self.assertEqual(rights[role], ['CONNECT', 'CREATE', 'TEMPORARY'])
                self.assertEqual(engine.catalogue_database(CLUSTER, name)['owner'], role)
                application_role = maintenance.execute(
                    "SELECT rolpassword LIKE 'SCRAM-SHA-256$%%' FROM pg_authid WHERE rolname = %s",
                    (role,)).fetchone()
                self.assertEqual(application_role, (True,))
                with self.assertRaisesRegex(engine.InstanceError, 'database-exists'):
                    engine.create_database('17', 'main', name, role, password, [], False)
                with self.assertRaisesRegex(engine.InstanceError, 'role-exists'):
                    engine.create_database('17', 'main', name + '_other', role, password, [], False)
                oid = result['oid']
                with self.assertRaisesRegex(engine.InstanceError, 'manually-protected'):
                    engine.delete_database('17', 'main', name, oid)
                self.assertEqual(engine.change_devops('17', 'main', name, oid, False), {'devops': False})
                self.assertEqual(engine.devops_inventory(), [])
                engine.change_devops('17', 'main', name, oid, True)
                new_owner = role + '_owner'
                maintenance.execute(sql.SQL('CREATE ROLE {} LOGIN').format(sql.Identifier(new_owner)))
                self.assertEqual(engine.change_database_owner('17', 'main', name, oid, role, new_owner),
                                 {'owner': new_owner})
                self.assertEqual(engine.database_roles('17', 'main', name)['owner'], new_owner)
                with self.assertRaisesRegex(engine.InstanceError, 'owner-changed'):
                    engine.change_database_owner('17', 'main', name, oid, role, 'postgres')
                databases = engine.database_list('17', 'main')['databases']
                created = next(database for database in databases if database['name'] == name)
                self.assertTrue(created['settings_editable'])
                self.assertEqual(created['deletion_protection'], 'manual')
                self.assertIn(new_owner, created['users'])
                self.assertNotIn('postgres', created['users'])
                self.assertNotIn(password, str(databases))
                with patch.object(engine, 'activate_database', side_effect=engine.InstanceError('fixture')):
                    with self.assertRaisesRegex(engine.InstanceError, 'create-failed'):
                        engine.create_database('17', 'main', name + '_failed', role + '_failed',
                                               password, ['CONNECT'], True)
                self.assertIsNone(engine.catalogue_database(CLUSTER, name + '_failed'))
                self.assertEqual([entry[:4] for entry in engine.devops_inventory()], [('17', 'main', '5433', name)])
                staged = maintenance.execute("SELECT datname FROM pg_database WHERE starts_with(datname, %s)",
                                             (engine.STAGING_PREFIX,)).fetchall()
                self.assertEqual(staged, [])
                unmarked = engine.create_database('17', 'main', name + '_unmarked', role + '_unmarked',
                                                   password, ['CONNECT'], False)
                self.assertFalse(unmarked['devops'])
                self.assertFalse(unmarked['protect_deletion'])
                self.assertEqual([entry[:4] for entry in engine.devops_inventory()], [('17', 'main', '5433', name)])
                self.assertEqual(engine.change_deletion_protection('17', 'main', name, oid, False),
                                 {'protect_deletion': False})
                self.assertEqual(engine.delete_database('17', 'main', name, oid), {'deleted': True})
                self.assertIsNone(engine.catalogue_database(CLUSTER, name))
                self.assertEqual(engine.devops_inventory(), [])
                self.assertTrue(maintenance.execute('SELECT EXISTS (SELECT 1 FROM pg_roles WHERE rolname=%s)',
                                                    (new_owner,)).fetchone()[0])
            finally:
                for database in [name, name + '_unmarked']:
                    maintenance.execute(sql.SQL('DROP DATABASE IF EXISTS {}').format(sql.Identifier(database)))
                for created_role in [role, role + '_unmarked', role + '_owner']:
                    maintenance.execute(sql.SQL('DROP ROLE IF EXISTS {}').format(sql.Identifier(created_role)))

    def test_changed_inventory_publishes_general_model_before_project_refresh(self):
        from cab_platform import devops_template, project_template_sync, project_templates
        from cab_platform.devops_settings import DevopsDatabase

        now = datetime.now(timezone.utc)
        inventory = [DevopsDatabase('17', 'cab', '5432', 'cab_fixture_database', '17.12', '127.0.0.1')]
        with (TemporaryDirectory() as root,
              patch.object(project_templates, 'STATE', Path(root)),
              patch.object(engine, 'devops_inventory', return_value=[]) as collect,
              patch('cab_platform.paths.config', return_value={}),
              patch('cab_platform.projects.project_values', return_value={}),
              patch('cab_platform.projects.project_accounts', return_value=(None, None)),
              patch.object(project_templates, 'publish_catalogue') as publish,
              patch.object(devops_template, 'render', side_effect=lambda *args, database_inventory:
                           '# DEVOPS.md\nVersion : 0.9\n\n' +
                           (devops_template.postgresql_section(database_inventory) if database_inventory else ''))):
            template_path = project_templates.generated_devops_path()
            devops_template.regenerate(now, automatic=True)
            publish.reset_mock()
            self.assertIsNone(devops_template.regenerate(now, automatic=True))
            publish.assert_not_called()
            collect.return_value = inventory
            document = devops_template.regenerate(now, automatic=True)
            self.assertIn('cab_fixture_database', template_path.read_text())
            publish.assert_called_once_with(project_templates.DEVOPS, document)
            self.assertIsNone(devops_template.regenerate(now, automatic=True))
            for project_id in ('fixture-a', 'fixture-b'):
                project = SimpleNamespace(pk=project_id)
                with (patch.object(devops_template, 'generate_project_report',
                                   side_effect=lambda project, base, reference: base),
                      patch.object(project_template_sync, 'write_document', return_value=True) as write):
                    observed = project_template_sync.reconcile_devops(project, document, None, {}, False)
                    self.assertEqual(observed['reference_sha256'], document['sha256'])
                    self.assertIn('cab_fixture_database', write.call_args.args[2])
            collect.return_value = []
            removed = devops_template.regenerate(now, automatic=True)
            self.assertNotIn('cab_fixture_database', removed['content'])
            self.assertNotEqual(removed['sha256'], document['sha256'])
