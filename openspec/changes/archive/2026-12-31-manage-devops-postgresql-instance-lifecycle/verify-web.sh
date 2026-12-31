#!/bin/bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd -P)
[[ -d "$root/frontend" ]] || root=$(dirname -- "$root")
: "${CAB_TEST_DEPLOYMENT:?La recette doit cibler le déploiement TED}"
dist=$CAB_TEST_DEPLOYMENT
if [[ ! -f "$dist/index.html" ]]; then
    dist=""
    for output in "$(dirname -- "$CAB_TEST_DEPLOYMENT")"/.ted-build-*; do
        if [[ -f "$output/index.html" && ( -z "$dist" || "$output" -nt "$dist" ) ]]; then
            dist=$output
        fi
    done
fi
test -f "$dist/index.html"
/usr/bin/node --check "$root/frontend/src/devops-database-instances.browser.mjs"
/usr/bin/node "$root/frontend/src/devops-database-instances.browser.mjs" "$dist"
