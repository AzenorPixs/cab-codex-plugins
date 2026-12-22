#!/usr/bin/env bash
set -euo pipefail
export OPENSPEC_TELEMETRY=0
cli=/home/devops/.local/npm/bin/openspec
change=manage-apt-packages-and-repositories-from-devops
if [[ -d "openspec/changes/$change" ]]; then
  exec "$cli" validate "$change" --strict
fi
/usr/bin/python3 -B - "$cli" "$change" <<'PY'
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

cli, change = sys.argv[1:]
archive, = Path('openspec/changes/archive').glob('????-??-??-' + change)
canonical = Path('openspec/specs/system-platform/spec.md')
full = canonical.read_text(encoding='utf-8').rstrip()
delta = (archive / 'specs/system-platform/spec.md').read_text(encoding='utf-8')
assert delta.startswith('## ADDED Requirements\n')
addition = '\n\n' + delta.removeprefix('## ADDED Requirements').strip()
assert full.endswith(addition), 'Les exigences archivées doivent correspondre au delta synchronisé'

def validate(root, item, kind):
    result = subprocess.run([cli, 'validate', item, '--type', kind, '--strict', '--json'],
                            cwd=root, check=False, capture_output=True, text=True)
    parsed, = json.loads(result.stdout)['items']
    return result.returncode, parsed['issues']

with tempfile.TemporaryDirectory() as directory:
    temporary = Path(directory)
    prior = temporary / canonical
    prior.parent.mkdir(parents=True)
    prior.write_text(full.removesuffix(addition) + '\n', encoding='utf-8')
    shutil.copyfile('openspec/config.yaml', temporary / 'openspec/config.yaml')
    shutil.copytree(archive, temporary / 'openspec/changes' / change)
    assert validate(temporary, change, 'change') == (0, [])
    before, after = validate(temporary, 'system-platform', 'spec'), validate('.', 'system-platform', 'spec')
    assert before == after and all(item['level'] == 'WARNING' for item in after[1]), (before, after)
    print(f'Delta archivé strict valide, intégré à l’identique, {len(after[1])} avertissements préexistants.')
PY
