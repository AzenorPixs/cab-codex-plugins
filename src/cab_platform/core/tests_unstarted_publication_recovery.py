"""Recette du retour de publication avant effet et du bail de changelog."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Barrier, Thread
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings
from django.db import OperationalError

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import publication_changelog, session_delivery, stage_reservations
from cab_platform import undispatched_delivery_recovery as recovery
from cab_platform.core.commands import Refused


class UnstartedPublicationRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.run = SimpleNamespace(project=object())
        self.entry = {
            'stage': 11,
            'attempt': 1,
            'changelog': {'state': 'COMPLETED', 'sha256': 'c' * 64},
            'cab': {'before_effect_reconciliation': {'resume_stage': 10}},
        }
        self.cleanup = {
            'available': True, 'digest': 'before',
            'entries': [{'path': 'src/example.py', 'status': '.M'}],
        }
        self.inventory = {
            'available': True, 'digest': 'after',
            'entries': [{'path': 'CHANGELOG.md', 'status': '.M'}, *self.cleanup['entries']],
        }

    def test_receipt_544_only_attested_changelog_does_not_force_cleanup(self):
        admission = {'head': 'unchanged', 'revision': 'same'}
        self.assertEqual(recovery.resume_stage(admission, admission, False), 10)
        with patch.object(publication_changelog, 'validate_index', return_value='c' * 64):
            same = recovery.cleanup_inventory_unchanged(self.run, self.cleanup, self.inventory, self.entry)
        self.assertTrue(same)
        self.assertEqual(recovery.resume_stage(admission, admission, same), 11)

    def test_foreign_inventory_or_index_change_still_requires_cleanup(self):
        distinct = {**self.inventory, 'entries': [*self.inventory['entries'], {'path':'foreign.py','status':'??'}]}
        with patch.object(publication_changelog, 'validate_index', return_value='c' * 64) as verify:
            self.assertFalse(recovery.cleanup_inventory_unchanged(self.run, self.cleanup, distinct, self.entry))
            verify.assert_not_called()
        with patch.object(publication_changelog, 'validate_index', return_value='x' * 64):
            self.assertFalse(recovery.cleanup_inventory_unchanged(self.run, self.cleanup, self.inventory, self.entry))
        self.assertEqual(recovery.resume_stage({'revision':'old'}, {'revision':'new'}, False), 7)

    def fixture_return(self, *, changed=False, dispatched=False):
        index = SimpleNamespace(state='OPEN')
        steps = Mock()
        steps.order_by.return_value.values.return_value = [
            {'key':'commit','state':'RUNNING' if dispatched else 'PENDING','receipt':{}},
            {'key':'forge:TEST','state':'PENDING','receipt':{}},
        ]
        row = SimpleNamespace(state='FAILED', steps=steps, commit_oid='', tag_oid='', git_index=index, plan={})
        snapshot = {'head':'same-head','index_sha256':'i'*64,'file':{'sha256':'c'*64}}
        evidence = {'head':'same-head','index_sha256':'i'*64,'source_revision':'unchanged'}
        if changed:
            snapshot = {**snapshot, 'file':{'sha256':'x'*64}}
        reservations = Mock()
        reservations.objects.filter.return_value.exists.return_value = False
        return index,row,snapshot,evidence,reservations

    def test_expired_attested_changelog_allows_prescribed_return_for_change_and_project(self):
        for scope, stage in [('project',10),('change',7)]:
            with self.subTest(scope=scope, stage=stage):
                _,row,snapshot,evidence,reservations=self.fixture_return()
                row.plan['scope']=scope
                self.entry['cab']['before_effect_reconciliation']['resume_stage']=stage
                with patch.object(recovery,'reconciled_delivery_proof',return_value=(row,evidence)), \
                        patch.object(stage_reservations,'held_resources') as held, \
                        patch.object(stage_reservations,'write_snapshot',return_value=snapshot), \
                        patch.object(recovery.c,'no_pending',return_value=True), \
                        patch.object(recovery.c,'revision',return_value='unchanged'), \
                        patch.object(publication_changelog,'validate_index',return_value='c'*64), \
                        patch('cab_platform.core.models.GitFileReservation',reservations):
                    held.return_value.exists.return_value=False
                    self.assertTrue(recovery.verify_expired_changelog_return(self.run,self.entry,stage,{'CHANGELOG.md':snapshot}))
                    self.assertFalse(recovery.verify_expired_changelog_return(self.run,self.entry,9,{'CHANGELOG.md':snapshot}))

    def test_expired_return_refuses_divergent_write_and_dispatched_effect(self):
        for dispatched,code in [(False,'unstarted-delivery-changelog-divergent'),
                                (True,'unstarted-delivery-effects-protected')]:
            with self.subTest(dispatched=dispatched):
                _,row,snapshot,evidence,reservations=self.fixture_return(changed=True,dispatched=dispatched)
                expiry={**snapshot,'file':{'sha256':'c'*64}}
                with patch.object(recovery,'reconciled_delivery_proof',return_value=(row,evidence)), \
                        patch.object(stage_reservations,'held_resources') as held, \
                        patch.object(stage_reservations,'write_snapshot',return_value=snapshot), \
                        patch.object(recovery.c,'no_pending',return_value=True), \
                        patch.object(recovery.c,'revision',return_value='unchanged'), \
                        patch('cab_platform.core.models.GitFileReservation',reservations):
                    held.return_value.exists.return_value=False
                    with self.assertRaises(Refused) as refused:
                        recovery.verify_expired_changelog_return(self.run,self.entry,10,{'CHANGELOG.md':expiry})
                    self.assertEqual(refused.exception.code,code)

    def test_retry_limit_is_three_and_other_sqlstates_are_never_retried(self):
        class Failure(Exception):
            sqlstate = '40P01'
        fault=OperationalError('deadlock')
        fault.__cause__=Failure()
        action=Mock(side_effect=fault)
        with patch('time.sleep'):
            with self.assertRaises(OperationalError):
                session_delivery._retry_initial_delivery_transaction(action,544)
        self.assertEqual(action.call_count,4)
        other=Mock(side_effect=OperationalError('different error'))
        with self.assertRaises(OperationalError):
            session_delivery._retry_initial_delivery_transaction(other,544)
        other.assert_called_once_with(544)

    def test_real_postgresql_transaction_deadlock_is_retried_before_effect(self):
        import psycopg

        binaries = sorted(Path('/usr/lib/postgresql').glob('*/bin/initdb'))
        self.assertTrue(binaries, 'PostgreSQL d’atelier indisponible')
        self.assertNotEqual(os.geteuid(), 0, 'Le serveur PostgreSQL d’atelier doit tourner sous un UID ordinaire')
        binary = binaries[-1].parent
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            pg=root/'data'
            options={'user':'cab','db_name':'postgres'}
            subprocess.run([binary/'initdb','-D',pg,'-A','trust','-U',options['user'],'--no-sync'],
                           check=True,capture_output=True,timeout=20)
            subprocess.run([binary/'pg_ctl','-D',pg,'-l',root/'log','-o',f"-k {root} -h '' -p 5489",'-w','start'],
                           check=True,capture_output=True,timeout=20)
            try:
                def connection():
                    return psycopg.connect(host=str(root),port=5489,user=options['user'],dbname=options['db_name'])
                with connection() as conn:
                    conn.execute('CREATE TABLE locks (id int PRIMARY KEY, attempts int NOT NULL)')
                    conn.execute('INSERT INTO locks VALUES (1,0),(2,0)')
                barrier=Barrier(2,timeout=10)
                outcomes=[]
                errors=[]

                def worker(first):
                    attempts=0
                    def transaction(_):
                        nonlocal attempts
                        attempts+=1
                        try:
                            with connection() as conn:
                                conn.execute("SET LOCAL deadlock_timeout='100ms'")
                                conn.execute('UPDATE locks SET attempts=attempts+1 WHERE id=%s',(first,))
                                if attempts==1:
                                    barrier.wait()
                                conn.execute('UPDATE locks SET attempts=attempts+1 WHERE id=%s',(3-first,))
                        except psycopg.OperationalError as error:
                            raise OperationalError('PostgreSQL fixture') from error
                    try:
                        session_delivery._retry_initial_delivery_transaction(transaction,544)
                        outcomes.append(attempts)
                    except (OperationalError, psycopg.Error, RuntimeError) as error:
                        errors.append(type(error).__name__)
                workers=[Thread(target=worker,args=(first,),daemon=True) for first in (1,2)]
                for thread in workers: thread.start()
                for thread in workers: thread.join(timeout=15)
                self.assertFalse(any(thread.is_alive() for thread in workers))
                self.assertEqual(errors,[])
                self.assertEqual(sorted(outcomes),[1,2])
                with connection() as conn:
                    self.assertEqual(conn.execute('SELECT attempts FROM locks ORDER BY id').fetchall(),[(2,),(2,)])
            finally:
                subprocess.run([binary/'pg_ctl','-D',pg,'-m','fast','-w','stop'],
                               check=True,capture_output=True,timeout=20)
