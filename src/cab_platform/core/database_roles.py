"""Identité de connexion PostgreSQL et conversion des anciens rôles CAB."""

ACCOUNT = 'cab'
PREVIOUS_ACCOUNT = 'cab_app'
ACCOUNT_SESSION_DRAIN_SECONDS = 30
ACCOUNT_IN_USE_SQLSTATE = 'PCA01'
ACCOUNT_IN_USE_DIAGNOSTIC = 'postgres-cab-legacy-account-in-use'
LEGACY_FIELDS = ('migrator_user', 'migrator_password', 'electric_user', 'electric_password')
ELECTRIC_MESSAGES_SQL = "ALTER ROLE cab IN DATABASE cab SET lc_messages TO 'C';"

# Les migrations historiques contiennent des GRANT vers ce rôle de compatibilité.
HISTORICAL_ROLE_SQL = """
DO $$ BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'cab_electric') THEN
        CREATE ROLE cab_electric NOLOGIN NOREPLICATION;
    END IF;
END $$;
"""

_UNIFIED_ROLE_SQL = """
SELECT EXISTS (
    SELECT FROM pg_database d JOIN pg_roles r ON r.oid = d.datdba
    WHERE d.datname = 'cab' AND r.rolname = '{account}'
      AND r.rolcanlogin AND r.rolreplication AND NOT r.rolsuper
) AND NOT EXISTS (
    SELECT FROM pg_roles
    WHERE rolname IN ('cab_owner', 'cab_migrate', 'cab_electric', '{other_account}')
      AND (rolcanlogin OR rolreplication)
)
"""

UNIFIED_ROLE_SQL = _UNIFIED_ROLE_SQL.format(account=ACCOUNT, other_account=PREVIOUS_ACCOUNT)
PREVIOUS_UNIFIED_ROLE_SQL = _UNIFIED_ROLE_SQL.format(account=PREVIOUS_ACCOUNT, other_account=ACCOUNT)

_RENAME_ROLE_SQL = """
DO $$
DECLARE
    deadline timestamptz;
BEGIN
    IF current_database() <> 'cab'
        OR EXISTS (SELECT FROM pg_database WHERE NOT datistemplate AND datname NOT IN ('cab', 'postgres'))
    THEN
        RAISE EXCEPTION 'postgres-cab-account-cluster-not-exclusive';
    END IF;
    IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'cab') THEN
        RAISE EXCEPTION 'postgres-cab-account-name-collision';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'cab_app' AND rolcanlogin AND NOT rolsuper) THEN
        RAISE EXCEPTION 'postgres-cab-app-role-invalid';
    END IF;
    deadline := clock_timestamp() + make_interval(secs => {drain_seconds});
    LOOP
        -- Écarte le cliché des sessions mis en cache dans cette transaction.
        PERFORM pg_stat_clear_snapshot();
        EXIT WHEN NOT EXISTS (
            SELECT FROM pg_stat_activity
            WHERE usename IN ('cab_owner', 'cab_migrate', 'cab_electric', 'cab_app')
        );
        IF clock_timestamp() >= deadline THEN
            RAISE EXCEPTION '{diagnostic}' USING ERRCODE = '{sqlstate}';
        END IF;
        PERFORM pg_sleep(GREATEST(0, LEAST(0.25, EXTRACT(EPOCH FROM deadline - clock_timestamp()))));
    END LOOP;
    ALTER ROLE cab_app RENAME TO cab;
END $$;
"""

_CONSOLIDATE_ROLES_SQL = """
DO $$
DECLARE
    old_role text;
    database_id oid;
BEGIN
    SELECT oid INTO STRICT database_id FROM pg_database WHERE datname = 'cab';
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
        EXECUTE format('REASSIGN OWNED BY %I TO cab', old_role);
    END LOOP;
    ALTER DATABASE cab OWNER TO cab;
    ALTER ROLE cab LOGIN REPLICATION;
END $$;
"""


def rename_account_sql(*, consolidate: bool, password: str | None = None) -> str:
    """Renomme le rôle et convertit au besoin les anciens propriétaires dans la même transaction."""
    rename = _RENAME_ROLE_SQL.format(drain_seconds=ACCOUNT_SESSION_DRAIN_SECONDS,
                                     diagnostic=ACCOUNT_IN_USE_DIAGNOSTIC, sqlstate=ACCOUNT_IN_USE_SQLSTATE)
    statements = ['BEGIN;', rename]
    if consolidate:
        statements.append(_CONSOLIDATE_ROLES_SQL)
    if password is not None:
        from psycopg import sql

        statements.append("SET LOCAL password_encryption TO 'scram-sha-256';")
        statements.append(sql.SQL('ALTER ROLE cab PASSWORD {};').format(sql.Literal(password)).as_string())
    statements.extend((HISTORICAL_ROLE_SQL, ELECTRIC_MESSAGES_SQL, 'COMMIT;'))
    return '\n'.join(statements)
