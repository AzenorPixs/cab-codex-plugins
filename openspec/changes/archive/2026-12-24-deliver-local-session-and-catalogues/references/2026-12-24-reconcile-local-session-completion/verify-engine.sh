#!/usr/bin/env bash
set -euo pipefail

root=$PWD
pg=/usr/lib/postgresql/17/bin
tmp=$(mktemp -d)
cleanup() {
  if [[ -f "$tmp/data/postmaster.pid" ]]; then
    "$pg/pg_ctl" -D "$tmp/data" -m fast -w stop >/dev/null
  fi
  /usr/bin/python3 -B -c 'from shutil import rmtree; import sys; rmtree(sys.argv[1])' "$tmp"
}
trap cleanup EXIT
"$pg/initdb" -D "$tmp/data" --auth=trust --no-locale --encoding=UTF8 >/dev/null
"$pg/pg_ctl" -D "$tmp/data" -l "$tmp/pg.log" -w start -o "-c listen_addresses= -k $tmp" >/dev/null
"$pg/psql" -X -v ON_ERROR_STOP=1 -h "$tmp" -d postgres \
  -c 'CREATE ROLE cab_app; CREATE ROLE cab_electric;' >/dev/null
cat > "$tmp/isolated_ccab_settings.py" <<'PY'
import os
SECRET_KEY = 'isolated-local-session-fixture'
INSTALLED_APPS = ['django.contrib.contenttypes', 'django.contrib.auth', 'cab_platform.core']
DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres',
                         'HOST': os.environ['CAB_CCAB_TEST_SOCKET']}}
USE_TZ = True
PY
export CAB_CCAB_TEST_SOCKET=$tmp
export DJANGO_SETTINGS_MODULE=isolated_ccab_settings
export PYTHONPATH="$root/src:/usr/lib/cab/python-vendor:$tmp"
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3 -B -m django migrate --noinput -v 0
/usr/bin/python3 -B - <<'PYTEST'
import django
import unittest
django.setup()
suite = unittest.defaultTestLoader.loadTestsFromName('cab_platform.core.tests_local_session_completion')
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
PYTEST
