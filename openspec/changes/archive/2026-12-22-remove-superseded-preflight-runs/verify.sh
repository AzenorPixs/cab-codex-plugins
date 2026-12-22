#!/usr/bin/env bash
set -euo pipefail

root=$PWD
recipe="$(dirname -- "$0")/verify-replacement.py"
pg=/usr/lib/postgresql/17/bin
tmp=$(mktemp -d)
cleanup() {
  if [[ -f "$tmp/data/postmaster.pid" ]]; then
    "$pg/pg_ctl" -D "$tmp/data" -m fast -w stop >/dev/null
  fi
  rm -rf -- "$tmp"
}
trap cleanup EXIT
mkdir "$tmp/socket"
"$pg/initdb" -D "$tmp/data" --auth=trust --no-locale >/dev/null
"$pg/pg_ctl" -D "$tmp/data" -l "$tmp/postgres.log" -w start \
  -o "-c listen_addresses='' -c unix_socket_directories=$tmp/socket" >/dev/null
PYTHONPATH="$root/src:/usr/lib/cab/python-vendor" /usr/bin/python3 -B "$recipe" "$tmp/socket" "$tmp"
