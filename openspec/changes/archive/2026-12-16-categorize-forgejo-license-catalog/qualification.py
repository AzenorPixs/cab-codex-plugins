"""Qualification PostgreSQL du catalogue des licences et de son retour arrière."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src/cab_platform/project_templates.py").is_file())
runtime = Path(os.environ.get("CAB_LICENCE_RUNTIME", str(PROJECT / "src")))
sys.path[:0] = [str(runtime), "/usr/lib/cab/python-vendor"]
BIN = Path("/usr/lib/postgresql/17/bin")

with TemporaryDirectory(prefix="cab-licences-pg-") as directory:
    root = Path(directory)
    data = root / "data"
    subprocess.run([BIN / "initdb", "-D", data, "-U", "postgres", "-A", "trust", "--no-locale", "-E", "UTF8"],
                   check=True, stdout=subprocess.DEVNULL)
    subprocess.run([BIN / "pg_ctl", "-D", data, "-l", root / "postgres.log", "-w", "start",
                    "-o", f"-h '' -k {root}"], check=True, stdout=subprocess.DEVNULL)
    try:
        from django.conf import settings
        import django
        settings.configure(
            SECRET_KEY="qualification-locale",
            INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
            DATABASES={"default": {"ENGINE":"django.db.backends.postgresql",
                                  "NAME":"postgres", "USER":"postgres", "HOST":str(root)}},
        )
        django.setup()
        from django.db import connection, connections, transaction
        from psycopg import sql
        from cab_platform.core.models import License
        from cab_platform.license_catalogue import catalogue_rows
        from cab_platform.project_templates import license_names
        from cab_platform.ted_stateful_plan import remove_objects

        with connection.schema_editor() as editor:
            editor.create_model(License)

        def fetch(category):
            try:
                return catalogue_rows(category)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            result = pool.submit(fetch, None)
            data_rows = pool.submit(fetch, "donnees")
            rows, subsets = result.result(), data_rows.result()
        assert len(rows) == 776
        assert {row["name"] for row in rows} == set(license_names())
        assert "ODbL-1.0" in {row["name"] for row in subsets}
        assert "MIT" not in {row["name"] for row in subsets}
        assert all("category" not in row for row in rows)
        assert License.objects.get(pk="ODbL-1.0").category == "donnees"
        assert License.objects.get(pk="CC-BY-4.0").category == "contenus"
        example = License.objects.get(pk="Apache-2.0")
        assert example.version == "2.0" and example.year == 2004
        assert example.word_count > 0 and example.token_count > 0 and example.site_url
        assert fetch(None) == rows and License.objects.count() == 776
        with transaction.atomic(), connection.cursor() as cursor:
            remove_objects(cursor, {"kind":"create-table", "table":"licence", "derived_projection":True}, sql)
            cursor.execute("SELECT to_regclass('public.licence')")
            assert cursor.fetchone() == (None,)
        print("776 licences, filtrage PostgreSQL, concurrence, idempotence et restauration vérifiés.")
    finally:
        subprocess.run([BIN / "pg_ctl", "-D", data, "-m", "fast", "-w", "stop"],
                       check=True, stdout=subprocess.DEVNULL)

change = PROJECT / "openspec/changes/categorize-forgejo-license-catalog"
openspec = "/home/devops/.local/npm/bin/openspec"
if change.is_dir():
    subprocess.run([openspec, "validate", change.name, "--strict"], cwd=PROJECT,
                   env=dict(os.environ, OPENSPEC_TELEMETRY="0"), check=True)
else:
    result = subprocess.run([openspec, "validate", "system-platform", "--type", "spec", "--strict", "--json"],
                            cwd=PROJECT, env=dict(os.environ, OPENSPEC_TELEMETRY="0"),
                            capture_output=True, text=True)
    items = json.loads(result.stdout)["items"]
    assert len(items) == 1 and items[0]["id"] == "system-platform"
    warnings = items[0]["issues"]
    assert result.returncode == 0 and not warnings or result.returncode == 1 and warnings == [
        {"level":"WARNING", "path":f"requirements[{index}]", "message":
         "Requirement text is very long (>500 characters). Move examples and edge cases into scenarios, "
         "or split it into separate requirements that each state one behavior."}
        for index in (62, 73, 81)
    ], warnings
    print("Canon OpenSpec : aucun écart nouveau par rapport aux avertissements de référence.")
