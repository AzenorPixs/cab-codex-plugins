"""Recette isolée de la clôture documentaire sur worktree."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

root = next(path for path in Path(__file__).resolve().parents
            if (path / 'src/cab_platform/core/historical.py').is_file())
sys.dont_write_bytecode = True
sys.path[:0] = [str(root / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette')
django.setup()

from cab_platform import git_commit_remove, git_workspaces
from cab_platform.core import historical, run_lifecycle
from cab_platform.core.models import FinalizationPlan, GitDelivery, GitFileReservation, GitSessionIndex
from cab_platform.core.models import ResourceReservation, SystemUpdate
from cab_platform.statistics_documents import sha


class HistoriqueWorktree(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.root = base / 'projet'
        self.root.mkdir()
        self.worktree = base / 'worktree'
        self.env = {'PATH': '/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM': '1',
                    'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_OPTIONAL_LOCKS': '0'}
        self.git('init', '--template=', '-b', 'main')
        self.git('config', 'user.name', 'CAB')
        self.git('config', 'user.email', 'cab@recette.invalid')
        (self.root / 'code.py').write_bytes(b'print(1)\n')
        self.git('add', 'code.py')
        self.git('commit', '-m', 'Sources qualifiées')
        commit = self.git('rev-parse', 'HEAD')
        self.git('worktree', 'add', '--detach', str(self.worktree), commit)
        self.archive = 'openspec/changes/archive/2026-12-17-recette'
        docs = self.worktree / self.archive
        docs.mkdir(parents=True)
        sources = {'proposal.md': b'# Recette\n', 'tasks.md': b'- [x] Qualifier.\n'}
        for name, raw in sources.items():
            (docs / name).write_bytes(raw)
        written = {'openspec/changes/recette/' + name: raw for name, raw in sources.items()}
        written['code.py'] = b'print(1)\n'
        written = {name: {'size': len(raw), 'sha256': sha(raw)} for name, raw in written.items()}
        project = SimpleNamespace(root=str(self.root))
        self.plan = SimpleNamespace(policy={'checks': [{'argv': ['recette']}]}, receipt=None)
        self.plan.digest = historical.c.digest(self.plan.policy)
        self.plan.save = lambda **kwargs: None
        self.run = SimpleNamespace(pk=1, mode='direct', state='WORKING', suspension='', review={},
                                   configuration={}, project=project, project_id='test', run_id='historique',
                                   session_id='session', change='recette', generation=1, change_record_id='change',
                                   coding_session_id='coding', created=0, actor_id='owner',
                                   mandate={'paths': ['code.py', 'openspec/changes/recette'],
                                            'framing_digest': 'cadrage'}, finalization_plan=self.plan,
                                   operation_set=SimpleNamespace(),
                                   save=lambda **kwargs: None)
        receipt = {'exit_code': 0}
        operation = SimpleNamespace(request_id='test', receipt=receipt, receipt_digest=historical.c.digest(receipt),
                                    source_revision='sources')
        self.run.operation_set.filter = lambda **kwargs: SimpleNamespace(
            order_by=lambda *args: SimpleNamespace(first=lambda: operation))
        self.original = {'branch': 'TERMINÉ', 'delivered': True, 'source_revision': 'publication',
                         'receipt_id': 'cloture', 'artifact_groups': {'package': 'a' * 64}}
        steps = [
            SimpleNamespace(key='verify:FORGEJO', state='COMPLETED',
                            receipt={'verified': True, 'commit': commit, 'tag': '1.2.3'}),
            SimpleNamespace(key='verify:package', state='COMPLETED',
                            receipt={'verified': True, 'package_sha256': 'a' * 64}),
        ]
        other = SimpleNamespace(created=1, actor_id='owner', session_id='session',
                                configuration={'post_close_update': {'request_id': 'activation'}}, run_id='livreur')
        self.delivery = SimpleNamespace(pk=2, run_id=2, run=other, commit_oid=commit, tag_oid='tag',
                                        version='1.2.3', plan={'source_revision': 'publication',
                                                              'git': {'branch': 'refs/heads/main'},
                                                              'forges': [{'name': 'FORGEJO'}]},
                                        steps=SimpleNamespace(all=lambda: steps))

        def mock(owner, attr, **kwargs):
            m = patch.object(owner, attr, **kwargs)
            started = m.start()
            self.addCleanup(m.stop)
            return started

        mock(historical.c, 'working')
        mock(run_lifecycle, 'guard')
        mock(run_lifecycle, 'terminal_proof', return_value={'kind': 'normal', 'receipt': self.original})
        mock(git_commit_remove, 'context', return_value=({}, self.env))
        identity = self.worktree.stat()
        mock(git_workspaces, 'identity', return_value={'device': identity.st_dev, 'inode': identity.st_ino})
        query = mock(GitDelivery.objects, 'filter')
        query.return_value.exists.return_value = False
        query.return_value.select_related.return_value.first.return_value = self.delivery
        mock(SystemUpdate.objects, 'filter').return_value.exists.return_value = True
        mock(ResourceReservation.objects, 'filter').return_value.exists.return_value = False
        mock(GitFileReservation.objects, 'filter').return_value.exists.return_value = False
        mock(GitSessionIndex.objects, 'filter').return_value.first.return_value = SimpleNamespace(
            origin={'finished_writes': written})
        mock(FinalizationPlan.objects, 'filter').return_value.first.return_value = self.plan

    def git(self, *args):
        return subprocess.check_output(['/usr/bin/git', '-C', str(self.root), *args],
                                       env=self.env, stderr=subprocess.PIPE).decode().strip()

    def inspect(self):
        return historical.inspect_worktree_delivery(self.run, self.archive, str(self.worktree), 2)

    def test_detached_archive_and_related_delivery_are_proven(self):
        view = self.inspect()
        self.assertEqual(view['reused_delivery']['delivery_id'], 2)
        self.assertEqual(len(view['coverage']), 3)
        self.assertEqual(view['tasks_done'], 1)
        self.assertEqual(view['qualification'], 'documentary-only')
        self.assertFalse(view['normal_acceptance'])
        self.assertEqual(view['evidence_digest'], self.inspect()['evidence_digest'])

    def test_changed_file_is_refused(self):
        (self.worktree / self.archive / 'tasks.md').write_text('- [x] Autre preuve\n', encoding='utf-8')
        with self.assertRaisesRegex(historical.c.Refused, 'historical-worktree-file-divergent'):
            self.inspect()

    def test_wrong_commit_and_unverified_installation_are_refused(self):
        with patch.object(SystemUpdate.objects, 'filter') as query:
            query.return_value.exists.return_value = False
            with self.assertRaisesRegex(historical.c.Refused, 'historical-delivery-package-unproven'):
                self.inspect()
        self.delivery.commit_oid = '1' * 40
        with self.assertRaisesRegex(historical.c.Refused, 'historical-delivery-forges-unproven'):
            self.inspect()
        self.delivery.steps.all()[0].receipt['commit'] = self.delivery.commit_oid
        with self.assertRaisesRegex(historical.c.Refused, 'historical-worktree-head-divergent'):
            self.inspect()

    def test_confirmation_is_documentary_and_repeatable(self):
        actor = SimpleNamespace(pk='system-admin', uid=0)
        data = {'project_id': 'test', 'run_id': self.run.run_id, 'archive_path': self.archive,
                'worktree_root': str(self.worktree), 'delivery_id': 2, 'receipt_id': 'recette-cloture',
                'evidence_digest': self.inspect()['evidence_digest'],
                'developer_authorized': True, 'authorization': 'Autorisation explicite de recette',
                'reason': 'Vérifier la clôture documentaire'}
        with patch.object(historical, 'scoped', return_value=self.run), patch.object(historical.c, 'event') as audit:
            first = historical._close.__wrapped__(actor, data)
            second = historical._close.__wrapped__(actor, data)
        self.assertEqual(first, second)
        self.assertFalse(first['normal_acceptance'])
        self.assertFalse(first['delivered'])
        self.assertEqual(self.run.state, 'CLOSED')
        audit.assert_called_once()

    def test_owner_cannot_use_the_administrative_extension(self):
        actor = SimpleNamespace(pk='owner', uid=1000)
        with self.assertRaisesRegex(historical.c.Refused, 'historical-worktree-authority-required'):
            historical._worktree_fields(actor, {'worktree_root': str(self.worktree), 'delivery_id': 2}, set())


if __name__ == '__main__':
    unittest.main()
