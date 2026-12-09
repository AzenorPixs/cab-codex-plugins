"""Recette de projection des tâches et de l’archive attestée."""

from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

SOURCE = next(parent for parent in Path(__file__).resolve().parents
              if (parent / 'src/cab_platform/core/monitor.py').is_file())
sys.dont_write_bytecode = True
sys.path[:0] = [str(SOURCE / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale',
                   DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}})
django.setup()

from django.db import connection
from cab_platform import change_catalogue
from cab_platform.core import monitor
from cab_platform.core.models import GitDelivery, SessionProjection
from cab_platform.statistics_watch import Watcher


def run_base(root, pk):
    project = SimpleNamespace(root=str(root))
    change = SimpleNamespace(pk='change', project=project, identifier='avancee', source_path='',
                             source_state='open', tasks_done=1, tasks_total=2, tasks_sha256='partage',
                             observed_at=None, task_records=Mock())
    run = SimpleNamespace(pk=pk, project=project, stage=6, state='WORKING', generation=1,
                          change=change.identifier, change_record=change,
                          configuration={'git_worktree': {}})
    return run


class WorktreeTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def tasks(self, root, body):
        path = root / 'openspec/changes/avancee/tasks.md'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding='utf-8')
        return path

    def test_isolation_et_mode_partage(self):
        run = run_base(self.root, 1)
        shared = self.tasks(self.root, '- [x] Partagé\n- [ ] Autre\n')
        left = self.root / 'gauche'
        right = self.root / 'droite'
        path = self.tasks(left, '- [x] Gauche\n')
        self.tasks(right, '- [ ] Droite\n')
        with patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', 'root': str(left)}):
            result = monitor.observe_worktree_tasks(run)
            self.assertEqual((result['tasks_done'], result['tasks_total']), (1, 1))
            self.assertEqual(result['tasks'][0]['label'], 'Gauche')
            path.write_text('- [x] Renommée\n')
            renamed = monitor.observe_worktree_tasks(run)
            self.assertNotEqual(result['tasks_sha256'], renamed['tasks_sha256'])
            self.assertEqual(result['tasks_done'], renamed['tasks_done'])
        with patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', 'root': str(right)}):
            result = monitor.observe_worktree_tasks(run)
            self.assertEqual((result['tasks_done'], result['tasks_total']), (0, 1))
            self.assertEqual(result['tasks'][0]['label'], 'Droite')
        self.assertIn('Partagé', shared.read_text())
        self.assertEqual(monitor.observe_tasks(run.change_record)['tasks_total'], 2)
        run.configuration = {}
        run.change_record.task_records.filter.return_value = []
        self.assertEqual(monitor.run_change_record(run)['source_kind'], 'project')

    def test_absence_et_conservation(self):
        run = run_base(self.root, 1)
        root = self.root / 'isole'
        path = self.tasks(root, '- [x] Connue\n')
        with patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', 'root': str(root)}):
            previous = monitor.merge_worktree_observation({}, monitor.observe_worktree_tasks(run), 1)
            path.unlink()
            result = monitor.merge_worktree_observation(previous, monitor.observe_worktree_tasks(run), 1)
        self.assertEqual(result['source_state'], 'unavailable')
        self.assertEqual(result['tasks_done'], 1)
        self.assertEqual(monitor.merge_worktree_observation(previous, {'source_state': 'unavailable'}, 2),
                         {'source_state': 'unavailable', 'generation': 2})

    def test_evenement_isole_limite_aux_taches(self):
        watcher = Watcher()
        self.addCleanup(watcher.close)
        watcher.watches[123] = ('projet', 'worktree-tasks')
        watcher.observe_event(123, 8, 'tasks.md', 10)
        self.assertEqual(watcher.tasks_dirty, {'projet'})
        self.assertEqual(watcher.dirty, {})
        self.assertEqual(watcher.env_dirty, {})

    def test_archive_publiee_sans_reconciliation_manuelle(self):
        git = ['/usr/bin/git', '-C', str(self.root)]
        env = {'PATH':'/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM':'1', 'GIT_CONFIG_GLOBAL':'/dev/null'}
        def cmd(*args):
            return subprocess.check_output([*git, *args], env=env, stderr=subprocess.PIPE).strip().decode()

        cmd('init', '--template=')
        cmd('config','user.name','CAB')
        cmd('config','user.email','cab@recette.invalid')
        archive = 'openspec/changes/archive/2026-12-09-avancee'
        target = self.root / archive
        target.mkdir(parents=True)
        (target/'proposal.md').write_text('# Archive\n')
        (target/'tasks.md').write_text('- [x] Publiée\n')
        cmd('add', '--all')
        cmd('commit','-m','Archive attestée')
        commit = cmd('rev-parse','HEAD')
        import hashlib
        moves = {archive+'/'+file.name:{'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
                                        'size':file.stat().st_size, 'mtime_ns':0} for file in target.iterdir()}
        for file in target.iterdir():
            file.unlink()
        target.rmdir()
        workspace_run = run_base(self.root, 10)
        workspace_run.stage = 12
        workspace_run.state = 'CLOSED'
        workspace_run.mandate = {}
        steps = Mock()
        steps.all.return_value = [SimpleNamespace(key='verify:FORGEJO', state='COMPLETED',
                                                  receipt={'commit':commit,'verified':True})]
        delivery = SimpleNamespace(run=workspace_run, commit_oid=commit, steps=steps,
                                   plan={'forges':[{'name':'FORGEJO'}],'git':{'paths':list(moves)}},
                                   git_index=SimpleNamespace(origin={'archive_publication_moves':moves}))
        query = Mock()
        query.exclude.return_value.select_related.return_value.prefetch_related.return_value = query
        query.filter.return_value = query
        query.order_by.return_value = [delivery]
        with patch.object(GitDelivery.objects,'filter',return_value=query), patch(
                'cab_platform.git_commit_remove.context',return_value=({},env)):
            observed = monitor.observe_worktree_tasks(workspace_run)
            self.assertEqual(observed['source_commit'], commit)
            self.assertEqual(observed['tasks_done'], 1)
            self.assertEqual(observed['source_kind'], 'published')
            steps.all.return_value = []
            self.assertEqual(change_catalogue.published_archives(workspace_run.project, run=workspace_run), {})

    def test_colonne_et_detail_utilisent_la_meme_observation(self):
        run = run_base(self.root, 23)
        with connection.schema_editor() as editor:
            editor.create_model(SessionProjection)
        try:
            with connection.constraint_checks_disabled():
                run.sessionprojection = SessionProjection.objects.create(
                    binding_id=run.pk, project_id='projet', generation=run.generation)
            query = Mock()
            query.select_related.return_value = query
            query.iterator.return_value = iter([run])
            observation = {'source_state':'open','source_kind':'worktree','tasks_done':1,'tasks_total':2,
                           'tasks':[{'label':'Unique','completed':True,'line':2}], 'tasks_sha256':'test'}
            with patch.object(monitor,'worktree_runs',return_value=query), patch.object(
                    monitor,'observe_worktree_tasks',return_value=observation):
                monitor.refresh_worktree_tasks(None)
            row = SessionProjection.objects.get(binding_id=run.pk)
            detail = monitor.run_change_record(run)
            self.assertEqual((row.tasks_done,row.tasks_total), (detail['tasks_done'],detail['tasks_total']))
            self.assertEqual(detail['tasks'][0]['label'], 'Unique')
        finally:
            with connection.schema_editor() as editor:
                editor.delete_model(SessionProjection)


if __name__ == '__main__':
    unittest.main(verbosity=2)
