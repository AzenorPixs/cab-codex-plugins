#!/bin/bash
set -euo pipefail

source_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd -P)
[[ -d "$source_root/src" ]] || source_root=$(dirname -- "$source_root")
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
if [[ -d "${CAB_TEST_DEPLOYMENT:-/nonexistent}/src/cab_platform" ]]; then
    export PYTHONPATH="$CAB_TEST_DEPLOYMENT/src:$PYTHONPATH"
elif [[ -z "${CAB_TEST_DEPLOYMENT:-}" ]]; then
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
from cab_platform import apt_packages, database_instances

names = ['cab_platform.core.tests_database_instances', 'cab_platform.core.tests_apt_packages']
sources = [Path(os.environ['CAB_RECIPE_SOURCE']) / 'src/cab_platform/core' / (name.rsplit('.', 1)[1] + '.py')
           for name in names]
import sys
with tempfile.TemporaryDirectory() as cache:
    inputs = [Path(module.__file__) for module in (database_instances, apt_packages)]
    inputs.append(Path(database_instances.__file__).parent / 'core/api.py')
    for index, file in enumerate([*inputs, *sources]):
        py_compile.compile(str(file), cfile=str(Path(cache) / f'{index}.pyc'), doraise=True)
for name, source in zip(names, sources, strict=True):
    spec = importlib.util.spec_from_file_location(name, source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    setattr(sys.modules['cab_platform.core'], name.rsplit('.', 1)[1], module)
    spec.loader.exec_module(module)
import unittest

django_failures = DiscoverRunner(verbosity=2).run_tests(names[:1])
apt_suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[names[1]])
apt_result = unittest.TextTestRunner(verbosity=2).run(apt_suite)
raise SystemExit(bool(django_failures or not apt_result.wasSuccessful()))
PY
