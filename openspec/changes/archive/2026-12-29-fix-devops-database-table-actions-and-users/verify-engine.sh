#!/bin/bash
set -euo pipefail

source_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd -P)
scratch=$(mktemp -d)
postgres_bin=/usr/lib/postgresql/17/bin
cleanup() {
    if [[ -f "$scratch/pg/postmaster.pid" ]]; then
        "$postgres_bin/pg_ctl" -D "$scratch/pg" -m fast -w stop >/dev/null
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
"$postgres_bin/initdb" -D "$scratch/pg" --no-locale --encoding=UTF8 --auth=trust --username=cab_test >/dev/null
"$postgres_bin/pg_ctl" -D "$scratch/pg" -l "$scratch/postgresql.log" \
    -o "-c listen_addresses= -c unix_socket_directories=$scratch" -w start >/dev/null
/usr/bin/psql -Xwq -v ON_ERROR_STOP=1 -h "$scratch" -U cab_test -d postgres \
    -c 'CREATE ROLE cab NOLOGIN' -c 'CREATE ROLE cab_electric NOLOGIN'
export CAB_RECIPE_SOCKET="$scratch"
export CAB_RECIPE_SOURCE="$source_root"
export PYTHONPATH="/usr/lib/cab/python:/usr/lib/cab/python-vendor"
if [[ -z "${CAB_TEST_DEPLOYMENT:-}" ]]; then
    export PYTHONPATH="$source_root/src:$PYTHONPATH"
fi
/usr/bin/python3 -B - <<'PY'
import importlib.util
import os
import py_compile
import tempfile
from pathlib import Path
from django.conf import settings

settings.configure(
    SECRET_KEY='isolated-postgresql-recipe',
    INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes',
                    'django.contrib.sessions', 'cab_platform.core'],
    DATABASES={'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres',
                           'USER': 'cab_test', 'HOST': os.environ['CAB_RECIPE_SOCKET']}},
    DEFAULT_AUTO_FIELD='django.db.models.BigAutoField',
    USE_TZ=True,
)

import django
django.setup()
from django.test.runner import DiscoverRunner
from cab_platform import database_instances

name = 'cab_platform.core.tests_database_instances'
source = Path(os.environ['CAB_RECIPE_SOURCE']) / 'src/cab_platform/core/tests_database_instances.py'
with tempfile.TemporaryDirectory() as cache:
    for index, file in enumerate((Path(database_instances.__file__), source)):
        py_compile.compile(str(file), cfile=str(Path(cache) / f'{index}.pyc'), doraise=True)
spec = importlib.util.spec_from_file_location(name, source)
module = importlib.util.module_from_spec(spec)
import sys
sys.modules[name] = module
setattr(sys.modules['cab_platform.core'], 'tests_database_instances', module)
spec.loader.exec_module(module)
raise SystemExit(bool(DiscoverRunner(verbosity=2).run_tests([name])))
PY
