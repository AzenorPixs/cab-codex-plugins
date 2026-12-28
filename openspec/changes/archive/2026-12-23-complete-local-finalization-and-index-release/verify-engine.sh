#!/usr/bin/env bash
set -euo pipefail

root=$PWD
pg=/usr/lib/postgresql/17/bin
tmp=$(mktemp -d)
cleanup() {
  if [[ -f "$tmp/data/postmaster.pid" ]]; then
    "$pg/pg_ctl" -D "$tmp/data" -m fast -w stop >/dev/null
  fi
  rm -r -- "$tmp"
}
trap cleanup EXIT
"$pg/initdb" -D "$tmp/data" --auth=trust --no-locale --encoding=UTF8 >/dev/null
"$pg/pg_ctl" -D "$tmp/data" -l "$tmp/pg.log" -w start -o "-c listen_addresses= -k $tmp" >/dev/null
cat > "$tmp/local_closure_settings.py" <<'PY'
import os
SECRET_KEY = 'isolated-local-closure-fixture'
INSTALLED_APPS = ['django.contrib.contenttypes', 'django.contrib.auth', 'cab_platform.core']
DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres',
                         'HOST': os.environ['CAB_CLOSURE_TEST_SOCKET']}}
USE_TZ = True
PY
export CAB_CLOSURE_TEST_SOCKET=$tmp
export DJANGO_SETTINGS_MODULE=local_closure_settings
export PYTHONPATH="$root/src:/usr/lib/cab/python-vendor:$tmp"
/usr/bin/python3 -B - <<'PY'
import django
import unittest
django.setup()
suite = unittest.defaultTestLoader.loadTestsFromName('cab_platform.core.tests_local_finalization')
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
PY
