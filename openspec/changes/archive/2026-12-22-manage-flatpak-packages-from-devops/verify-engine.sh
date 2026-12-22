#!/usr/bin/env bash
set -euo pipefail

project=${CAB_DEVOPS_CHECK_ROOT:-$(cd -- "$(dirname -- "$0")/../../.." && pwd)}
src=${1:-"$project/src"}
tests="$src/cab_platform/core/tests_flatpak_packages.py"
if [[ -n "${CAB_TEST_DEPLOYMENT:-}" && $# -eq 0 ]]; then
  src=/usr/lib/cab/python
fi
python=${2:-/usr/bin/python3}
vendor=${3:-/usr/lib/cab/python-vendor}
pg_bin=/usr/lib/postgresql/17/bin
tmp=$(mktemp -d)
cleanup() {
  if [[ -f "$tmp/data/postmaster.pid" ]]; then
    "$pg_bin/pg_ctl" -D "$tmp/data" -m fast -w stop >/dev/null
  fi
  rm -rf -- "$tmp"
}
trap cleanup EXIT
port=$("$python" -B - <<'PYPORT'
import socket
with socket.socket() as sock:
    sock.bind(('127.0.0.1', 0))
    print(sock.getsockname()[1])
PYPORT
)
"$pg_bin/initdb" -D "$tmp/data" --auth=trust --no-locale >/dev/null
"$pg_bin/pg_ctl" -D "$tmp/data" -l "$tmp/postgresql.log" -w start \
  -o "-c listen_addresses=127.0.0.1 -c unix_socket_directories='' -p $port" >/dev/null || { cat "$tmp/postgresql.log"; exit 1; }
PYTHONPATH="$src:$vendor" "$python" -B - "$port" "$tests" <<'PY'
import importlib.util
import sys
import unittest

import django
from django.conf import settings

settings.configure(
    SECRET_KEY='isolated-tests',
    INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth', 'cab_platform.core'],
    DATABASES={'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres', 'HOST': '127.0.0.1', 'PORT': sys.argv[1]}},
    USE_TZ=True,
)
django.setup()
module_spec = importlib.util.spec_from_file_location('cab_platform.core.tests_flatpak_packages', sys.argv[2])
module = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(module)
suite = unittest.defaultTestLoader.loadTestsFromModule(module)
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
PY
