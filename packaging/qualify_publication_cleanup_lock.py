"""Recette CCAB du verrou PostgreSQL et de la reprise avant effet distant."""

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings
import psycopg

settings.configure(INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes',
                                   'cab_platform.core'], SECRET_KEY='ccab-at-initialization')
django.setup()

from cab_platform import postcommit_delivery_recovery as recovery
from cab_platform.core.commands import Refused, digest
from cab_platform.session_delivery import _delivery_keys

POSTGRES = Path('/usr/lib/postgresql/17/bin')


@contextmanager
def isolated_postgres():
    with TemporaryDirectory(prefix='ccab-lock-', dir='/tmp') as tmp:
        root = Path(tmp)
        data = root / 'pgdata'
        subprocess.run(
            [POSTGRES / 'initdb', '-D', data, '-U', 'recette', '-A', 'trust', '--no-locale', '--no-sync'],
            check=True, stdout=subprocess.DEVNULL, timeout=30,
        )
        subprocess.run(
            [POSTGRES / 'pg_ctl', '-D', data, '-l', root / 'postgres.log',
             '-o', f"-h '' -k {root}", '-w', 'start'],
            check=True, stdout=subprocess.DEVNULL, timeout=30,
        )
        try:
            with psycopg.connect(host=str(root), dbname='postgres', user='recette') as db:
                yield db
        finally:
            subprocess.run([POSTGRES / 'pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop'],
                           check=True, stdout=subprocess.DEVNULL, timeout=30)


class PostgreSQLLockTests(unittest.TestCase):
    def test_planner_rejects_the_original_join_lock_and_accepts_the_target(self):
        with isolated_postgres() as db, db.cursor() as cursor:
            cursor.execute('CREATE TABLE run_fixture (id integer PRIMARY KEY)')
            cursor.execute('CREATE TABLE delivery_fixture (id integer PRIMARY KEY, run_id integer REFERENCES run_fixture)')
            cursor.execute('INSERT INTO run_fixture VALUES (2)')
            cursor.execute('INSERT INTO delivery_fixture VALUES (1, 2), (2, NULL)')
            query = '''SELECT d.id, r.id FROM delivery_fixture d
                       LEFT JOIN run_fixture r ON r.id = d.run_id FOR UPDATE'''
            with self.assertRaises(psycopg.errors.FeatureNotSupported):
                with db.transaction():
                    cursor.execute(query)
            cursor.execute(query + ' OF d')
            self.assertCountEqual(cursor.fetchall(), [(1, 2), (2, None)])


class RecoveryProofTests(unittest.TestCase):
    def fixture(self, project):
        cleanup = {'state': 'COMPLETED', 'commit': 'fixture-commit',
                   'branch': 'cab/change/fixture', 'worktree': '/fixture/retired'}
        projection = {'state': 'SYNCHRONIZED', 'commit': 'fixture-commit'}
        run = SimpleNamespace(pk=6, run_id=f'run-{project}', project_id=project)
        row = SimpleNamespace(pk=19, run=run, project_id=project, state='UNKNOWN', concurrent=False,
                              created=datetime.now(timezone.utc),
                              commit_oid='fixture-commit', tag_oid='fixture-tag', version='1.0.1',
                              executor={'pid': 812, 'start': 'sample'},
                              plan={'scope': 'change', 'project_version_after_commit': True,
                                    'worktree_cleanup': cleanup, 'workspace_projection': projection,
                                    'forges': [{'name': 'FORGEJO'}], 'docker': False,
                                    'debian': False, 'git_only': False})
        evidence = SimpleNamespace(pk=58, created=datetime.now(timezone.utc), data={
            'code': 'NotSupportedError', 'delivery_id': row.pk,
            'plan_digest': digest(row.plan), 'executor': row.executor, 'active_steps': [],
        })
        return row, evidence

    def test_same_proof_admits_two_distinct_projects_and_rejects_a_remaining_worktree(self):
        for project in ('fixture-alfa', 'fixture-bravo'):
            with self.subTest(project=project):
                row, receipt = self.fixture(project)
                self.assertTrue(recovery.cleanup_lock_candidate(row))
                workspace = {'branch': 'cab/change/fixture', 'root': '/fixture/retired'}
                with patch('cab_platform.git_workspaces.view', return_value=workspace), \
                        patch.object(recovery, 'retired_projection', return_value=True), \
                        patch.object(recovery.os.path, 'lexists', return_value=False) as exists, \
                        patch.object(recovery.Event.objects, 'filter') as events, \
                        patch.object(recovery.GitDeliveryReservation.objects, 'filter') as reservations:
                    events.return_value.exists.return_value = True
                    reservations.return_value.exclude.return_value.exists.return_value = False
                    proof = recovery.cleanup_lock_boundary(row, receipt)
                    self.assertEqual(proof['interruption_id'], 58)
                    exists.return_value = True
                    with self.assertRaisesRegex(Refused, 'postcommit-cleanup-lock-retirement-unproven'):
                        recovery.cleanup_lock_boundary(row, receipt)

    def test_rejects_unrelated_or_emitted_interruptions(self):
        row, event = self.fixture('fixture')
        recovery.verify_interruption(row, event.data, cleanup_lock=True)
        for override in ({'active_steps': ['forge:FORGEJO']}, {'code': 'OperationalError'},
                         {'sqlstate': '40P01'}, {'plan_digest': 'different'}):
            with self.subTest(override=override), self.assertRaisesRegex(Refused, 'postcommit-interruption-unproven'):
                recovery.verify_interruption(row, {**event.data, **override}, cleanup_lock=True)

    def test_rejects_downstream_effect_receipts_even_in_pending_state(self):
        row, _ = self.fixture('fixture')
        local = {
            'version': {},
            'version-projection': {},
            'commit': {'commit': row.commit_oid, 'tag_oid': row.tag_oid,
                       'tag': row.version, 'state': 'COMPLETED'},
            'project-version': {'version': row.version, 'verified': True},
        }
        steps = [{'key': key, 'state': 'COMPLETED' if key in local else 'PENDING',
                  'receipt': local.get(key, {})} for key in _delivery_keys(row.plan)]
        self.assertEqual(recovery.verify_steps(row, steps), local['commit'])
        forge = next(step for step in steps if step['key'] == 'forge:FORGEJO')
        forge['receipt'] = {'dispatched': True}
        with self.assertRaisesRegex(Refused, 'postcommit-downstream-dispatched'):
            recovery.verify_steps(row, steps)

    def test_same_request_reads_original_receipt_and_different_intent_is_refused(self):
        row, _ = self.fixture('fixture')
        row.refresh_from_db = Mock()
        prior = SimpleNamespace(data={'fingerprint': 'accepted', 'receipt': {'delivery_id': row.pk}})
        with patch.object(recovery.Event.objects, 'filter') as events, \
                patch.object(recovery.delivery, '_delivery_view', return_value={'state': 'PENDING'}):
            events.return_value.first.return_value = prior
            first = recovery._prior(row, 'stable-request', 'accepted')
            self.assertEqual(first, recovery._prior(row, 'stable-request', 'accepted'))
            self.assertFalse(first['replay'])
            with self.assertRaisesRegex(Refused, 'postcommit-request-conflict'):
                recovery._prior(row, 'stable-request', 'different')


if __name__ == '__main__':
    from cab_platform.core.tests_full_delivery_worktree import FullDeliveryWorktreeTests

    unittest.main()
