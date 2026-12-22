"""Plans privilégiés déclaratifs et effets PostgreSQL de l’adaptateur TED."""

from hashlib import sha256
import json
import re
import sys

from .ted_live_evidence import DIGEST, IDENTITY
from .ted_web import WebDeploymentError, public_input, trusted

NAME = re.compile(r'[a-z_][a-z0-9_]{0,62}')
MIGRATION_NAME = re.compile(r'[0-9]{4}_[a-z][a-z0-9_]{0,57}')
TYPES = frozenset({'text', 'integer', 'bigint', 'boolean', 'jsonb', 'uuid', 'timestamptz'})
PREFIX = 'src/cab_platform/'
MIGRATION_PATH = PREFIX + 'core/migrations/'


def require(condition, code='ted-stateful-plan-invalid'):
    if not condition:
        raise WebDeploymentError(code)


def canonical_digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def name(value, pattern=NAME):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def identity(value):
    require(isinstance(value, dict) and set(value) == {'project', 'run', 'generation'})
    require(name(value['project'], DIGEST) and name(value['run'], IDENTITY)
            and type(value['generation']) is int and value['generation'] >= 1)
    return value


def validate_operations(operations):
    require(isinstance(operations, list) and 1 <= len(operations) <= 16)
    tables = set()
    for entry in operations:
        fields = {'kind', 'table', 'columns', 'electric'}
        require(isinstance(entry, dict) and fields <= entry.keys())
        kind = entry['kind']
        require(kind in ('add-columns', 'create-table'))
        table = entry['table']
        require(name(table) and table not in tables and table != 'django_migrations')
        tables.add(table)
        columns = entry['columns']
        require(isinstance(columns, dict) and 1 <= len(columns) <= 32
                and all(name(column) and isinstance(data_type, str) and data_type in TYPES
                        for column, data_type in columns.items()))
        require(type(entry['electric']) is bool)
        if kind == 'create-table':
            fields.add('primary_key')
            require(fields <= entry.keys() <= fields | {'derived_projection'})
            require(name(entry['primary_key']) and entry['primary_key'] in columns)
            if 'derived_projection' in entry:
                require(type(entry['derived_projection']) is bool
                        and (entry['electric'] or not entry['derived_projection']))
        else:
            require(entry.keys() <= fields | {'derived_columns'})
            derived = entry.get('derived_columns', [])
            require(isinstance(derived, list) and len(derived) <= len(columns)
                    and all(name(column) and column in columns for column in derived)
                    and len(set(derived)) == len(derived))
    return operations


def approved_plan(directory, packet):
    scope = identity(packet.get('identity'))
    operation = sha256(json.dumps({
        **scope, 'source': packet['source'], 'web': packet['web'],
    }, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    require(packet['operation'] == operation, 'ted-stateful-plan-divergent')
    if 'plan' in packet:
        require(packet.get('adapter') == 'cab-postgresql' and packet.get('target') == 'cab')
        plan = packet['plan']
    else:
        path = directory / (canonical_digest(scope) + '.json')
        try:
            trusted(directory)
            info = trusted(path, directory=False)
            require(not info.st_mode & 0o077 and info.st_size <= 65536)
            plan = json.loads(path.read_text(encoding='utf-8'))
        except FileNotFoundError as error:
            raise WebDeploymentError('ted-stateful-plan-unapproved') from error
    require(isinstance(plan, dict)
            and {'identity', 'files', 'migration', 'operations'} <= set(plan)
            <= {'identity', 'files', 'migration', 'operations', 'applied_migrations'})
    offered = packet['files']
    require(plan['identity'] == scope and plan['files'] == {
        key: entry['sha256'] for key, entry in offered.items()
    }, 'ted-stateful-plan-divergent')
    require(all((key.startswith('frontend/') or key.startswith(PREFIX) and key.endswith('.py'))
                and public_input(key) for key in offered))
    migration_files = {key for key in offered if key.startswith(MIGRATION_PATH)}
    if plan['migration'] is None:
        retained = plan.get('applied_migrations', [])
        require(isinstance(retained, list) and all(
            isinstance(path, str) and path.startswith(MIGRATION_PATH) and path.endswith('.py')
            and name(path.removeprefix(MIGRATION_PATH).removesuffix('.py'), MIGRATION_NAME)
            for path in retained
        ) and len(set(retained)) == len(retained))
        require(migration_files == set(retained) and plan['operations'] == []
                and any(key.startswith(PREFIX) for key in offered))
    else:
        require('applied_migrations' not in plan and name(plan['migration'], MIGRATION_NAME)
                and migration_files == {MIGRATION_PATH + plan['migration'] + '.py'})
        validate_operations(plan['operations'])
    return plan


def require_standalone_table(cursor, entry, table, sql):
    cursor.execute(sql.SQL('LOCK TABLE ONLY {} IN ACCESS EXCLUSIVE MODE').format(table))
    cursor.execute("""
        SELECT c.relkind = 'r' AND NOT c.relispartition AND NOT EXISTS (
            SELECT 1 FROM pg_inherits WHERE inhparent = c.oid OR inhrelid = c.oid
        )
          FROM pg_class c WHERE c.oid = to_regclass(%s)
    """, ('public.' + entry['table'],))
    require(cursor.fetchone() == (True,), 'ted-stateful-schema-divergent')


def add_objects(cursor, entry, config, sql):
    table = sql.Identifier('public', entry['table'])
    columns = [sql.SQL('{} {}').format(sql.Identifier(column), sql.SQL(data_type))
               for column, data_type in sorted(entry['columns'].items())]
    if entry['kind'] == 'create-table':
        columns.append(sql.SQL('PRIMARY KEY ({})').format(sql.Identifier(entry['primary_key'])))
        cursor.execute(sql.SQL('CREATE TABLE {} ({})').format(table, sql.SQL(', ').join(columns)))
        cursor.execute(sql.SQL('GRANT SELECT, INSERT, UPDATE, DELETE ON {} TO {}').format(
            table, sql.Identifier(config['application_role'])))
        if entry['electric']:
            cursor.execute(sql.SQL('ALTER TABLE {} REPLICA IDENTITY FULL').format(table))
    else:
        if entry.get('derived_columns'):
            require_standalone_table(cursor, entry, table, sql)
        cursor.execute(sql.SQL('ALTER TABLE {} {}').format(
            table, sql.SQL(', ').join(sql.SQL('ADD COLUMN {}').format(column) for column in columns)))
    if entry['electric']:
        cursor.execute(sql.SQL('GRANT SELECT ({}) ON {} TO {}').format(
            sql.SQL(', ').join(map(sql.Identifier, entry['columns'])), table,
            sql.Identifier(config['electric_role'])))


def electric_columns(cursor, entry, sql):
    if not entry['electric']:
        return
    if entry['kind'] == 'create-table':
        cursor.execute(sql.SQL('ALTER PUBLICATION electric_publication_default ADD TABLE {}').format(
            sql.Identifier('public', entry['table'])))
    cursor.execute(
        "SELECT attnames FROM pg_publication_tables WHERE pubname = 'electric_publication_default' "
        "AND schemaname = 'public' AND tablename = %s", (entry['table'],))
    publication = cursor.fetchone()
    require(publication and set(entry['columns']).issubset(publication[0]),
            'ted-stateful-plan-divergent')


def remove_objects(cursor, entry, sql):
    table = sql.Identifier('public', entry['table'])
    cursor.execute(sql.SQL('LOCK TABLE {} IN ACCESS EXCLUSIVE MODE').format(table))
    if entry.get('derived_columns') or entry.get('derived_projection'):
        require_standalone_table(cursor, entry, table, sql)
    if entry['kind'] == 'create-table':
        if not entry.get('derived_projection'):
            cursor.execute(sql.SQL('SELECT NOT EXISTS (SELECT 1 FROM {})').format(table))
            require(cursor.fetchone()[0], 'ted-stateful-restore-protected')
        cursor.execute(sql.SQL('DROP TABLE {}').format(table))
    else:
        protected = sorted(entry['columns'].keys() - set(entry.get('derived_columns', [])))
        if protected:
            match = sql.SQL(' OR ').join(sql.SQL('{} IS NOT NULL').format(sql.Identifier(column))
                                        for column in protected)
            cursor.execute(sql.SQL('SELECT NOT EXISTS (SELECT 1 FROM {} WHERE {})').format(table, match))
            require(cursor.fetchone()[0], 'ted-stateful-restore-protected')
        cursor.execute(sql.SQL('ALTER TABLE {} {}').format(
            table, sql.SQL(', ').join(sql.SQL('DROP COLUMN {}').format(sql.Identifier(column))
                                      for column in entry['columns'])))


def apply_database(connection, request, sql):
    from .ted_stateful import cab_components

    mode = request['mode']
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL lock_timeout = '4s'")
        cursor.execute("SELECT current_setting('wal_level'), pg_is_in_recovery(), "
                       "EXISTS (SELECT 1 FROM pg_publication WHERE pubname = 'electric_publication_default')")
        require(cursor.fetchone() == ('logical', False, True), 'ted-stateful-database-unavailable')
        app = sql.Identifier(request['application_role'])
        retained = request.get('applied_migrations', [])
        if retained:
            require(mode == 'observe' and isinstance(retained, list)
                    and all(name(migration, MIGRATION_NAME) for migration in retained))
            cursor.execute("SELECT count(*) FROM public.django_migrations "
                           "WHERE app = 'cab_core' AND name = ANY(%s)", (retained,))
            require(cursor.fetchone()[0] == len(retained), 'ted-stateful-schema-divergent')
        if mode != 'observe':
            migration = request['migration']
            operations = validate_operations(request['operations'])
            require(mode in ('preview', 'apply', 'restore') and name(migration, MIGRATION_NAME))
            cursor.execute("LOCK TABLE public.django_migrations IN SHARE ROW EXCLUSIVE MODE")
            cursor.execute("SELECT count(*) FROM public.django_migrations "
                           "WHERE app = 'cab_core' AND name = %s", (migration,))
            require(cursor.fetchone()[0] == int(mode == 'restore'), 'ted-stateful-schema-divergent')
            initial_schema = request.get('initial_schema')
            if initial_schema is not None:
                for entry in sorted(operations, key=lambda operation: operation['table']):
                    if mode == 'restore' or entry['kind'] == 'add-columns':
                        cursor.execute(sql.SQL('LOCK TABLE {} IN ACCESS EXCLUSIVE MODE').format(
                            sql.Identifier('public', entry['table'])))
                cursor.execute(sql.SQL('SET LOCAL ROLE {}').format(app))
                require(cab_components(request['runtime'], connection)['schema'] == initial_schema,
                        'ted-stateful-schema-divergent')
                cursor.execute('RESET ROLE')
            cursor.execute(sql.SQL('SET LOCAL ROLE {}').format(sql.Identifier(request['migration_role'])))
            if mode == 'restore':
                for entry in reversed(operations):
                    remove_objects(cursor, entry, sql)
            else:
                for entry in operations:
                    add_objects(cursor, entry, request, sql)
            cursor.execute('RESET ROLE')
            if mode == 'restore':
                cursor.execute("DELETE FROM public.django_migrations WHERE app = 'cab_core' AND name = %s",
                               (migration,))
            else:
                for entry in operations:
                    electric_columns(cursor, entry, sql)
                if mode == 'apply':
                    cursor.execute("INSERT INTO public.django_migrations(app,name,applied) "
                                   "VALUES ('cab_core', %s, now())", (migration,))
        cursor.execute(sql.SQL('SET LOCAL ROLE {}').format(app))
    found = cab_components(request['runtime'], connection)
    if mode in ('apply', 'restore'):
        require(found == request['expected'], 'ted-stateful-schema-divergent')
    if mode == 'preview':
        with connection.cursor() as cursor:
            cursor.execute('RESET ROLE')
            cursor.execute(sql.SQL('SET LOCAL ROLE {}').format(sql.Identifier(request['migration_role'])))
            for entry in reversed(operations):
                remove_objects(cursor, entry, sql)
            cursor.execute('RESET ROLE')
            cursor.execute(sql.SQL('SET LOCAL ROLE {}').format(app))
        restored = cab_components(request['baseline_runtime'], connection)
        require(restored == request['expected'], 'ted-stateful-restore-protected')
        connection.rollback()
    return found


def main():
    import psycopg
    from psycopg import sql

    request = json.load(sys.stdin)
    try:
        with psycopg.connect(host='/var/run/postgresql', port=request['port'],
                             dbname=request['database'], user='postgres', connect_timeout=3) as db:
            result = apply_database(db, request, sql)
    except WebDeploymentError as error:
        result = {'error': str(error)}
    except psycopg.Error:
        result = {'error': 'ted-stateful-database-unavailable'}
    print(json.dumps(result))


if __name__ == '__main__':
    main()
