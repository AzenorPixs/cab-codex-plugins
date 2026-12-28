"""Qualification sur un cluster PostgreSQL et un Electric temporaires."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

SOURCE = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(SOURCE), '/usr/lib/cab/python-vendor']

from cab_platform import bootstrap, maintenance, postgresql, service
from cab_platform.core import database_roles
from cab_platform.core.database_roles import UNIFIED_ROLE_SQL

PG_BIN = Path('/usr/lib/postgresql/17/bin')
ELECTRIC_ROOT = '/usr/lib/cab/electric'
APP_PASSWORD = 'temporary-test-app'
ELECTRIC_PASSWORD = 'temporary-test-electric'
ADMIN_PASSWORD = 'temporary-test-admin'
SHAPE_SECRET = 'temporary-test-shape-secret-for-isolated-electric'


def available_port():
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        return listener.getsockname()[1]


class PostgreSQLAccountTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix='cab-single-account-')))
        self.sock, self.port = self.start_postgres(self.root / 'source', 'postgres')

    def start_postgres(self, directory, administrator):
        socket_dir = directory / 'socket'
        socket_dir.mkdir(parents=True)
        data_dir = directory / 'postgres'
        port = available_port()
        self.pg('initdb', '-D', data_dir, '-U', administrator, '--auth-local=trust',
                '--auth-host=scram-sha-256', '--locale=C', '--encoding=UTF8')
        self.pg('pg_ctl', '-D', data_dir, '-l', directory / 'postgres.log', '-w', 'start', '-o',
                f'-h 127.0.0.1 -p {port} -k {socket_dir} -c wal_level=logical')
        self.addCleanup(self.pg, 'pg_ctl', '-D', data_dir, '-m', 'fast', '-w', 'stop')
        return socket_dir, port

    def pg(self, executable, *args, **kwargs):
        return subprocess.run([PG_BIN / executable, *args], text=True, capture_output=True,
                              check=True, timeout=100, **kwargs).stdout

    def sql(self, port, statement, database='postgres'):
        self.assertEqual(port, self.port)
        return self.pg('psql', '-XAtq', '-v', 'ON_ERROR_STOP=1', '-h', self.sock, '-p', str(port),
                       '-U', 'postgres', '-d', database, input=statement).strip()

    def test_bootstrap_creates_cab_and_resumes_a_previous_bootstrap(self):
        self.sql(self.port, f"ALTER ROLE postgres PASSWORD '{ADMIN_PASSWORD}';")
        environment = dict(os.environ, CAB_CONFIG=str(self.root / 'cab.json'),
                           CAB_STATE_DIR=str(self.root / 'state'),
                           DJANGO_SETTINGS_MODULE='cab_platform.settings',
                           PYTHONPATH=os.pathsep.join((str(SOURCE), '/usr/lib/cab/python-vendor')),
                           CAB_POSTGRES_ADMIN_DSN=f'postgresql://postgres:{ADMIN_PASSWORD}@127.0.0.1:{self.port}/postgres')
        program = '''
import django
from cab_platform.bootstrap import initialize
from cab_platform.paths import secret

django.setup()
status = initialize({"username": "admin", "password": "temporary-test", "database_port": PORT},
                    secret("bootstrap-token"))
assert status["initialized"], status
'''.replace('PORT', str(self.port))
        result = subprocess.run([sys.executable, '-c', program], env=environment,
                                capture_output=True, text=True, timeout=130)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sql(self.port, UNIFIED_ROLE_SQL), 't')
        self.assertGreater(int(self.sql(self.port, 'SELECT count(*) FROM django_migrations', 'cab')), 100)
        self.assertEqual(json.loads((self.root / 'cab.json').read_text())['database_user'], 'cab')
        self.assertEqual(self.sql(self.port, "SELECT count(*) FROM pg_roles WHERE rolname='cab_app'"), '0')
        self.assertEqual(self.sql(self.port, """
            SELECT pubowner::regrole FROM pg_publication WHERE pubname = 'electric_publication_default'
        """, 'cab'), 'cab')

        self.sql(self.port, 'ALTER ROLE cab RENAME TO cab_app;')
        config_path = self.root / 'cab.json'
        cfg = json.loads(config_path.read_text())
        cfg.update(database_user='cab_app', initialized=False, initializing=True)
        postgresql.atomic_json(config_path, cfg)
        result = subprocess.run([sys.executable, '-c', program], env=environment,
                                capture_output=True, text=True, timeout=130)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(config_path.read_text())['database_user'], 'cab')
        self.assertEqual(self.sql(self.port, UNIFIED_ROLE_SQL), 't')

    def test_conversion_keeps_ownership_data_backup_and_electric_slot(self):
        self.verify_conversion(legacy=True)

    def test_rename_keeps_role_oid_and_resumes_after_configuration_write_fails(self):
        self.verify_conversion(legacy=False)

    def setup_previous_installation(self, *, legacy):
        if legacy:
            self.sql(self.port, f"""
                CREATE ROLE cab_owner;
                CREATE ROLE cab_migrate LOGIN;
                CREATE ROLE cab_electric LOGIN REPLICATION PASSWORD '{ELECTRIC_PASSWORD}';
                CREATE ROLE cab_app LOGIN PASSWORD '{APP_PASSWORD}';
                GRANT cab_owner TO cab_migrate;
                CREATE DATABASE cab OWNER cab_owner;
            """)
            database_owner, table_owner, electric_role = 'cab_owner', 'cab_migrate', 'cab_electric'
            electric_password = ELECTRIC_PASSWORD
        else:
            self.sql(self.port, f"""
                CREATE ROLE cab_app LOGIN REPLICATION PASSWORD '{APP_PASSWORD}';
                CREATE ROLE cab_electric NOLOGIN;
                CREATE DATABASE cab OWNER cab_app;
            """)
            database_owner = table_owner = electric_role = 'cab_app'
            electric_password = APP_PASSWORD
        self.sql(self.port, f"""
            ALTER ROLE {electric_role} IN DATABASE cab SET lc_messages TO 'C';
        """)
        if legacy:
            self.sql(self.port, 'GRANT CREATE ON SCHEMA public TO cab_migrate;', 'cab')
        self.sql(self.port, f"""
            SET ROLE {table_owner};
            CREATE TABLE projection (id int PRIMARY KEY, label text, hidden text);
            ALTER TABLE projection REPLICA IDENTITY FULL;
            CREATE TABLE limited_projection (id int PRIMARY KEY, label text, hidden text);
            INSERT INTO projection VALUES (1, 'avant', 'interne');
            GRANT SELECT ON projection TO {electric_role};
            RESET ROLE;
            CREATE PUBLICATION electric_publication_default FOR TABLE projection;
            CREATE PUBLICATION limited_publication FOR TABLE limited_projection (id, label);
            GRANT CREATE ON DATABASE cab TO {electric_role};
            ALTER PUBLICATION electric_publication_default OWNER TO {electric_role};
            ALTER PUBLICATION limited_publication OWNER TO {electric_role};
        """, 'cab')
        if legacy:
            self.sql(self.port, 'REVOKE CREATE ON DATABASE cab FROM cab_electric;')
        return database_owner, table_owner, electric_role, electric_password

    def convert_with_delayed_disconnect(self, port, statement, database='postgres'):
        if 'ALTER ROLE cab_app RENAME TO cab;' not in statement:
            return self.sql(port, statement, database)

        import psycopg
        with ThreadPoolExecutor(max_workers=1) as executor:
            with psycopg.connect(host='127.0.0.1', port=port, dbname='cab',
                                 user='cab_app', password=APP_PASSWORD) as residual:
                result = executor.submit(self.sql, port, statement, database)
                deadline = time.monotonic() + 10
                while self.sql(port, "SELECT count(*) FROM pg_stat_activity WHERE wait_event = 'PgSleep'") == '0':
                    if result.done():
                        result.result()
                        self.fail('La conversion a terminé avant la fermeture de la connexion.')
                    self.assertLess(time.monotonic(), deadline, 'Attente PostgreSQL non observée.')
                    time.sleep(0.05)
                self.assertEqual(residual.execute('SELECT current_user').fetchone(), ('cab_app',))
            return result.result(timeout=5)

    def verify_conversion(self, *, legacy):
        database_owner, table_owner, electric_role, electric_password = self.setup_previous_installation(legacy=legacy)
        role_oid = self.sql(self.port, "SELECT oid FROM pg_roles WHERE rolname='cab_app'")
        cfg = {'initialized': True, 'database': 'cab', 'database_host': '127.0.0.1',
               'database_port': self.port, 'database_user': 'cab_app', 'database_password': APP_PASSWORD,
               'electric_port': available_port(), 'electric_secret': SHAPE_SECRET,
               'postgresql': postgresql.reference(17, self.port)}
        if legacy:
            cfg.update(migrator_user='cab_migrate', migrator_password='temporary-unused',
                       electric_user=electric_role, electric_password=electric_password)
        with self.electric({**cfg, 'database_user': electric_role, 'database_password': electric_password}):
            headers, snapshot = self.shape(cfg, offset='-1')
            self.assertTrue(any(row.get('value', {}).get('label') == 'avant' for row in snapshot))
        slot = self.sql(self.port, """
            SELECT slot_name, restart_lsn FROM pg_replication_slots WHERE database = 'cab'
        """)
        self.assertIn('electric_slot_default', slot)
        publication_query = """
            SELECT pubname, tablename, attnames FROM pg_publication_tables ORDER BY pubname
        """
        publications = self.sql(self.port, publication_query, 'cab')
        self.assertEqual(publications, 'electric_publication_default|projection|{id,label,hidden}\n'
                                       'limited_publication|limited_projection|{id,label}')

        config_path = self.root / 'cab.json'
        postgresql.atomic_json(config_path, cfg)
        rollback_state = self.root / 'rollback-state'
        run_process = subprocess.run
        dump_command = ['/usr/sbin/runuser', '-u', 'postgres', '--', str(PG_BIN / 'pg_dumpall'),
                        '-h', '/var/run/postgresql', '-p', str(self.port)]

        def use_isolated_socket(argv, **kwargs):
            if argv == dump_command:
                # The sandbox owns this cluster. No switch to the system postgres user is needed.
                argv = [PG_BIN / 'pg_dumpall', '-U', 'postgres', '-h', self.sock, '-p', str(self.port)]
            return run_process(argv, **kwargs)

        atomic_json = postgresql.atomic_json

        def interrupt_config(path, value):
            if path == config_path:
                raise OSError('fixture-config-interrupted')
            atomic_json(path, value)

        conversion_sql = self.sql if legacy else self.convert_with_delayed_disconnect
        with patch.object(postgresql, 'sql', conversion_sql), patch.object(postgresql, 'CONFIG', config_path), \
                patch.object(postgresql, 'STATE', rollback_state), \
                patch.object(subprocess, 'run', side_effect=use_isolated_socket) as processes:
            if not legacy:
                with patch.object(postgresql, 'atomic_json', side_effect=interrupt_config), \
                        self.assertRaisesRegex(OSError, 'fixture-config-interrupted'):
                    postgresql.convert_account(cfg)
                self.assertEqual(json.loads(config_path.read_text())['database_user'], 'cab_app')
                self.assertEqual(self.sql(self.port, UNIFIED_ROLE_SQL), 't')
            converted = postgresql.convert_account(cfg)
            self.assertEqual(postgresql.convert_account(cfg), converted)
            self.assertEqual(postgresql.convert_account(converted), converted)
            self.assertEqual(sum(call.args[0] == dump_command for call in processes.call_args_list), 1)
        for key in ('migrator_user', 'migrator_password', 'electric_user', 'electric_password'):
            self.assertNotIn(key, converted)
        self.assertEqual(converted['database_user'], 'cab')
        self.assertEqual(self.sql(self.port, "SELECT oid FROM pg_roles WHERE rolname='cab'"), role_oid)
        self.assertEqual(self.sql(self.port, "SELECT count(*) FROM pg_roles WHERE rolname='cab_app'"), '0')
        self.assertEqual(self.sql(self.port, UNIFIED_ROLE_SQL), 't')
        self.assertEqual(self.sql(self.port, "SELECT relowner::regrole FROM pg_class WHERE oid='projection'::regclass", 'cab'), 'cab')
        self.assertEqual(self.sql(self.port, "SELECT DISTINCT pubowner::regrole FROM pg_publication", 'cab'), 'cab')
        self.assertEqual(self.sql(self.port, publication_query, 'cab'), publications)
        self.assertEqual(self.sql(self.port, """
            SELECT slot_name, restart_lsn FROM pg_replication_slots WHERE database = 'cab'
        """), slot)

        import psycopg
        with psycopg.connect(host='127.0.0.1', port=self.port, dbname='cab',
                             user='cab', password=APP_PASSWORD) as connection:
            connection.execute('CREATE TABLE owner_check (id int)')
            connection.execute('ALTER TABLE owner_check ADD COLUMN label text')
            connection.execute('DROP TABLE owner_check')
            connection.execute("INSERT INTO projection VALUES (2, 'après', 'interne')")
        with self.electric(converted):
            _, changes = self.shape(converted, expected_label='après', handle=headers['electric-handle'],
                                    offset=headers['electric-offset'])
            self.assertTrue(any(row.get('value', {}).get('label') == 'après' for row in changes))
            self.assertFalse(any('hidden' in row.get('value', {}) for row in changes))
        backup = self.root / 'backup-output'
        private_state = self.root / 'private-state'
        private_state.mkdir()
        with patch.object(maintenance, 'config', return_value=converted), \
                patch.object(maintenance, 'STATE', private_state), patch.object(maintenance.os, 'getuid', return_value=0):
            maintenance.backup(backup)
        self.sql(self.port, 'CREATE DATABASE cab_restore OWNER cab;')
        self.pg('pg_restore', '-h', self.sock, '-p', str(self.port), '-U', 'cab',
                '--no-owner', '--no-privileges', '-d', 'cab_restore', backup / 'cab.dump')
        self.assertEqual(self.sql(self.port, 'SELECT count(*) FROM projection', 'cab_restore'), '2')

        rollback = rollback_state / 'postgresql-migrations' / 'before-account-rename'
        self.assertTrue(json.loads((rollback / 'cab.json').read_text()) == cfg)
        self.check_previous_restore(rollback / 'cluster.sql', (database_owner, table_owner, electric_role),
                                    electric_password)

    def check_previous_restore(self, dump_path, owners, electric_password):
        restoration_user = 'postgres'
        socket_dir, port = self.start_postgres(self.root / 'rollback', restoration_user)
        args = ['-XAtq', '-v', 'ON_ERROR_STOP=1', '-h', socket_dir, '-p', str(port), '-U', restoration_user]
        dump = dump_path.read_text(encoding='utf-8')
        initial_role_creation = '\nCREATE ROLE postgres;\n'
        self.assertEqual(dump.count(initial_role_creation), 1)
        try:
            self.pg('psql', *args, '-d', 'postgres',
                    input=dump.replace(initial_role_creation, '\n', 1))
        except subprocess.CalledProcessError as error:
            # Keep the error summary, which excludes SQL lines from the private dump.
            summary = next((line for line in error.stderr.splitlines() if 'ERROR:' in line), '')
            self.fail(f'Restauration PostgreSQL refusée ({error.returncode}). {summary}')
        self.assertEqual(self.pg('psql', *args, '-d', 'cab', '-c', """
            SELECT d.datdba::regrole, c.relowner::regrole, p.pubowner::regrole
            FROM pg_database d, pg_class c, pg_publication p
            WHERE d.datname = 'cab' AND c.oid = 'projection'::regclass
              AND p.pubname = 'electric_publication_default'
        """).strip(), '|'.join(owners))

        import psycopg
        with psycopg.connect(host='127.0.0.1', port=port, dbname='cab', user=owners[-1],
                             password=electric_password) as connection:
            self.assertEqual(connection.execute('SELECT label FROM projection').fetchall(), [('avant',)])

    def test_persistent_session_preserves_role_and_slot_until_retry(self):
        import psycopg

        self.setup_previous_installation(legacy=False)
        cfg = {'initialized': True, 'database': 'cab', 'database_host': '127.0.0.1',
               'database_port': self.port, 'database_user': 'cab_app', 'database_password': APP_PASSWORD}
        config_path = self.root / 'cab.json'
        postgresql.atomic_json(config_path, cfg)
        self.sql(self.port, "SELECT pg_create_logical_replication_slot('electric_slot_default', 'pgoutput')", 'cab')
        slot_query = "SELECT slot_name, restart_lsn FROM pg_replication_slots WHERE database = 'cab'"
        slot_before = self.sql(self.port, slot_query)
        role_query = "SELECT oid FROM pg_roles WHERE rolname = current_user"
        run_process = subprocess.run

        def use_isolated_psql(argv, **kwargs):
            if argv[:5] == ['/usr/sbin/runuser', '-u', 'postgres', '--', '/usr/bin/psql']:
                argv = [PG_BIN / 'psql', *argv[5:], '-U', 'postgres']
                argv[argv.index('-h') + 1] = self.sock
            return run_process(argv, **kwargs)

        with patch.object(subprocess, 'run', side_effect=use_isolated_psql), \
                patch.object(database_roles, 'ACCOUNT_SESSION_DRAIN_SECONDS', 1), \
                patch.object(postgresql, 'CONFIG', config_path), \
                patch.object(postgresql, 'preserve_account_backup'):
            with psycopg.connect(host='127.0.0.1', port=self.port, dbname='cab',
                                 user='cab_app', password=APP_PASSWORD, autocommit=True) as residual:
                previous_oid = residual.execute(role_query).fetchone()[0]
                with self.assertRaisesRegex(bootstrap.BootstrapError, '^postgres-cab-legacy-account-in-use$'):
                    postgresql.convert_account(cfg)
                self.assertEqual(residual.execute(role_query).fetchone(), (previous_oid,))
                self.assertEqual(json.loads(config_path.read_text())['database_user'], 'cab_app')
                self.assertEqual(self.sql(self.port, "SELECT datdba::regrole FROM pg_database WHERE datname='cab'"),
                                 'cab_app')
                self.assertEqual(self.sql(self.port, slot_query), slot_before)
            converted = postgresql.convert_account(cfg)
        self.assertEqual(converted['database_user'], 'cab')
        self.assertEqual(self.sql(self.port, "SELECT oid FROM pg_roles WHERE rolname='cab'"), str(previous_oid))
        self.assertEqual(self.sql(self.port, slot_query), slot_before)

    def test_conflicting_role_refuses_before_creating_a_backup(self):
        self.setup_previous_installation(legacy=False)
        self.sql(self.port, 'CREATE ROLE cab NOLOGIN;')
        cfg = {'database': 'cab', 'database_port': self.port, 'database_user': 'cab_app'}
        with patch.object(postgresql, 'sql', self.sql), \
                patch.object(postgresql, 'preserve_account_backup') as backup:
            with self.assertRaisesRegex(postgresql.PostgreSQLError, 'postgres-cab-account-name-collision'):
                postgresql.convert_account(cfg)
        backup.assert_not_called()
        self.assertEqual(self.sql(self.port, "SELECT datdba::regrole FROM pg_database WHERE datname='cab'"), 'cab_app')
        self.assertEqual(self.sql(self.port, "SELECT rolcanlogin FROM pg_roles WHERE rolname='cab'"), 'f')

    def test_old_md5_password_is_reencoded_without_changing_the_password(self):
        self.setup_previous_installation(legacy=False)
        self.sql(self.port, f"SET password_encryption TO 'md5'; ALTER ROLE cab_app PASSWORD '{APP_PASSWORD}';")
        cfg = {'database': 'cab', 'database_host': str(self.sock), 'database_port': self.port,
               'database_user': 'cab_app', 'database_password': APP_PASSWORD}
        with patch.object(postgresql, 'sql', self.sql), patch.object(postgresql, 'CONFIG', self.root / 'cab.json'), \
                patch.object(postgresql, 'preserve_account_backup'):
            converted = postgresql.convert_account(cfg)
        self.assertEqual(self.sql(self.port, """
            SELECT rolpassword LIKE 'SCRAM-SHA-256$%' FROM pg_authid WHERE rolname = 'cab'
        """), 't')
        postgresql.verify_account_login({**converted, 'database_host': '127.0.0.1'}, 'cab')

    @contextmanager
    def electric(self, cfg):
        state = self.root / 'state'
        self.root.joinpath('electric-tmp').mkdir(exist_ok=True)
        with patch.object(service, 'config', return_value=cfg), patch.object(service, 'STATE', state), \
                patch.dict(os.environ, {'CAB_ELECTRIC_ROOT': ELECTRIC_ROOT,
                                        'RELEASE_TMP': str(self.root / 'electric-tmp'),
                                        'ERL_CRASH_DUMP': str(self.root / 'electric-crash.dump'),
                                        'RELEASE_DISTRIBUTION': 'none', 'ERL_FLAGS': '+S 2:2'}):
            command, env, cwd = service.electric_command()
        with (self.root / 'electric.log').open('ab') as log:
            process = subprocess.Popen(command, env=env, cwd=cwd, stdout=log, stderr=subprocess.STDOUT)
            try:
                yield
            finally:
                process.terminate()
                try:
                    process.wait(15)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(5)

    def shape(self, cfg, *, expected_label=None, **options):
        query = urlencode(dict(table='projection', columns='id,label', secret=cfg['electric_secret'], **options))
        url = f"http://127.0.0.1:{cfg['electric_port']}/v1/shape?{query}"
        deadline = time.monotonic() + 30
        error = ''
        while time.monotonic() < deadline:
            try:
                with urlopen(url, timeout=5) as response:
                    rows = json.load(response)
                    if expected_label is None or any(
                        row.get('value', {}).get('label') == expected_label for row in rows
                    ):
                        return response.headers, rows
                    error = 'La réplication n’a pas encore livré la ligne attendue.'
            except HTTPError as failure:
                error = f'HTTP {failure.code} {failure.read(600).decode(errors="replace")}'
            except (URLError, TimeoutError) as failure:
                error = str(failure)
            time.sleep(0.25)
        log = (self.root / 'electric.log').read_text(errors='replace')[-3500:]
        diagnostic = f'{error}\n{log}'
        for secret in (APP_PASSWORD, ELECTRIC_PASSWORD, ADMIN_PASSWORD, SHAPE_SECRET):
            diagnostic = diagnostic.replace(secret, '[masqué]')
        self.fail(f'Electric ne répond pas avec la projection de qualification. {diagnostic}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
