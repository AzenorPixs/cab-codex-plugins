"""Observations and administrative operations for local PostgreSQL clusters."""

import ipaddress
import json
import re
import socket
from hashlib import sha256
from uuid import uuid4
import subprocess
from pathlib import PurePosixPath

from django.conf import settings
from django.db import DatabaseError, connection, transaction
from django.utils import timezone
from psycopg import sql

from . import apt_sources
from .core.models import DatabaseInstance


class InstanceError(RuntimeError):
    """Stable diagnostic suitable for presentation without host command output."""


PRIVILEGES = ('CONNECT', 'CREATE', 'TEMPORARY')
CONTROL = '/usr/bin/pg_ctlcluster'
CONFIG = '/usr/bin/pg_conftool'
STAGING_PREFIX = '_cab_create_'


def identity(major, name):
    return f'postgresql-{major}/{name}'


def clusters():
    from .apt_packages import postgres_clusters

    try:
        return postgres_clusters()
    except apt_sources.AptError as error:
        raise InstanceError('database-instance-observation-unavailable') from error


def resolve(major, name=None):
    found = [row for row in clusters()
             if row['major'] == major and (name is None or row['name'] == name)]
    if len(found) != 1:
        raise InstanceError('database-instance-ambiguous' if found else 'database-instance-not-found')
    row = found[0]
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', major) or not re.fullmatch(
            r'[A-Za-z0-9_][A-Za-z0-9_.-]*', row['name']):
        raise InstanceError('database-instance-identity-invalid')
    return row


def command(*argv, statement=None, timeout=15, absent_output=None):
    try:
        return subprocess.run(argv, input=statement or '', encoding='utf-8', capture_output=True,
                              check=True, timeout=timeout, env={
                                  'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8',
                              }).stdout.strip()
    except subprocess.CalledProcessError as error:
        if (absent_output is not None and error.returncode == 1
                and (error.stdout or '').strip() == absent_output and not error.stderr):
            return None
        raise InstanceError('database-instance-command-failed') from None
    except (OSError, UnicodeError, subprocess.SubprocessError):
        raise InstanceError('database-instance-command-failed') from None


def configured_listen_addresses(cluster):
    return command(CONFIG, '-v', cluster['major'], cluster['name'], 'show', '-s',
                   'listen_addresses', absent_output='# listen_addresses not found in postgresql.conf')


def query(cluster, statement, *, database='postgres'):
    if not cluster['status'].startswith('online'):
        raise InstanceError('database-instance-offline')
    result = command('/usr/sbin/runuser', '-u', cluster['owner'], '--',
                     '/usr/bin/psql', '-X', '-w', '-qAt', '-v', 'ON_ERROR_STOP=1',
                     '--dbname', sql_conninfo(database, cluster), '--username', cluster['owner'],
                     statement=statement)
    try:
        return json.loads(result) if result else None
    except ValueError as error:
        raise InstanceError('database-instance-observation-unavailable') from error


def sql_conninfo(database, cluster):
    from psycopg.conninfo import make_conninfo

    return make_conninfo(dbname=database, host='/var/run/postgresql', port=cluster['port'],
                         connect_timeout=3)


def public(cluster, data):
    return {'id': identity(cluster['major'], cluster['name']), 'major': cluster['major'],
            'name': cluster['name'], 'directory': cluster['directory'],
            'status': cluster['status'], 'protected': uses_cab(cluster), **data}


def observe(cluster):
    key = identity(cluster['major'], cluster['name'])
    previous = DatabaseInstance.objects.filter(pk=key).values_list('data', flat=True).first() or {}
    try:
        configured = configured_listen_addresses(cluster)
        settings = {'server': 'localhost' if configured is None else configured,
                    'port': int(cluster['port'])}
    except InstanceError:
        settings = None
    observation = None
    if cluster['status'].startswith('online'):
        try:
            observation = query(cluster, """
                SELECT json_build_object('server', current_setting('listen_addresses'),
                    'port', current_setting('port')::integer,
                    'directory', current_setting('data_directory'))
            """)
        except InstanceError:
            pass
    if observation and observation.pop('directory') != cluster['directory']:
        raise InstanceError('database-instance-identity-changed')
    data = {'settings': settings, 'observed': observation,
            'last_observed': observation or previous.get('last_observed'),
            'observed_at': timezone.now().isoformat() if observation else previous.get('observed_at')}
    save_observation(key, data)
    return public(cluster, data)


@transaction.atomic
def save_observation(key, data):
    row, _ = DatabaseInstance.objects.select_for_update().get_or_create(pk=key, defaults={'data': {}})
    row.data = {**row.data, **data}
    row.save(update_fields=['data'])


def inventory():
    entries = []
    for cluster in clusters():
        try:
            entries.append(observe(cluster))
        except InstanceError:
            entries.append(public(cluster, {'settings': None, 'observed': None,
                                            'last_observed': None, 'observed_at': None}))
    return entries


def address(value):
    try:
        ip = ipaddress.ip_address(value)
    except ValueError as error:
        raise InstanceError('database-instance-server-invalid') from error
    if ip.is_multicast or ip.is_unspecified:
        raise InstanceError('database-instance-server-invalid')
    return ip


def occupied(port, *, skip=None):
    if any(int(row['port']) == port and (row['major'], row['name']) != skip for row in clusters()):
        return True
    listeners = command('/usr/bin/ss', '-H', '-ltn', f'sport = :{port}')
    return bool(listeners)


def available_port(*, skip=None):
    for port in range(5432, 65536):
        if not occupied(port, skip=skip):
            return port
    raise InstanceError('database-instance-no-available-port')


def control(cluster, action):
    command(CONTROL, cluster['major'], cluster['name'], action, timeout=60)


def configure(cluster, key, value):
    command(CONFIG, cluster['major'], cluster['name'],
            *(['remove', key] if value is None else ['set', key, str(value)]))


def uses_cab(cluster):
    configured = settings.DATABASES['default']
    return str(configured.get('PORT') or '5432') == str(cluster['port'])


def require_editable(cluster):
    if uses_cab(cluster):
        raise InstanceError('database-instance-protected')


def lock_host():
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(hashtext('cab-local-database-instances'))")


def switch(cluster, server, port):
    require_editable(cluster)
    ip = address(server)
    old_port = int(cluster['port'])
    old_server = configured_listen_addresses(cluster)
    if old_port == port and old_server == server:
        return observe(cluster)
    if port != old_port and occupied(port, skip=(cluster['major'], cluster['name'])):
        raise InstanceError('database-instance-port-occupied')
    with socket.socket(socket.AF_INET6 if ip.version == 6 else socket.AF_INET) as probe:
        try:
            probe.bind((str(ip), 0))
        except OSError as error:
            raise InstanceError('database-instance-server-unavailable') from error
    online = cluster['status'].startswith('online')
    try:
        configure(cluster, 'listen_addresses', str(ip))
        configure(cluster, 'port', port)
        if online:
            control(cluster, 'restart')
        current = resolve(cluster['major'], cluster['name'])
        result = observe(current)
        expected = {'server': str(ip), 'port': port}
        if result['settings'] != expected or (online and result['observed'] != expected):
            raise InstanceError('database-instance-switch-unverified')
        if online:
            with socket.create_connection((str(ip), port), timeout=3):
                pass
        return result
    except (InstanceError, OSError) as error:
        try:
            configure(cluster, 'listen_addresses', old_server)
            configure(cluster, 'port', old_port)
            if online:
                control(cluster, 'restart')
            restored = observe(resolve(cluster['major'], cluster['name']))
            expected = {'server': 'localhost' if old_server is None else old_server, 'port': old_port}
            if restored['settings'] != expected or (online and not restored['observed']):
                raise InstanceError('database-instance-restore-unverified')
        except InstanceError:
            raise InstanceError('database-instance-restore-unverified') from error
        raise InstanceError('database-instance-switch-restored') from error


@transaction.atomic
def update(major, name, server, port, expected_server, expected_port):
    if not 1 <= port <= 65535:
        raise InstanceError('database-instance-port-invalid')
    lock_host()
    cluster = resolve(major, name)
    require_editable(cluster)
    current = observe(cluster)['settings']
    if current != {'server': expected_server, 'port': expected_port}:
        raise InstanceError('database-instance-settings-changed')
    return switch(cluster, server, port)


def instance_defaults():
    return {'server': '127.0.0.1', 'port': available_port()}


@transaction.atomic
def set_instance_active(major, name, active):
    lock_host()
    cluster = resolve(major, name)
    require_editable(cluster)
    online = cluster['status'].startswith('online')
    if online != active:
        if active and occupied(int(cluster['port']), skip=(major, name)):
            raise InstanceError('database-instance-port-occupied')
        control(cluster, 'start' if active else 'stop')
    current = resolve(major, name)
    if current['status'].startswith('online') != active:
        raise InstanceError('database-instance-service-unverified')
    return observe(current)


def validate_new_instance(major, values, *, skip=None):
    name, server, port = (values.get(key) for key in ('name', 'server', 'port'))
    if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.]{0,62}', name):
        raise InstanceError('database-instance-name-invalid')
    if not isinstance(server, str):
        raise InstanceError('database-instance-server-invalid')
    ip = address(server)
    if type(port) is not int or not 1 <= port <= 65535:
        raise InstanceError('database-instance-port-invalid')
    if skip != (major, name) and any(row['major'] == major and row['name'] == name for row in clusters()):
        raise InstanceError('database-instance-name-exists')
    if occupied(port, skip=skip):
        raise InstanceError('database-instance-port-occupied')
    with socket.socket(socket.AF_INET6 if ip.version == 6 else socket.AF_INET) as probe:
        try:
            probe.bind((str(ip), 0))
        except OSError as error:
            raise InstanceError('database-instance-server-unavailable') from error
    return {'name': name, 'server': str(ip), 'port': port}


@transaction.atomic
def create_named_instance(major, values, *, allow_package_cluster=False):
    lock_host()
    found = clusters()
    starter = (found[0] if allow_package_cluster and len(found) == 1
               and (found[0]['major'], found[0]['name']) == (major, 'main') else None)
    skip = (major, 'main') if starter else None
    target = validate_new_instance(major, values, skip=skip)
    name, server, port = target['name'], target['server'], target['port']
    if starter:
        require_editable(starter)
        if starter['status'].startswith('online'):
            control(starter, 'stop')
        if name != 'main':
            command('/usr/bin/pg_renamecluster', major, 'main', name, timeout=60)
        cluster = resolve(major, name)
        configure(cluster, 'listen_addresses', server)
        configure(cluster, 'port', port)
    else:
        command('/usr/bin/pg_createcluster', '--port', str(port), '--start-conf', 'auto',
                '--pgoption', f'listen_addresses={server}', major, name, timeout=120)
    cluster = resolve(major, name)
    control(cluster, 'start')
    result = observe(resolve(major, name))
    if result['observed'] != {'server': server, 'port': port}:
        raise InstanceError('database-instance-create-unverified')
    return result


@transaction.atomic
def installed_cluster(major, before):
    lock_host()
    all_clusters = [row for row in clusters() if row['major'] == major]
    if before:
        return
    if len(all_clusters) > 1:
        raise InstanceError('database-instance-ambiguous')
    cluster = all_clusters[0] if all_clusters else None
    if cluster and cluster['name'] != 'main':
        raise InstanceError('database-instance-identity-changed')
    if cluster and cluster['status'].startswith('online'):
        control(cluster, 'stop')
    port = available_port(skip=(major, 'main'))
    if cluster:
        configure(cluster, 'listen_addresses', '127.0.0.1')
        configure(cluster, 'port', port)
        control(cluster, 'start')
    else:
        command('/usr/bin/pg_createcluster', '--port', str(port), '--start',
                '--pgoption', 'listen_addresses=127.0.0.1', major, 'main', timeout=120)
    current = observe(resolve(major, 'main'))
    if current['observed'] != {'server': '127.0.0.1', 'port': port}:
        raise InstanceError('database-instance-install-unverified')


DATABASES = """
WITH RECURSIVE inherited(login, role_oid) AS (
    SELECT oid, oid FROM pg_roles WHERE rolcanlogin
    UNION
    SELECT i.login, m.roleid
    FROM inherited i
    JOIN pg_auth_members m ON m.member = i.role_oid
    JOIN pg_roles member ON member.oid = i.role_oid
    WHERE coalesce((to_jsonb(m)->>'inherit_option')::boolean, member.rolinherit)
)
SELECT coalesce(json_agg(row_to_json(result) ORDER BY result.name), '[]')
FROM (
    SELECT d.datname AS name, d.oid::bigint AS oid, d.datallowconn AS connectable,
           d.datistemplate AS template, pg_database_size(d.oid) AS size,
           t.spcname AS tablespace,
           coalesce((SELECT json_agg(r.rolname ORDER BY r.rolname)
                     FROM pg_roles r WHERE r.rolcanlogin
                     AND (r.oid = d.datdba OR EXISTS (
                         SELECT 1
                         FROM aclexplode(coalesce(d.datacl, acldefault('d', d.datdba))) a
                         JOIN inherited i ON i.role_oid = a.grantee
                         WHERE i.login = r.oid
                           AND a.privilege_type IN ('CONNECT', 'CREATE', 'TEMPORARY')
                     ))), '[]') AS users
    FROM pg_database d JOIN pg_tablespace t ON t.oid = d.dattablespace
) result
"""

PATHS = """
SELECT coalesce(json_agg(path ORDER BY path), '[]') FROM (
    SELECT DISTINCT CASE WHEN t.spcname = 'pg_default'
        THEN current_setting('data_directory') || '/base/' || d.oid::text
        ELSE current_setting('data_directory') || '/pg_tblspc/' || t.oid::text || '/' ||
             split_part(pg_relation_filepath(c.oid), '/', 3) || '/' || d.oid::text
        END AS path
    FROM pg_class c JOIN pg_database d ON d.datname = current_database()
    JOIN pg_tablespace t ON t.oid = coalesce(nullif(c.reltablespace, 0), d.dattablespace)
    WHERE c.relkind IN ('r', 'i', 'm', 'S', 't') AND NOT c.relisshared
) paths
"""


def database_list(major, name=None):
    cluster = resolve(major, name)
    databases = query(cluster, DATABASES)
    directory = PurePosixPath(cluster['directory'])
    metadata = DatabaseInstance.objects.filter(pk=identity(major, cluster['name'])).values_list(
        'data', flat=True).first() or {}
    devops = metadata.get('devops_databases', {})
    protection = metadata.get('protected_databases', {})
    protected = uses_cab(cluster)
    databases = [row for row in databases if not row['name'].startswith(STAGING_PREFIX)]
    for row in databases:
        maintenance = is_maintenance_database(row)
        row['protected'] = protected or maintenance
        restriction = database_restriction(row, protected)
        manually_protected = protection.get(str(row['oid'])) == row['name']
        row['settings_editable'] = restriction is None
        row['deletion_protection'] = restriction or ('manual' if manually_protected else None)
        row['devops'] = not maintenance and devops.get(str(row['oid'])) == row['name']
        paths = query(cluster, PATHS, database=row['name']) if row['connectable'] else []
        if not paths and row['tablespace'] == 'pg_default':
            paths = [str(directory / 'base' / str(row['oid']))]
        row['paths'] = paths
    return {'instance': public(cluster, {}), 'databases': databases}


def is_maintenance_database(row):
    return row['name'] == 'postgres' or row.get('template', False)


def database_restriction(row, cab_cluster):
    if is_maintenance_database(row) or row['name'].startswith(STAGING_PREFIX):
        return 'postgresql'
    if cab_cluster and row['name'] == settings.DATABASES['default']['NAME']:
        return 'cab'
    return None


def editable_database(cluster, database, oid):
    statement = sql.SQL("""
        SELECT json_build_object('name', datname, 'oid', oid::bigint, 'template', datistemplate,
                                 'owner', pg_get_userbyid(datdba))
        FROM pg_database WHERE datname = {}
    """).format(sql.Literal(database))
    row = query(cluster, statement.as_string())
    if not row:
        raise InstanceError('database-instance-database-not-found')
    if database_restriction(row, uses_cab(cluster)):
        raise InstanceError('database-instance-database-protected')
    if row['oid'] != oid:
        raise InstanceError('database-instance-database-changed')
    return row


def catalogue_database(cluster, database):
    statement = sql.SQL("""
        SELECT json_build_object('name', datname, 'oid', oid::bigint, 'owner', pg_get_userbyid(datdba))
        FROM pg_database WHERE datname = {}
    """).format(sql.Literal(database))
    return query(cluster, statement.as_string())


def instance_metadata(cluster):
    key = identity(cluster['major'], cluster['name'])
    settings_row, _ = DatabaseInstance.objects.select_for_update().get_or_create(
        pk=key, defaults={'data': {}})
    return settings_row


def store_created_database(cluster, oid, database, identifier, ciphertext, enabled, protect_deletion):
    metadata = instance_metadata(cluster)
    records = dict(metadata.data.get('created_databases', {}))
    records[str(oid)] = {'name': database, 'identifier': identifier, 'ciphertext': ciphertext}
    marked = dict(metadata.data.get('devops_databases', {}))
    if enabled:
        marked[str(oid)] = database
    protection = dict(metadata.data.get('protected_databases', {}))
    if protect_deletion:
        protection[str(oid)] = database
    metadata.data = {**metadata.data, 'created_databases': records, 'devops_databases': marked,
                     'protected_databases': protection}
    metadata.save(update_fields=['data'])


def forget_created_database(cluster, oid):
    metadata = instance_metadata(cluster)
    records = dict(metadata.data.get('created_databases', {}))
    marked = dict(metadata.data.get('devops_databases', {}))
    records.pop(str(oid), None)
    marked.pop(str(oid), None)
    protection = dict(metadata.data.get('protected_databases', {}))
    protection.pop(str(oid), None)
    metadata.data = {**metadata.data, 'created_databases': records, 'devops_databases': marked,
                     'protected_databases': protection}
    metadata.save(update_fields=['data'])


def validate_identifier(value, diagnostic):
    if not value or not value.isprintable() or len(value.encode('utf-8')) > 63:
        raise InstanceError(diagnostic)


def database_credential_name(major, instance, identifier):
    key = sha256(f"{identity(major, instance)}/{identifier}".encode()).hexdigest()
    return 'cab-database-' + key[:32]


def encrypted_password(cluster, identifier, password):
    from .forge_settings import crypt_credential

    return crypt_credential(database_credential_name(cluster['major'], cluster['name'], identifier),
                            password.encode('utf-8'),
                            failure='database-instance-password-storage-unavailable').decode('ascii')


def devops_credentials(entry):
    from .forge_settings import crypt_credential

    data = DatabaseInstance.objects.filter(pk=identity(entry.major, entry.instance)).values_list(
        'data', flat=True).first() or {}
    oid = str(entry.oid)
    record = data.get('created_databases', {}).get(oid, {})
    if (data.get('devops_databases', {}).get(oid) != entry.database
            or record.get('name') != entry.database):
        return '', ''
    identifier, ciphertext = record.get('identifier'), record.get('ciphertext')
    if not identifier or not ciphertext:
        return '', ''
    password = crypt_credential(database_credential_name(entry.major, entry.instance, identifier),
                                ciphertext.encode('ascii'), decrypt=True,
                                failure='database-instance-password-storage-unavailable').decode('utf-8')
    if any(char in password for char in '\r\n\0'):
        raise InstanceError('database-instance-password-invalid-for-project-env')
    return identifier, password


PASSWORD_SQL_SETTINGS = """
    SET LOCAL standard_conforming_strings = on;
    SET LOCAL log_statement = 'none';
    SET LOCAL log_min_duration_statement = -1;
    SET LOCAL log_min_duration_sample = -1;
    SET LOCAL log_min_error_statement = 'panic';
    SET LOCAL log_transaction_sample_rate = 0;
    SET LOCAL password_encryption = 'scram-sha-256';
"""


def activate_database(cluster, staging, database, identifier, verifier):
    staging_name = sql.Identifier(staging)
    role = sql.Identifier(identifier)
    statements = [
        sql.SQL('BEGIN'),
        sql.SQL(PASSWORD_SQL_SETTINGS.strip().removesuffix(';')),
        sql.SQL('CREATE ROLE {} LOGIN PASSWORD {}').format(role, sql.Literal(verifier)),
        sql.SQL('REVOKE ALL ON DATABASE {} FROM PUBLIC').format(staging_name),
        sql.SQL('ALTER DATABASE {} OWNER TO {}').format(staging_name, role),
        sql.SQL('ALTER DATABASE {} RENAME TO {}').format(staging_name, sql.Identifier(database)),
        sql.SQL('ALTER DATABASE {} ALLOW_CONNECTIONS true').format(sql.Identifier(database)),
        sql.SQL('COMMIT'),
    ]
    query(cluster, sql.SQL(';\n').join(statements).as_string() + ';\n')


def discard_staging_database(cluster, staging, oid=None):
    row = catalogue_database(cluster, staging)
    if row and (oid is None or row['oid'] == oid):
        query(cluster, sql.SQL('DROP DATABASE {}').format(sql.Identifier(staging)).as_string())


def create_database(major: str, name: str, database: str, identifier: str, password: str,
                    privileges: list[str], enabled: bool, protect_deletion: bool = False) -> dict:
    database = database.strip().lower()
    identifier = identifier.strip()
    validate_identifier(database, 'database-instance-database-invalid')
    validate_identifier(identifier, 'database-instance-role-invalid')
    if database.startswith(STAGING_PREFIX) or database in ('postgres', 'template0', 'template1'):
        raise InstanceError('database-instance-database-protected')
    if identifier.lower().startswith('pg_'):
        raise InstanceError('database-instance-role-invalid')
    if not password or len(password) > 1024 or '\x00' in password:
        raise InstanceError('database-instance-password-invalid')
    if len(set(privileges)) != len(privileges) or any(value not in PRIVILEGES for value in privileges):
        raise InstanceError('database-instance-privilege-invalid')

    staging = STAGING_PREFIX + uuid4().hex
    with transaction.atomic():
        lock_host()
        cluster = resolve(major, name)
        if catalogue_database(cluster, database):
            raise InstanceError('database-instance-database-exists')
        role_exists = sql.SQL('SELECT to_json(EXISTS (SELECT 1 FROM pg_roles WHERE rolname = {}))')
        if query(cluster, role_exists.format(sql.Literal(identifier)).as_string()):
            raise InstanceError('database-instance-role-exists')
        ciphertext = encrypted_password(cluster, identifier, password)
        verifier = connection.connection.pgconn.encrypt_password(
            password.encode('utf-8'), identifier.encode('utf-8'), b'scram-sha-256').decode('ascii')
        create = sql.SQL('CREATE DATABASE {} TEMPLATE template0 ALLOW_CONNECTIONS false')
        try:
            query(cluster, create.format(sql.Identifier(staging)).as_string())
            staged = catalogue_database(cluster, staging)
            if not staged:
                raise InstanceError('database-instance-create-unverified')
            oid = staged['oid']
            store_created_database(cluster, oid, database, identifier, ciphertext, enabled, protect_deletion)
        except (DatabaseError, InstanceError):
            discard_staging_database(cluster, staging)
            raise InstanceError('database-instance-create-failed') from None

    # Persist the encrypted credential before making the database and role usable.
    activated = True
    with transaction.atomic():
        lock_host()
        current = resolve(major, name)
        if any(current[key] != cluster[key] for key in ('port', 'directory', 'owner')):
            raise InstanceError('database-instance-create-unverified')
        try:
            activate_database(cluster, staging, database, identifier, verifier)
        except InstanceError:
            try:
                observed = catalogue_database(cluster, database)
                if not observed or observed['oid'] != oid:
                    discard_staging_database(cluster, staging, oid)
                    forget_created_database(cluster, oid)
                    activated = False
                elif observed['owner'] != identifier:
                    raise InstanceError('database-instance-create-unverified')
            except InstanceError:
                raise InstanceError('database-instance-create-unverified') from None
    if not activated:
        raise InstanceError('database-instance-create-failed')
    return {'name': database, 'oid': oid, 'devops': enabled, 'protect_deletion': protect_deletion}


def devops_host(addresses):
    from .devops_settings import valid_endpoint

    hosts = [address.strip() for address in addresses.split(',')]
    for wildcard, loopback in (('*', '127.0.0.1'), ('0.0.0.0', '127.0.0.1'), ('::', '::1')):
        if wildcard in hosts:
            return loopback
    return next((host for host in hosts if valid_endpoint(host)), '/var/run/postgresql')


def devops_inventory():
    from .devops_settings import DevopsDatabase, database_variable_groups

    metadata = {row.name: row.data.get('devops_databases', {})
                for row in DatabaseInstance.objects.all() if row.data.get('devops_databases')}
    if not metadata:
        return []
    entries = []
    for cluster in sorted(clusters(), key=lambda row: (row['major'], row['name'])):
        marked = metadata.get(identity(cluster['major'], cluster['name']))
        if not marked or not cluster['status'].startswith('online'):
            continue
        observed = query(cluster, """
            SELECT json_build_object('version', current_setting('server_version'),
                'addresses', current_setting('listen_addresses'),
                'databases', coalesce(json_agg(json_build_object(
                    'oid', oid::bigint, 'name', datname) ORDER BY datname), '[]'::json))
            FROM pg_database WHERE NOT datistemplate AND datallowconn AND datname <> 'postgres'
        """)
        host = devops_host(observed['addresses'])
        entries.extend(DevopsDatabase(cluster['major'], cluster['name'], str(cluster['port']),
                                     row['name'], observed['version'], host, row['oid'])
                       for row in observed['databases'] if marked.get(str(row['oid'])) == row['name'])
    database_variable_groups(entries)
    return entries


def save_database_flag(cluster, row, key, enabled):
    settings_row = instance_metadata(cluster)
    entries = dict(settings_row.data.get(key, {}))
    oid = str(row['oid'])
    if enabled:
        entries[oid] = row['name']
    else:
        entries.pop(oid, None)
    settings_row.data = {**settings_row.data, key: entries}
    settings_row.save(update_fields=['data'])


@transaction.atomic
def change_devops(major, name, database, oid, enabled):
    lock_host()
    cluster = resolve(major, name)
    row = editable_database(cluster, database, oid)
    save_database_flag(cluster, row, 'devops_databases', enabled)
    return {'devops': enabled}


@transaction.atomic
def change_deletion_protection(major, name, database, oid, enabled):
    lock_host()
    cluster = resolve(major, name)
    row = editable_database(cluster, database, oid)
    save_database_flag(cluster, row, 'protected_databases', enabled)
    return {'protect_deletion': enabled}


@transaction.atomic
def change_database_owner(major, name, database, oid, expected_owner, owner):
    validate_identifier(owner, 'database-instance-role-invalid')
    lock_host()
    cluster = resolve(major, name)
    row = editable_database(cluster, database, oid)
    if row['owner'] != expected_owner:
        raise InstanceError('database-instance-owner-changed')
    if owner == expected_owner:
        return {'owner': owner}

    role_query = sql.SQL('SELECT to_json(oid::bigint) FROM pg_roles WHERE rolname = {} AND rolcanlogin')
    target_oid = query(cluster, role_query.format(sql.Literal(owner)).as_string())
    if not target_oid:
        raise InstanceError('database-instance-role-not-found')

    statement = sql.SQL("""
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_database WHERE oid = {oid} AND datname = {database}
                       AND pg_get_userbyid(datdba) = {expected_owner} AND NOT datistemplate)
           OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE oid = {target_oid}
                         AND rolname = {owner_name} AND rolcanlogin) THEN
            RAISE EXCEPTION 'database-instance-owner-changed';
        END IF;
        ALTER DATABASE {database_identifier} OWNER TO {owner_identifier};
        IF NOT EXISTS (SELECT 1 FROM pg_database WHERE oid = {oid} AND datname = {database}
                       AND datdba = {target_oid}) THEN
            RAISE EXCEPTION 'database-instance-owner-unverified';
        END IF;
    END
    """).format(oid=sql.Literal(oid), database=sql.Literal(database),
                expected_owner=sql.Literal(expected_owner), target_oid=sql.Literal(target_oid),
                owner_name=sql.Literal(owner), database_identifier=sql.Identifier(database),
                owner_identifier=sql.Identifier(owner))
    try:
        query(cluster, sql.SQL('DO {};').format(sql.Literal(statement.as_string())).as_string())
    except InstanceError:
        raise InstanceError('database-instance-owner-unverified') from None
    return {'owner': owner}


@transaction.atomic
def delete_database(major, name, database, oid):
    lock_host()
    cluster = resolve(major, name)
    row = editable_database(cluster, database, oid)
    metadata = instance_metadata(cluster)
    if metadata.data.get('protected_databases', {}).get(str(oid)) == database:
        raise InstanceError('database-instance-database-manually-protected')
    # The metadata write rolls back if PostgreSQL refuses the drop.
    forget_created_database(cluster, oid)
    statement = sql.SQL('DROP DATABASE {}').format(sql.Identifier(row['name']))
    try:
        query(cluster, statement.as_string())
    except InstanceError as error:
        if str(error) != 'database-instance-command-failed':
            raise
        raise InstanceError('database-instance-drop-refused') from None
    return {'deleted': True}


def database_roles(major, name, database):
    cluster = resolve(major, name)
    statement = sql.SQL("""
        SELECT json_build_object('owner', (SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = {}),
            'roles', coalesce(json_agg(row_to_json(details) ORDER BY details.identifier), '[]')) FROM (
            SELECT r.rolname AS identifier, r.rolsuper OR r.oid = d.datdba AS protected,
                   ARRAY(SELECT p FROM unnest(ARRAY['CONNECT','CREATE','TEMPORARY']) p
                         WHERE has_database_privilege(r.oid, d.oid, p)) AS effective,
                   ARRAY(SELECT a.privilege_type
                         FROM aclexplode(coalesce(d.datacl, acldefault('d', d.datdba))) a
                         WHERE a.grantee = r.oid ORDER BY a.privilege_type) AS direct
            FROM pg_database d CROSS JOIN pg_roles r
            WHERE d.datname = {} AND r.rolcanlogin
        ) details HAVING EXISTS (SELECT 1 FROM pg_database WHERE datname = {})
    """).format(*[sql.Literal(database)] * 3)
    result = query(cluster, statement.as_string())
    if not result:
        raise InstanceError('database-instance-database-not-found')
    return result


def target_role(cluster, role):
    statement = sql.SQL("""
        SELECT json_build_object('protected', rolsuper, 'login', rolcanlogin)
        FROM pg_roles WHERE rolname = {}
    """).format(sql.Literal(role))
    target = query(cluster, statement.as_string())
    if not target or not target['login']:
        raise InstanceError('database-instance-role-not-found')
    if target['protected']:
        raise InstanceError('database-instance-role-protected')


def revoke_cab_database_privilege(cluster, database, privilege, statement):
    account = settings.DATABASES['default']['USER']
    if not account:
        raise InstanceError('database-instance-cab-privilege-protected')
    block = sql.SQL("""
    DECLARE
        had_privilege boolean := has_database_privilege({account}, {database}, {privilege});
    BEGIN
        BEGIN
            EXECUTE {statement};
            IF had_privilege AND NOT has_database_privilege({account}, {database}, {privilege}) THEN
                RAISE SQLSTATE 'PCA01';
            END IF;
        EXCEPTION WHEN SQLSTATE 'PCA01' THEN
            PERFORM set_config('cab.database_privilege_protected', 'yes', true);
        END;
    END
    """).format(account=sql.Literal(account), database=sql.Literal(database),
                privilege=sql.Literal(privilege), statement=sql.Literal(statement))
    guarded = sql.SQL("""
        BEGIN;
        DO {};
        SELECT to_json(current_setting('cab.database_privilege_protected', true) = 'yes');
        COMMIT;
    """).format(sql.Literal(block.as_string()))
    if query(cluster, guarded.as_string()):
        raise InstanceError('database-instance-cab-privilege-protected')


@transaction.atomic
def change_privilege(major, name, database, role, privilege, grant):
    if privilege not in PRIVILEGES:
        raise InstanceError('database-instance-privilege-invalid')
    lock_host()
    cluster = resolve(major, name)
    target_role(cluster, role)
    action = sql.SQL('GRANT {} ON DATABASE {} TO {}' if grant else 'REVOKE {} ON DATABASE {} FROM {}')
    statement = action.format(sql.SQL(privilege), sql.Identifier(database), sql.Identifier(role))
    if not grant and uses_cab(cluster) and database == settings.DATABASES['default']['NAME']:
        revoke_cab_database_privilege(cluster, database, privilege, statement.as_string())
    else:
        query(cluster, statement.as_string())
    return database_roles(major, name, database)


@transaction.atomic
def change_role(major, name, role, identifier, password):
    if not identifier or len(identifier.encode('utf-8')) > 63 or any(ord(char) < 32 for char in identifier):
        raise InstanceError('database-instance-role-invalid')
    if password is not None and (not password or len(password) > 1024 or '\x00' in password):
        raise InstanceError('database-instance-password-invalid')
    lock_host()
    cluster = resolve(major, name)
    require_editable(cluster)
    target_role(cluster, role)
    statements = [sql.SQL('BEGIN'), sql.SQL("SET LOCAL standard_conforming_strings = on")]
    if role != identifier:
        statements.append(sql.SQL('ALTER ROLE {} RENAME TO {}').format(
            sql.Identifier(role), sql.Identifier(identifier)))
    if password is not None:
        statements.extend([sql.SQL("SET LOCAL log_statement = 'none'"),
                           sql.SQL('SET LOCAL log_min_duration_statement = -1'),
                           sql.SQL('SET LOCAL log_min_duration_sample = -1'),
                           sql.SQL("SET LOCAL log_min_error_statement = 'panic'"),
                           sql.SQL('SET LOCAL log_transaction_sample_rate = 0'),
                           sql.SQL("SET LOCAL password_encryption = 'scram-sha-256'"),
                           sql.SQL('ALTER ROLE {} PASSWORD {}').format(
                               sql.Identifier(identifier), sql.Literal(password))])
    statements.append(sql.SQL('COMMIT'))
    query(cluster, sql.SQL(';\n').join(statements).as_string() + ';\n')
    return {'identifier': identifier}
