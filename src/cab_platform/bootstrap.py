"""Amorçage déclenché exclusivement par le parcours HTTP authentifié."""
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from . import __version__
from .core.database_roles import (
    ACCOUNT, ACCOUNT_IN_USE_DIAGNOSTIC, ACCOUNT_IN_USE_SQLSTATE, ELECTRIC_MESSAGES_SQL,
    HISTORICAL_ROLE_SQL, LEGACY_FIELDS, rename_account_sql,
)
from .paths import CONFIG,STATE,atomic_json,config,private_dir,read_json,secret,runtime_config

class BootstrapError(Exception):pass

ADMINISTRATION_ELECTRIC_SQL = """
ALTER TABLE administration REPLICA IDENTITY FULL;
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_publication_tables
                   WHERE pubname='electric_publication_default' AND schemaname='public' AND tablename='administration') THEN
        ALTER PUBLICATION electric_publication_default ADD TABLE administration;
    END IF;
END $$;
"""

CHANGE_CATALOGUE_ELECTRIC_SQL = """
ALTER TABLE changes REPLICA IDENTITY FULL;
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_publication_tables
        WHERE pubname='electric_publication_default' AND schemaname='public'
          AND tablename='changes') THEN
        ALTER PUBLICATION electric_publication_default ADD TABLE changes;
    END IF;
END $$;
"""

INCIDENT_STATE_ELECTRIC_SQL = """
ALTER TABLE ccab REPLICA IDENTITY FULL;
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_publication_tables
        WHERE pubname='electric_publication_default' AND schemaname='public'
          AND tablename='ccab') THEN
        ALTER PUBLICATION electric_publication_default ADD TABLE ccab;
    END IF;
END $$;
"""

ACTION_CATALOG_ELECTRIC_SQL = """
ALTER TABLE actions REPLICA IDENTITY FULL;
ALTER TABLE project_template_catalog REPLICA IDENTITY FULL;
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_publication_tables
        WHERE pubname='electric_publication_default' AND schemaname='public' AND tablename='project_template_catalog') THEN
        ALTER PUBLICATION electric_publication_default ADD TABLE project_template_catalog;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_publication_tables
        WHERE pubname='electric_publication_default' AND schemaname='public'
          AND tablename='project_template_projection') THEN
        ALTER PUBLICATION electric_publication_default ADD TABLE project_template_projection;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_publication_tables
        WHERE pubname='electric_publication_default' AND schemaname='public'
          AND tablename='actions') THEN
        ALTER PUBLICATION electric_publication_default ADD TABLE actions;
    END IF;
END $$;
"""

STAGE_ELECTRIC_SQL = """
DO $$
DECLARE table_name text;
BEGIN
    FOREACH table_name IN ARRAY ARRAY[
        'runs', 'change_stages', 'change_stage_iterations', 'run_cycle_iterations',
        'run_evidence', 'run_finalization_plans', 'resource_reservations'
    ] LOOP
        EXECUTE format('ALTER TABLE %I REPLICA IDENTITY FULL', table_name);
        IF NOT EXISTS (
            SELECT 1 FROM pg_publication_tables
            WHERE pubname = 'electric_publication_default'
              AND schemaname = 'public' AND tablename = table_name
        ) THEN
            EXECUTE format('ALTER PUBLICATION electric_publication_default ADD TABLE %I', table_name);
        END IF;
    END LOOP;
END $$;
"""

def status():
    from .paths import WEB_LISTEN_DEFAULTS
    cfg=runtime_config()
    port = cfg.get('web_listen_port', WEB_LISTEN_DEFAULTS['web_listen_port'])
    if not cfg.get('initialized'):return {'state':'UNINITIALIZED','initialized':False,'version':__version__,'port':port}
    try:
        import psycopg
        with psycopg.connect(dbname=cfg['database'],user=cfg['database_user'],password=cfg['database_password'],host=cfg['database_host'],port=cfg['database_port'],connect_timeout=3) as conn:
            with conn.cursor() as cursor:cursor.execute('SELECT count(*) FROM django_migrations');count=cursor.fetchone()[0]
        import httpx
        try:
            response=httpx.get('http://127.0.0.1:'+str(cfg.get('electric_port',8791))+'/v1/health',timeout=1)
            electric=response.status_code==200
        except httpx.HTTPError:electric=False
        return {'state':'READY' if electric else 'SYNC_UNAVAILABLE','initialized':True,'version':__version__,'migrations':count,'electric':electric,'port':port}
    except psycopg.Error:return {'state':'DATABASE_UNAVAILABLE','initialized':True,'version':__version__,'port':port}

def validate_token(token):
    return isinstance(token,str) and hmac.compare_digest(token,secret('bootstrap-token'))

def _psql(port,sql,database='postgres'):
    command = ['/usr/sbin/runuser', '-u', 'postgres', '--', '/usr/bin/psql', '-X',
               '-v', 'ON_ERROR_STOP=1', '-v', 'VERBOSITY=sqlstate',
               '-h', '/var/run/postgresql', '-p', str(port), '-d', database, '-Atq']
    p = subprocess.run(command, input=sql, text=True, capture_output=True, timeout=60)
    if p.returncode:
        # Seul l’état SQL connu est exposé. La sortie de psql peut contenir des secrets.
        if any(line.rsplit(':', 1)[-1].strip() == ACCOUNT_IN_USE_SQLSTATE for line in p.stderr.splitlines()):
            raise BootstrapError(ACCOUNT_IN_USE_DIAGNOSTIC)
        raise BootstrapError('postgres-administration-failed')
    return p.stdout.strip()

def initialize(data,token):
    if not validate_token(token):raise BootstrapError('bootstrap-authorization-required')
    import fcntl
    private_dir(STATE);fd=os.open(STATE/'bootstrap.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX)
        cfg=config()
        if cfg.get('initialized'):return status()
        username=data.get('username','admin');password=data.get('password','')
        if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',username):raise BootstrapError('administrator-credentials-invalid')
        import psycopg
        from psycopg import sql
        port=int(data.get('database_port',5433))
        if not 1024<=port<=65535:raise BootstrapError('postgres-port-invalid')
        # Le DSN de qualification est fourni par l’administrateur du processus,
        # jamais par un client Web. Production : cluster local dédié.
        admin_dsn=os.environ.get('CAB_POSTGRES_ADMIN_DSN')
        if admin_dsn:
            admin=psycopg.connect(admin_dsn,autocommit=True,connect_timeout=5)
            info=admin.info;host=info.host;port=info.port
        else:
            from .postgresql import default_major,reference
            major=str(default_major())
            rows=subprocess.run(['/usr/bin/pg_lsclusters','--no-header'],text=True,capture_output=True,check=True).stdout.splitlines()
            found=next((line.split() for line in rows if line.split()[:2]==[major,'cab']),None)
            if any(line.split()[1:2]==['cab'] and line.split()[0]!=major for line in rows):raise BootstrapError('existing-cab-cluster-requires-reconciliation')
            if not found:
                p=subprocess.run(['/usr/bin/pg_createcluster',major,'cab','--port',str(port),'--start'],text=True,capture_output=True,timeout=120)
                if p.returncode:raise BootstrapError('postgres-cluster-creation-failed')
            else:
                port=int(found[2])
                if found[3]=='down':subprocess.run(['/usr/bin/pg_ctlcluster',major,'cab','start'],capture_output=True,check=True,timeout=60)
            _psql(port,"ALTER SYSTEM SET wal_level='logical';\n")
            subprocess.run(['/usr/bin/pg_ctlcluster',major,'cab','restart'],capture_output=True,check=True,timeout=60)
            admin=_LocalAdmin(port)
            host='127.0.0.1'
        try:
            database_password = cfg.get('database_password') if cfg.get('initializing') else None
            database_password = database_password or secrets.token_urlsafe(40)
            with admin.cursor() as cursor:
                cursor.execute("SELECT 1 FROM pg_database WHERE datname='cab'")
                exists = cursor.fetchone()
                if exists and not cfg.get('initializing'):
                    raise BootstrapError('existing-cab-database-requires-reconciliation')
                cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='cab_app'")
                rename_existing = bool(cursor.fetchone())
                cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='cab'")
                account_exists = bool(cursor.fetchone())
                if rename_existing and (account_exists or not exists):
                    raise BootstrapError('postgres-cab-account-name-collision')
                if account_exists and not exists and not cfg.get('initializing'):
                    raise BootstrapError('postgres-cab-account-name-collision')
                if not rename_existing:
                    if not account_exists:
                        cursor.execute('CREATE ROLE cab')
                    cursor.execute(sql.SQL('ALTER ROLE cab LOGIN REPLICATION PASSWORD {}').format(
                        sql.Literal(database_password)))
                cursor.execute(HISTORICAL_ROLE_SQL)
                if not exists:
                    cursor.execute('CREATE DATABASE cab OWNER cab')
                if not rename_existing:
                    cursor.execute(ELECTRIC_MESSAGES_SQL)
            legacy_initialization = any(key in cfg for key in LEGACY_FIELDS)
            cfg.update(initializing=True, database='cab', database_host=host, database_port=port,
                       database_user=ACCOUNT, database_password=database_password,
                       electric_secret=cfg.get('electric_secret') or secrets.token_urlsafe(48),
                       schema_version=1, version=__version__)
            if not admin_dsn:cfg['postgresql']=reference(int(major),port)
            db_admin=psycopg.connect(dbname='cab',user=admin.info.user,password=admin.info.password,host=host,port=port,autocommit=True) if admin_dsn else _LocalAdmin(port,'cab')
            try:
                if rename_existing:
                    with db_admin.cursor() as cursor:
                        cursor.execute(rename_account_sql(consolidate=legacy_initialization, password=database_password))
                for key in LEGACY_FIELDS:
                    cfg.pop(key, None)
                atomic_json(CONFIG, cfg)
                env={**os.environ,'DJANGO_SETTINGS_MODULE':'cab_platform.settings'}
                p=subprocess.run([sys.executable,'-m','django','migrate','--noinput'],env=env,text=True,capture_output=True,timeout=120)
                if p.returncode:raise BootstrapError('django-migration-failed')
                with db_admin.cursor() as cursor:
                    cursor.execute('ALTER TABLE project_forge_artifacts REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE mcp_connector_projection REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE agents REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE agent_users REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE cab_version_projection REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE interface_preferences_projection REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE cab_notifications REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE cab_binary_counts REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE cab_observed_binaries REPLICA IDENTITY FULL')
                    cursor.execute('ALTER TABLE cab_core_sessionprojection REPLICA IDENTITY FULL')
                    cursor.execute("SELECT 1 FROM pg_publication WHERE pubname='electric_publication_default'")
                    if not cursor.fetchone():cursor.execute('CREATE PUBLICATION electric_publication_default FOR TABLE cab_core_sessionprojection')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='agent_catalog_projection'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE agent_catalog_projection')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='project_forge_artifacts'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE project_forge_artifacts')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='project_metadata_projection'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE project_metadata_projection')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='mcp_connector_projection'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE mcp_connector_projection')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='agents'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE agents')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='agent_users'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE agent_users')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='cab_version_projection'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE cab_version_projection')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='interface_preferences_projection'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE interface_preferences_projection')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='cab_notifications'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE cab_notifications')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='cab_binary_counts'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE cab_binary_counts')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='cab_observed_binaries'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE cab_observed_binaries')
                    cursor.execute("SELECT 1 FROM pg_publication_tables WHERE pubname='electric_publication_default' AND tablename='session_pin_projection'")
                    if not cursor.fetchone():cursor.execute('ALTER PUBLICATION electric_publication_default ADD TABLE session_pin_projection')
                    cursor.execute(STAGE_ELECTRIC_SQL)
                    cursor.execute(CHANGE_CATALOGUE_ELECTRIC_SQL)
                    cursor.execute(INCIDENT_STATE_ELECTRIC_SQL)
                    cursor.execute(ACTION_CATALOG_ELECTRIC_SQL)
                    cursor.execute(ADMINISTRATION_ELECTRIC_SQL)
                    cursor.execute('ALTER PUBLICATION electric_publication_default OWNER TO cab')
            finally:db_admin.close()
            # L’API du processus courant reconnecte le nouveau compte après migration.
            from django.conf import settings
            from django.db import connections
            settings.DATABASES['default'].update(NAME='cab',USER=ACCOUNT,PASSWORD=database_password,HOST=host,PORT=port)
            connections.close_all();connections['default'].settings_dict.update(settings.DATABASES['default'])
            from django.contrib.auth import get_user_model
            user,created=get_user_model().objects.get_or_create(username=username,defaults={'is_staff':True,'is_superuser':True})
            if not created and not user.is_superuser:raise BootstrapError('administrator-identity-conflict')
            user.set_password(password);user.save()
            if cfg.get('legacy_manifest'):
                from .migration import import_manifest
                import_manifest(Path(cfg['legacy_manifest']))
            from .integration import initialize_profiles
            initialize_profiles(cfg.get('integrations',[]))
            cfg.update(initialized=True,initializing=False);atomic_json(CONFIG,cfg)
            return status()
        finally:admin.close()
    finally:os.close(fd)

class _LocalAdmin:
    """Administration SQL via identitéOSpostgres, sans modifier son mot de passe."""
    def __init__(self,port,database='postgres'):self.port=port;self.database=database;self.last=''
    def cursor(self):return self
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def execute(self,query,params=None):
        from psycopg import sql
        if params:
            pieces=str(query).split('%s')
            if len(pieces)!=len(params)+1:raise BootstrapError('admin-query-invalid')
            query=sql.SQL('{}').format(sql.SQL(pieces[0]))
            for i,value in enumerate(params):query+=sql.Literal(value)+sql.SQL(pieces[i+1])
        self.last=_psql(self.port,query.as_string() if hasattr(query,'as_string') else query,self.database)
    def fetchone(self):return (self.last,) if self.last else None
    def close(self):pass
