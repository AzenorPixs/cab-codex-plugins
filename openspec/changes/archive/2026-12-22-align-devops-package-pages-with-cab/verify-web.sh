#!/usr/bin/env bash
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
if [[ -n "${CAB_TEST_DEPLOYMENT:-}" ]]; then
  exec /usr/bin/python3 -B "$script_dir/verify-pages.py" fixture "$CAB_TEST_DEPLOYMENT"
fi
deps=/home/devops/datas/cab/frontend/node_modules
node=/home/devops/node/current/bin/node
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/frontend"
cp frontend/index.html frontend/package.json frontend/tsconfig.json "$tmp/frontend/"
cp -r frontend/src "$tmp/frontend/"
ln -s "$deps" "$tmp/frontend/node_modules"
"$node" "$deps/typescript/bin/tsc" --noEmit -p "$tmp/frontend/tsconfig.json"
"$node" "$deps/vite/bin/vite.js" build "$tmp/frontend" --outDir "$tmp/web"
/usr/bin/python3 -B "$script_dir/verify-pages.py" fixture "$tmp/web"
