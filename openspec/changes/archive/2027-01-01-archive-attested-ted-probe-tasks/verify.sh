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
export PYTHONPATH="$source_root/src:/usr/lib/cab/python-vendor"
/usr/bin/python3 -B - <<'PY'
import os
from django.conf import settings

settings.configure(
    SECRET_KEY='isolated-ted-probe-cycle',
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

raise SystemExit(bool(DiscoverRunner(verbosity=2).run_tests(
    ['cab_platform.core.tests_concurrent_ted_candidates'],
)))
PY
cd "$source_root"
if [[ -d openspec/changes/archive-attested-ted-probe-tasks ]]; then
    OPENSPEC_TELEMETRY=0 /home/devops/.local/npm/bin/openspec validate archive-attested-ted-probe-tasks --strict
else
    OPENSPEC_TELEMETRY=0 /home/devops/.local/npm/bin/openspec validate system-platform --type spec
    OPENSPEC_TELEMETRY=0 /home/devops/.local/npm/bin/openspec validate publication-cycle --type spec
fi
