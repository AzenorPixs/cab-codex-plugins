"""Identité de connexion PostgreSQL et conversion des anciens rôles CAB."""

ACCOUNT = 'cab_app'
LEGACY_FIELDS = ('migrator_user', 'migrator_password', 'electric_user', 'electric_password')
ELECTRIC_MESSAGES_SQL = "ALTER ROLE cab_app IN DATABASE cab SET lc_messages TO 'C';"

# Les migrations historiques contiennent des GRANT vers ce rôle de compatibilité.
HISTORICAL_ROLE_SQL = """
DO $$ BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'cab_electric') THEN
        CREATE ROLE cab_electric NOLOGIN NOREPLICATION;
    END IF;
END $$;
"""

UNIFIED_ROLE_SQL = """
SELECT EXISTS (
    SELECT FROM pg_database d JOIN pg_roles r ON r.oid = d.datdba
    WHERE d.datname = 'cab' AND r.rolname = 'cab_app'
      AND r.rolcanlogin AND r.rolreplication AND NOT r.rolsuper
) AND NOT EXISTS (
    SELECT FROM pg_roles
    WHERE rolname IN ('cab_owner', 'cab_migrate', 'cab_electric')
      AND (rolcanlogin OR rolreplication)
)
"""

CONVERT_ROLES_SQL = """
BEGIN;
DO $$
DECLARE
    old_role text;
    database_id oid;
BEGIN
    SELECT oid INTO STRICT database_id FROM pg_database WHERE datname = 'cab';
    IF current_database() <> 'cab'
        OR EXISTS (SELECT FROM pg_database WHERE NOT datistemplate AND datname NOT IN ('cab', 'postgres'))
    THEN
        RAISE EXCEPTION 'postgres-cab-account-cluster-not-exclusive';
    END IF;
    IF EXISTS (
        SELECT FROM pg_stat_activity
        WHERE usename IN ('cab_owner', 'cab_migrate', 'cab_electric')
    ) THEN
        RAISE EXCEPTION 'postgres-cab-legacy-account-in-use';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'cab_app' AND rolcanlogin AND NOT rolsuper) THEN
        RAISE EXCEPTION 'postgres-cab-app-role-invalid';
    END IF;
    FOR old_role IN SELECT rolname FROM pg_roles
                    WHERE rolname IN ('cab_owner', 'cab_migrate', 'cab_electric')
    LOOP
        -- REASSIGN OWNED also reaches shared objects. Keep the transfer within CAB.
        IF EXISTS (
            SELECT FROM pg_shdepend d
            JOIN pg_roles r ON r.oid = d.refobjid
            WHERE r.rolname = old_role AND d.refclassid = 'pg_authid'::regclass
              AND d.deptype = 'o' AND d.dbid <> database_id
              AND NOT (d.dbid = 0 AND d.classid = 'pg_database'::regclass AND d.objid = database_id)
        ) THEN
            RAISE EXCEPTION 'postgres-cab-legacy-role-owns-external-objects';
        END IF;
        EXECUTE format('ALTER ROLE %I NOLOGIN NOREPLICATION', old_role);
        EXECUTE format('REASSIGN OWNED BY %I TO cab_app', old_role);
    END LOOP;
    ALTER DATABASE cab OWNER TO cab_app;
    ALTER ROLE cab_app LOGIN REPLICATION;
END $$;
""" + HISTORICAL_ROLE_SQL + ELECTRIC_MESSAGES_SQL + "\nCOMMIT;\n"
