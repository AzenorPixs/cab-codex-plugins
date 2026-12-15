"""Recette du contrat TED de bascule et restauration sans migration."""

from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

ROOT = next(parent for parent in Path(__file__).resolve().parents
            if (parent / 'src/cab_platform').is_dir())
sys.path.insert(0, str(ROOT / 'src'))

from cab_platform import ted_stateful, ted_stateful_cab, ted_stateful_plan
from cab_platform.ted_web import WebDeploymentError


def digest(text):
    return sha256(text.encode()).hexdigest()


SOURCE = 'src/cab_platform/example.py'
RUNTIME_PATH = 'python/cab_platform/example.py'
WEB = 'frontend/src/example.tsx'
SCHEMA = digest('schema')
BASE = {'runtime': digest('ancien'), 'schema': SCHEMA}
CANDIDATE = {'runtime': digest('nouveau'), 'schema': SCHEMA}
PLAN = {'migration': None, 'operations': []}


class MixedRevisionTest(unittest.TestCase):
    def assert_approved(self, paths, plan, *, refused=False):
        scope = {'project': digest('projet'), 'run': 'run-recette', 'generation': 1}
        offered = {path: {'content': path, 'sha256': digest(path)} for path in paths}
        packet = {'identity': scope, 'files': offered, 'source': digest('source'), 'web': digest('web')}
        packet['operation'] = ted_stateful_plan.canonical_digest({
            **scope, 'source': packet['source'], 'web': packet['web'],
        })
        declared = {**plan, 'identity': scope,
                    'files': {path: entry['sha256'] for path, entry in offered.items()}}
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            path = directory / (ted_stateful_plan.canonical_digest(scope) + '.json')
            path.write_text(json.dumps(declared), encoding='utf-8')
            path.chmod(0o600)
            with patch.object(ted_stateful_plan, 'trusted', side_effect=lambda path, **_: path.stat()):
                if refused:
                    with self.assertRaisesRegex(WebDeploymentError, 'ted-stateful-plan-invalid'):
                        ted_stateful_plan.approved_plan(directory, packet)
                else:
                    self.assertEqual(ted_stateful_plan.approved_plan(directory, packet), declared)

    def test_exact_approved_runtime_plan_preserves_migration_contract(self):
        migration = '0107_example'
        migration_path = ted_stateful_plan.MIGRATION_PATH + migration + '.py'
        operations = [{'kind': 'add-columns', 'table': 'example',
                       'columns': {'added': 'text'}, 'electric': False}]
        self.assert_approved([SOURCE, WEB], PLAN)
        self.assert_approved([SOURCE, WEB, migration_path],
                             {'migration': migration, 'operations': operations})
        self.assert_approved([WEB], PLAN, refused=True)
        self.assert_approved([SOURCE, migration_path], PLAN, refused=True)
        self.assert_approved([SOURCE, WEB], {'migration': None, 'operations': operations}, refused=True)
        self.assert_approved([SOURCE, WEB], {'migration': migration, 'operations': operations}, refused=True)

    def test_controller_distinguishes_runtime_change_from_identical_pair(self):
        controller = object.__new__(ted_stateful.Controller)
        controller.adapters = {('test', 'test'): (Path('/app/hook'), digest('hook'))}
        controller.journal = Path('/inutilise')
        controller.lock = threading.RLock()
        operation = digest('operation')
        packet = {'target': 'test', 'adapter': 'test', 'operation': operation, 'baseline': BASE,
                  'files': {SOURCE: {'content': SOURCE, 'sha256': digest(SOURCE)}},
                  'source': digest('source'), 'web': digest('web'), 'identity': {}}
        revision = dict(CANDIDATE, state='PREPARED')
        with patch.object(ted_stateful, 'read_json', return_value={}), \
                patch.object(ted_stateful, 'atomic_json'), \
                patch.object(controller, 'execute', side_effect=[dict(BASE, state='BASELINE'), revision]):
            self.assertEqual(controller.dispatch('prepare', packet)['runtime'], CANDIDATE['runtime'])
        with patch.object(ted_stateful, 'read_json', return_value={}), \
                patch.object(controller, 'execute',
                             side_effect=[dict(BASE, state='BASELINE'), dict(BASE, state='PREPARED')]):
            with self.assertRaisesRegex(WebDeploymentError, 'ted-stateful-plan-invalid'):
                controller.dispatch('prepare', packet)

    def test_apply_and_restore_only_observe_postgresql(self):
        adapter = ted_stateful_cab.CabAdapter()
        current = dict(BASE)
        changes = {RUNTIME_PATH: {'before': 'ancien', 'after': 'nouveau', 'mode': 0o644}}

        def write_runtime(path, entry, restore):
            self.assertEqual(path, RUNTIME_PATH)
            current['runtime'] = digest(entry['before' if restore else 'after'])

        def observe(mode, files):
            self.assertEqual(mode, 'observe')
            self.assertEqual(files[RUNTIME_PATH], current['runtime'])
            return dict(current)

        with patch.object(ted_stateful_cab, 'atomic_json'), \
                patch.object(adapter, 'preflight', side_effect=lambda: (dict(current), {})), \
                patch.object(adapter, 'runtime_files', side_effect=lambda: {RUNTIME_PATH: current['runtime']}), \
                patch.object(adapter, 'write_runtime', side_effect=write_runtime) as writes, \
                patch.object(adapter, 'database', side_effect=observe) as database, \
                patch.object(adapter, 'reload') as reload:
            journal = Path('/inutilise')
            data = {'state': 'PREPARED', 'baseline': BASE, 'candidate': CANDIDATE,
                    'changes': changes, 'plan': PLAN}
            self.assertEqual(adapter.transition(journal, data, restore=False), CANDIDATE)
            self.assertEqual(adapter.observe(journal, data), (CANDIDATE, 'APPLIED'))
            self.assertEqual(adapter.transition(journal, data, restore=True), BASE)
            self.assertEqual(adapter.observe(journal, data), (BASE, 'RESTORED'))
            self.assertEqual(database.call_count, 2)
            self.assertEqual(writes.call_count, 2)
            self.assertEqual(reload.call_count, 2)

    def test_prepare_refuses_schema_drift(self):
        adapter = ted_stateful_cab.CabAdapter()
        with patch.object(ted_stateful_cab, 'approved_plan', return_value=PLAN), \
                patch.object(adapter, 'preflight', return_value=(BASE, {})), \
                patch.object(adapter, 'runtime_changes', return_value={}), \
                patch.object(adapter, 'database', return_value={**CANDIDATE, 'schema': digest('dérive')}):
            with self.assertRaisesRegex(WebDeploymentError, 'ted-stateful-schema-divergent'):
                adapter.prepare({'baseline': BASE, 'files': {}}, Path('/inutilise'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
