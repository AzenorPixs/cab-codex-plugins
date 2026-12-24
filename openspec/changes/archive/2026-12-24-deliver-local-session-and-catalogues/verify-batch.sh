#!/usr/bin/env bash
set -euo pipefail

recipes=$(realpath "$(dirname -- "$0")")
root=$PWD
bash "$recipes/references/2026-12-24-reconcile-local-session-completion/verify-engine.sh"
scratch=$(mktemp -d)
cleanup() {
  /usr/bin/python3 -B -c 'from shutil import rmtree; import sys; rmtree(sys.argv[1])' "$scratch"
}
trap cleanup EXIT
cp -R frontend/src frontend/index.html frontend/package.json frontend/tsconfig.json "$scratch/"
deps=${CAB_TEST_FRONTEND_DEPS:-/cab-tmp/cicd-node_modules}
if [[ ! -d "$deps" ]]; then deps=/home/devops/datas/cab/frontend/node_modules; fi
ln -s "$deps" "$scratch/node_modules"
node=/home/devops/node/current/bin/node
(
  cd "$scratch"
  "$node" node_modules/typescript/bin/tsc --noEmit
  "$node" node_modules/vite/bin/vite.js build --outDir web
)
"$node" "$root/frontend/devops-package-catalogues.browser.mjs" "$scratch/web"
"$node" "$recipes/references/2026-12-24-restore-title-page-gap/verify-web.mjs" "$scratch/web"
