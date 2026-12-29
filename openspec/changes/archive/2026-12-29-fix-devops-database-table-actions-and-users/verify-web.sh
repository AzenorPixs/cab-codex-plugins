#!/bin/bash
set -euo pipefail

source_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd -P)
: "${CAB_TEST_DEPLOYMENT:?La recette doit cibler le déploiement TED}"
node=/usr/bin/node
"$node" --check "$source_root/frontend/src/devops-database-instances.browser.mjs"
"$node" "$source_root/frontend/src/devops-database-instances.browser.mjs" "$CAB_TEST_DEPLOYMENT"
