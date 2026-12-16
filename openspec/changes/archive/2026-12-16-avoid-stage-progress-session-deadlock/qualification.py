"""Recette PostgreSQL de validation et de collecte concurrentes."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import py_compile
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src" / "cab_platform").is_dir())
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django
import psycopg

settings.configure(
    SECRET_KEY="qualification-locale",
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
)
django.setup()

from cab_platform import session_stage_progress as progress

BIN = Path("/usr/lib/postgresql/17/bin")


def concurrent_progress(connect, *, previous):
    run_locked, session_locked = Event(), Event()

    def validate_stage():
        try:
            with psycopg.connect(**connect) as db:
                db.execute("SELECT id FROM runs WHERE id = 1 FOR UPDATE")
                run_locked.set()
                assert session_locked.wait(4)
                if previous:
                    db.execute("SELECT id FROM sessions WHERE id = 1 FOR UPDATE")
                    return "ancien"
                result = progress.refresh_progress(SimpleNamespace(pk=1, run_id="premier"))
                db.execute("UPDATE runs SET completed = %s WHERE id = 1", (result["completed"],))
            return "validée"
        except psycopg.errors.DeadlockDetected as error:
            return error.sqlstate

    def collect_statistics():
        try:
            with psycopg.connect(**connect) as db:
                db.execute("SELECT id FROM sessions WHERE id = 1 FOR NO KEY UPDATE")
                session_locked.set()
                assert run_locked.wait(4)
                db.execute("SELECT id FROM runs WHERE id = 1 FOR NO KEY UPDATE")
            return "collectée"
        except psycopg.errors.DeadlockDetected as error:
            return error.sqlstate

    with ThreadPoolExecutor(2) as pool:
        validation = pool.submit(validate_stage)
        statistics = pool.submit(collect_statistics)
        return validation.result(), statistics.result()


with TemporaryDirectory(prefix="cab-pg-") as temp:
    root = Path(temp)
    py_compile.compile(str(PROJECT / "src/cab_platform/session_stage_progress.py"),
                       cfile=str(root / "session_stage_progress.pyc"), doraise=True)
    data = root / "data"
    subprocess.run([BIN / "initdb", "-D", data, "-U", "postgres", "-A", "trust", "--no-locale", "-E", "UTF8"],
                   check=True, stdout=subprocess.DEVNULL)
    subprocess.run([BIN / "pg_ctl", "-D", data, "-l", root / "postgres.log", "-w", "start",
                    "-o", f"-h '' -k {root}"], check=True, stdout=subprocess.DEVNULL)
    try:
        connect = {"host": str(root), "dbname": "postgres", "user": "postgres",
                   "options": "-c statement_timeout=5000 -c deadlock_timeout=100"}
        with psycopg.connect(**connect, autocommit=True) as db:
            db.execute("CREATE TABLE sessions (id int PRIMARY KEY)")
            db.execute("CREATE TABLE runs (id int PRIMARY KEY, completed int NOT NULL)")
            db.execute("INSERT INTO sessions VALUES (1)")
            db.execute("INSERT INTO runs VALUES (1, 11), (2, 4)")
        assert "40P01" in concurrent_progress(connect, previous=True)
        reference = {"completed": 12, "total": 12, "last_stage": "Clôture"}
        with (patch.object(progress, "read_progress", return_value=reference) as read,
              patch.object(progress, "save_progress", side_effect=AssertionError("Écriture native en cours"))):
            assert concurrent_progress(connect, previous=False) == ("validée", "collectée")
            read.assert_called_once()
        with psycopg.connect(**connect) as db:
            assert db.execute("SELECT completed FROM runs ORDER BY id").fetchall() == [(12,), (4,)]
        print("PostgreSQL 17 : interblocage historique reproduit. Validation et collecte concurrentes réussies avec le correctif.")
    finally:
        subprocess.run([BIN / "pg_ctl", "-D", data, "-m", "fast", "-w", "stop"],
                       check=True, stdout=subprocess.DEVNULL)
