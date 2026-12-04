"""Contrôle du transfert OpenSpec avant et après le retrait CAB."""
import hashlib
import json
from pathlib import Path
import re


history = Path(__file__).resolve().parent
replacement = history.parent
openspec = next(parent for parent in replacement.parents if parent.name == 'openspec')
archives = openspec / 'changes' / 'archive'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(name):
    return json.loads((history / name).read_text())


def completed(path):
    return dict(re.findall(r'^- \[x\] (\d+(?:\.\d+)*)(?:\.\s+|\s+)(.+)$', path.read_text(), re.M))


def requirements(path):
    return dict(re.findall(
        r'^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement:|^## (?:REMOVED|MODIFIED|ADDED) Requirements|\Z)',
        path.read_text(), re.M | re.S,
    ))


def scenarios(body):
    return {match.strip() for match in
            re.findall(r'^#### Scenario: [^\n]+\n.*?(?=^#### Scenario:|\Z)', body, re.M | re.S)}


empreintes = read_json('empreintes.json')
assert len(empreintes) == 10
for relative, expected in empreintes.items():
    assert sha(replacement / relative) == expected, relative
    original = archives.joinpath(*Path(relative).parts[1:])
    if original.parent.exists():
        assert sha(original) == expected, original

reprise = read_json('reprise.json')
sgs = {row['archive']: row['sha256'] for row in read_json('sgs.json')}
assert set(reprise) == set(sgs) and len(reprise) == 2
targets = completed(replacement / 'tasks.md')
for archive, rows in reprise.items():
    name = Path(archive).name
    source = history / name
    original_tasks = completed(source / 'tasks.md')
    assert set(original_tasks) == {row['source'] for row in rows}
    assert sha(source / 'STATISTICS.md') == sgs[archive]
    for row in rows:
        assert targets[row['target']] == original_tasks[row['source']]
        assert sha(replacement / row['path']) == row['sha256']

nv, git = (history / Path(path).name for path in reprise)
for capability, kept, merged in (
    ('system-platform', 'Versionnage du RUN selon les mandats', 'Publication Git avec version conservée'),
    ('action-catalog', 'Distribution du mandat NV', 'Distribution des mandats Git'),
):
    filename = Path('specs') / capability / 'spec.md'
    nv_rules = requirements(nv / filename)
    git_rules = requirements(git / filename)
    delta = requirements(replacement / filename)
    assert scenarios(delta[kept]) == scenarios(nv_rules[kept]) | scenarios(git_rules[merged])
    canon = requirements(openspec / filename)
    if replacement.parent == archives:
        assert canon[kept].strip() == delta[kept].strip()
        assert merged not in canon
    for legacy in (nv_rules, git_rules):
        for title, body in legacy.items():
            if title not in (kept, merged):
                assert canon[title].strip() == body.strip(), title

print('Couverture vérifiée : sept exigences d’origine, huit tâches et dix fichiers repris.')
