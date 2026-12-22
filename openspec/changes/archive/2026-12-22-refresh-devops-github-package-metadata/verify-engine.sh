#!/usr/bin/env bash
set -euo pipefail

project=${CAB_DEVOPS_CHECK_ROOT:-$(cd -- "$(dirname -- "$0")/../../.." && pwd)}
exec /usr/bin/bash "$project/openspec/changes/archive/2026-12-22-manage-github-packages-from-devops/verify-engine.sh" "$project/src"
