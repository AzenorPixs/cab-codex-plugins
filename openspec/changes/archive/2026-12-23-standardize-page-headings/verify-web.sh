#!/usr/bin/env bash
set -euo pipefail

node_root=/home/devops/node/current/bin
export PATH="$node_root:$PATH"
recipe="$(dirname "${BASH_SOURCE[0]}")/verify-web.mjs"
scratch="$(mktemp -d "${TMPDIR:-/tmp}/cab-page-headings.XXXXXXXX")"
trap 'rm -rf -- "$scratch"' EXIT
cp -R frontend/src frontend/index.html frontend/package.json frontend/tsconfig.json "$scratch/"
dependencies="${CAB_FRONTEND_NODE_MODULES:-${TMPDIR:-/tmp}/page-headings-node-modules}"
test -x "$dependencies/.bin/tsc"
test -x "$dependencies/.bin/vite"
ln -s "$dependencies" "$scratch/node_modules"
(
  cd "$scratch"
  ./node_modules/.bin/tsc --noEmit
  ./node_modules/.bin/vite build --outDir web
)
node "$recipe" "$scratch/web"
