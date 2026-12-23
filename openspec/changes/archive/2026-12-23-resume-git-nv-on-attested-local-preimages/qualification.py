from contextlib import nullcontext
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

PROJECT = Path(__file__).resolve().parents[2]
if PROJECT.name == 'openspec':
    PROJECT = PROJECT.parent
elif PROJECT.name == 'changes':
    PROJECT = PROJECT.parent.parent
sys.path[:0] = [str(PROJECT / 'src'), '/usr/lib/cab/python-vendor']

from django.conf import settings
import django

settings.configure(
    SECRET_KEY='qualification-locale',
    INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes', 'cab_platform.core'],
    DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
)
django.setup()

ARCHIVE = '2026-12-16-resume-versioned-delivery-on-verified-projection'
support = importlib.util.spec_from_file_location('versioned_qualification',
    PROJECT / 'openspec/changes/archive' / ARCHIVE / 'qualification.py')
baseline = importlib.util.module_from_spec(support)
support.loader.exec_module(baseline)


class PreservedProjectionTest(unittest.TestCase):
    def setUp(self):
        fixture = baseline.ProjectionTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.fixture = fixture
        self.recovery = fixture.recovery
        self.current = fixture.current
        self.current.tag_oid = ''
        self.current.plan.update(scope='change', git_only=True, preserve_version=True,
                                 project_version_after_commit=False, source_revision='revision',
                                 publication_ref='publication-stage-1')

    def test_candidate_requires_nv_and_retained_local_edits(self):
        recovery = self.recovery
        current = self.current
        self.assertTrue(recovery.preserved_projection_candidate(current))
        self.assertFalse(recovery.versioned_projection_candidate(current))
        for key, value in (('scope', 'project'), ('git_only', False),
                           ('preserve_version', False), ('project_version_after_commit', True)):
            with self.subTest(key=key), patch.dict(current.plan, {key: value}):
                self.assertFalse(recovery.preserved_projection_candidate(current))
        with patch.object(current, 'tag_oid', 'unexpected-tag'):
            self.assertFalse(recovery.preserved_projection_candidate(current))
        with patch.dict(current.plan['workspace_projection'], {'pending': ['another-path']}):
            self.assertFalse(recovery.preserved_projection_candidate(current))
        with patch.dict(self.fixture.conflict, {'reason': 'local-file-changed-during-inspection'}):
            self.assertFalse(recovery.preserved_projection_candidate(current))

    def test_shared_preimage_projection_preserves_commit_and_is_idempotent(self):
        from cab_platform import git_workspaces

        recovery = self.recovery
        current = self.current
        current.project_id = current.run.project_id = 'project'
        current.run.run_id = 'run'
        current.save = Mock()
        current.refresh_from_db = Mock()
        current.executor = {}
        events, queued = [], []
        actor = SimpleNamespace(pk='system-admin')
        query = Mock()
        query.select_related.return_value.filter.return_value.first.return_value = current
        query.select_for_update.return_value.select_related.return_value.get.return_value = current

        def record(run, event, data):
            if event == recovery.PRESERVED_RESUMED:
                events.append(data)

        request = {'project_id': 'project', 'run_id': 'run', 'delivery_id': 1}
        boundary = self.fixture.boundary
        with (patch.object(recovery, 'admin'),
              patch.object(recovery, 'git_guard', side_effect=nullcontext),
              patch.object(recovery, 'snapshot', side_effect=lambda row: {'preserved_projection_boundary': boundary(row)}),
              patch.object(recovery, 'versioned_projection_boundary', side_effect=boundary),
              patch.object(git_workspaces, 'projection_for_delivery', side_effect=self.fixture.observed),
              patch.object(recovery, 'observe_forges', return_value={'forges': []}),
              patch.object(recovery, 'identity', return_value={'pid': 1}),
              patch.object(recovery, 'resume_observation', return_value='recovery'),
              patch.object(recovery.GitDelivery, 'objects', query),
              patch.object(recovery.Project, 'objects'),
              patch.object(recovery.Event.objects, 'filter',
                           side_effect=lambda *a, **k: SimpleNamespace(first=lambda: SimpleNamespace(data=events[0]) if events else None)),
              patch.object(recovery.c, 'run_scope', return_value=current.run),
              patch.object(recovery.c, 'revision', return_value='revision'),
              patch.object(recovery.c, 'event', side_effect=record),
              patch.object(recovery.transaction, 'atomic', side_effect=nullcontext),
              patch.object(recovery.transaction, 'on_commit', side_effect=queued.append),
              patch.object(recovery.delivery, '_delivery_view', return_value={}),
              patch.object(recovery.delivery, '_launch_delivery') as launch):
            preview = recovery.dispatch(actor, {**request, 'action': recovery.ACTIONS[0]})
            command = {**request, 'action': recovery.ACTIONS[1], 'request_id': 'test-local-preimages',
                       'expected_digest': preview['expected_digest'],
                       'authorization': 'Qualification de la reprise du même reçu GIT NV.'}
            accepted = recovery.dispatch(actor, command)
            self.assertEqual(accepted['receipt'], recovery.dispatch(actor, command)['receipt'])
            self.assertEqual(len(queued), 1)
            queued[0]()
            launch.assert_called_once_with(1)
        receipt = accepted['receipt']
        self.assertFalse(receipt['commit_replayed'])
        self.assertEqual(receipt['commit'], self.fixture.git('rev-parse', 'HEAD'))
        self.assertEqual(receipt['tag_oid'], '')
        self.assertEqual(self.fixture.git('tag', '--list'), '')
        self.assertEqual(self.fixture.path.read_bytes(), self.fixture.candidate)
        backup = receipt['preserved_projection_boundary']['files'][0]['backup_ref']
        self.assertEqual(self.fixture.git('cat-file', 'blob', backup), self.fixture.original.decode().strip())
        self.assertEqual(current.plan['workspace_projection']['state'], 'SYNCHRONIZED')

    def test_overlapping_edit_uses_exact_qualified_import(self):
        from cab_platform import git_workspaces

        recovery = self.recovery
        current = self.current
        path = self.fixture.path.name
        private = self.enterContext(baseline.TemporaryDirectory())
        qualified = Path(private) / path
        qualified.write_bytes(self.fixture.candidate)
        captured = self.fixture.captured
        current.git_index = SimpleNamespace(origin={
            'git_write_capture': {path: {'file': captured}},
            'staged_sources': [path],
        })
        current.plan['git'] = {'paths': [path]}
        current.run = SimpleNamespace()
        workspace = {'state': 'PREPARED', 'root': private, 'initial_files': {path: captured}}
        import subprocess
        actual = subprocess.run

        def command(argv, *args, **kwargs):
            if argv[:2] == ['/usr/bin/git', 'merge-file']:
                return SimpleNamespace(returncode=1, stdout=b'conflicting edit')
            return actual(argv, *args, **kwargs)

        with (patch.object(git_workspaces, 'view', return_value=workspace),
              patch.object(subprocess, 'run', side_effect=command)):
            proof, _ = recovery.projection_file(current, self.fixture.conflict, captured)
            self.assertTrue(proof['pending'])
            qualified.write_bytes(b'divergent qualified file')
            with self.assertRaisesRegex(recovery.c.Refused, 'postcommit-local-projection-import-unproven'):
                recovery.projection_file(current, self.fixture.conflict, captured)
        self.assertEqual(self.fixture.path.read_bytes(), self.fixture.original)
        self.assertEqual(self.fixture.git('for-each-ref', 'refs/cab/projection-preimages'), '')

    def test_later_local_edit_refuses_projection(self):
        self.fixture.path.write_bytes(b'local edit after worktree admission\n')
        with self.assertRaisesRegex(self.recovery.c.Refused, 'postcommit-local-projection-file-divergent'):
            self.recovery.projection_file(self.current, self.fixture.conflict, self.fixture.captured, apply=True)
        self.assertEqual(self.fixture.path.read_bytes(), b'local edit after worktree admission\n')
        self.assertEqual(self.fixture.git('for-each-ref', 'refs/cab/projection-preimages'), '')


if __name__ == '__main__':
    loader = unittest.defaultTestLoader
    tests = unittest.TestSuite([loader.loadTestsFromTestCase(baseline.ProjectionTest),
                                loader.loadTestsFromTestCase(PreservedProjectionTest)])
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful())
