#!/usr/bin/env bash
set -euo pipefail

source_root=$(pwd -P)
engine_root="$source_root/src"
if [[ "${CAB_TEST_DEPLOYMENT:-}" == /usr/lib/cab/web ]]; then
    engine_root=/usr/lib/cab/python
fi
python=/usr/bin/python3
pg_bin=/usr/lib/postgresql/17/bin
scratch=$(mktemp -d)
cleanup() {
    if [[ -f "$scratch/data/postmaster.pid" ]]; then
        "$pg_bin/pg_ctl" -D "$scratch/data" -m fast -w stop >/dev/null
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
cd "$scratch"
socket_dir="/proc/$$/cwd"

"$pg_bin/initdb" -D "$scratch/data" --auth=trust --no-locale >/dev/null
"$pg_bin/pg_ctl" -D "$scratch/data" -l "$scratch/postgresql.log" -w start \
    -o "-c listen_addresses='' -c unix_socket_directories=$socket_dir" >/dev/null

export PYTHONPATH="$engine_root:/usr/lib/cab/python-vendor"
tests="$source_root/src/cab_platform/core/tests_database_instances.py"
PYTHONPYCACHEPREFIX="$scratch/pycache" "$python" -m py_compile \
    "$engine_root/cab_platform/database_instances.py" "$tests"
"$python" -B - "$socket_dir" "$tests" <<'PYTHON'
import importlib.util
import sys
import unittest

import django
from django.conf import settings

settings.configure(
    SECRET_KEY='isolated-tests',
    INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth', 'cab_platform.core'],
    DATABASES={'default': {'ENGINE': 'django.db.backends.postgresql',
                           'NAME': 'postgres', 'HOST': sys.argv[1]}},
    USE_TZ=True,
)
django.setup()

from django.db import connection
from cab_platform.core.models import DatabaseInstance

with connection.schema_editor() as editor:
    editor.create_model(DatabaseInstance)

spec = importlib.util.spec_from_file_location('cab_platform.core.tests_database_instances', sys.argv[2])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
suite = unittest.defaultTestLoader.loadTestsFromModule(module)
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
PYTHON
