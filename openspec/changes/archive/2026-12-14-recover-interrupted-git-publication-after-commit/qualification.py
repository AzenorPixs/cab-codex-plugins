"""Recette Git et PostgreSQL des preuves de reprise administrative post-commit."""

import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.apps import apps
from django.conf import settings
from django.db import connection

PG = Path('/usr/lib/postgresql/17/bin')
GIT_ENV = {'PATH': '/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM': '1',
           'GIT_CONFIG_GLOBAL': '/dev/null', 'LANG': 'C'}
HEAD = 'a' * 40
TAG = 'b' * 40
DIGEST = 'd' * 64
PROJECT = 'f' * 64


def steps_for(current):
    preserved = current.plan.get('preserve_version', False)
    steps = [
        {'key': 'version', 'state': 'SKIPPED' if preserved else 'COMPLETED',
         'receipt': {'reason': 'NV', 'after_sha256': DIGEST} if preserved else {}},
        {'key': 'version-projection', 'state': 'SKIPPED' if preserved else 'COMPLETED',
         'receipt': {'reason': 'NV'} if preserved else {}},
        {'key': 'commit', 'state': 'COMPLETED', 'receipt': {
            'state': 'COMPLETED', 'commit': HEAD, 'tag_oid': None if preserved else TAG,
            'tag': None if preserved else current.version,
        }},
    ]
    if not preserved:
        steps.append({'key': 'project-version', 'state': 'COMPLETED',
                      'receipt': {'version': current.version, 'verified': True}})
    steps.extend({'key': key, 'state': 'PENDING', 'receipt': {}}
                 for key in ('forge:FORGEJO', 'verify:FORGEJO', 'retire'))
    return steps


class Proofs(unittest.TestCase):
    def setUp(self):
        self.forge = {'name': 'FORGEJO', 'signature': 'signature', 'branch': 'main',
                      'remote': 'c' * 40, 'tag_snapshot': 'e' * 64}
        self.current = SimpleNamespace(
            pk=1, plan={'git_only': True, 'preserve_version': True, 'env_sha256': DIGEST,
                        'debian': False, 'docker': False, 'forges': [self.forge]},
            project=SimpleNamespace(), version='4.16.7', commit_oid=HEAD, tag_oid='',
            concurrent=False, executor={'pid': 12},
        )

    def test_git_nv_requires_blank_downstream_receipts_and_no_tag(self):
        self.assertEqual(recovery.verify_steps(self.current, steps_for(self.current))['commit'], HEAD)
        for key, update, error in (
            ('forge:FORGEJO', {'state': 'UNKNOWN'}, 'postcommit-downstream-dispatched'),
            ('forge:FORGEJO', {'receipt': {'dispatch': True}}, 'postcommit-downstream-dispatched'),
            ('version', {'receipt': {'reason': 'NV', 'after_sha256': 'other'}}, 'postcommit-local-receipts-divergent'),
        ):
            steps = steps_for(self.current)
            next(step for step in steps if step['key'] == key).update(update)
            with self.subTest(key=key, update=update), self.assertRaisesRegex(commands.Refused, error):
                recovery.verify_steps(self.current, steps)
        self.current.tag_oid = TAG
        with self.assertRaisesRegex(commands.Refused, 'postcommit-local-receipts-divergent'):
            recovery.verify_steps(self.current, steps_for(self.current))

    def test_tagged_receipt_and_historical_interlock(self):
        self.current.plan.update(git_only=False, preserve_version=False, project_version_after_commit=True)
        self.current.tag_oid = TAG
        self.assertEqual(recovery.verify_steps(self.current, steps_for(self.current))['tag_oid'], TAG)
        evidence = {'delivery_id': self.current.pk, 'sqlstate': '40P01',
                    'executor': self.current.executor, 'plan_digest': commands.digest(self.current.plan),
                    'active_steps': []}
        recovery.verify_interruption(self.current, evidence)
        with self.assertRaisesRegex(commands.Refused, 'postcommit-interruption-unproven'):
            recovery.verify_interruption(self.current, {**evidence, 'sqlstate': '22000'})

    def test_worker_boundary_and_tag_drift(self):
        evidence = {'delivery_id': self.current.pk, 'code': 'ImportError',
                    'executor': self.current.executor, 'plan_digest': commands.digest(self.current.plan),
                    'active_steps': []}
        recovery.verify_interruption(self.current, evidence)
        with self.assertRaisesRegex(commands.Refused, 'postcommit-interruption-unproven'):
            recovery.verify_interruption(self.current, {**evidence, 'active_steps': ['forge:FORGEJO']})
        with patch.object(recovery.delivery, 'delivery_preflight',
                          return_value={'forges': [self.forge]}) as preflight:
            recovery.observe_forges(self.current)
            self.assertTrue(preflight.call_args.kwargs['preserve_version'])
        changed = {**self.forge, 'tag_snapshot': '0' * 64}
        with patch.object(recovery.delivery, 'delivery_preflight', return_value={'forges': [changed]}):
            with self.assertRaisesRegex(commands.Refused, 'postcommit-forge-references-divergent'):
                recovery.observe_forges(self.current)


class RealGit(unittest.TestCase):
    def test_projection_reads_real_tree_and_excludes_reports(self):
        with tempfile.TemporaryDirectory(prefix='postgit-repo-') as name:
            root = Path(name)
            def git(*args):
                return subprocess.check_output(['/usr/bin/git', '-C', name, *args], env=GIT_ENV,
                                               stderr=subprocess.PIPE).decode().strip()

            git('init', '--template=', '-b', 'main')
            git('config', 'user.name', 'CAB')
            git('config', 'user.email', 'cab@recette.invalid')
            for path, content in [('app.py', 'old\n'), ('STATISTICS.md', 'old\n'), ('unrelated', 'old\n')]:
                (root / path).write_text(content, encoding='utf-8')
            git('add', '.')
            git('commit', '-m', 'Base')
            (root / 'app.py').write_text('new\n', encoding='utf-8')
            (root / 'STATISTICS.md').write_text('new\n', encoding='utf-8')
            git('add', '.')
            git('commit', '-m', 'Publication')
            current = SimpleNamespace(
                project=SimpleNamespace(root=name, owner_uid=os.getuid()),
                plan={'git': {'branch': 'refs/heads/main'}}, commit_oid=git('rev-parse', 'HEAD'),
                git_index=SimpleNamespace(origin={'staged_sources': ['app.py', 'STATISTICS.md']}),
            )
            (root / 'unrelated').write_text('local\n', encoding='utf-8')
            with patch('cab_platform.git_commit_remove.context', return_value=({}, GIT_ENV)):
                proof = workspaces.projection_for_delivery(current)
            self.assertEqual(proof['state'], 'SYNCHRONIZED', proof)
            self.assertEqual(proof['pending'], [])
            self.assertEqual(proof['conflicts'], [])
            self.assertEqual((root / 'unrelated').read_text(encoding='utf-8'), 'local\n')


class PostgreSQLAdmission(unittest.TestCase):
    def test_admission_is_idempotent_and_preserves_receipt(self):
        actor = models.Actor.objects.create(id='system-admin', uid=0, agent='cab',
                                            role='admin', token_hash='fixture')
        project = models.Project.objects.create(id=PROJECT, root='/local/recette', owner_uid=0)
        change = models.Change.objects.create(id='c' * 64, project=project, identifier='fixture')
        run = models.Run.objects.create(project=project, actor=actor, run_id='run-fixture',
                                       session_id='fixture', change='fixture', mode='direct')
        index = models.GitSessionIndex.objects.create(change=change, index_path='/fixture/index',
                                                     state='COMMITTED')
        row = models.GitDelivery.objects.create(project=project, run=run, git_index=index,
                                                version='4.16.7', state='UNKNOWN', commit_oid=HEAD,
                                                plan={'preserve_version': True})
        scope = {'project_id': project.pk, 'run_id': run.run_id, 'delivery_id': row.pk}
        local = {'interruption_id': 9, 'commit': HEAD}
        distant = {'forges': [{'name': 'FORGEJO', 'branch': 'main', 'remote': 'c' * 40}]}

        def emit(observed_run, kind, data):
            models.Event.objects.create(run=observed_run, project=project, kind=kind, data=data)

        with patch.object(recovery, 'snapshot', return_value=local), \
                patch.object(recovery, 'observe_forges', return_value=distant), \
                patch.object(recovery.delivery, '_launch_delivery') as launch, \
                patch.object(recovery.c, 'event', side_effect=emit):
            preview = recovery.dispatch(actor, {**scope, 'action': recovery.ACTIONS[0]})
            self.assertFalse(preview['effects_issued'])
            request = {**scope, 'action': recovery.ACTIONS[1], 'request_id': 'resume-fixture',
                       'expected_digest': preview['expected_digest'], 'authorization': 'Validation de la recette isolée.'}
            with self.assertRaisesRegex(commands.Refused, 'postcommit-recovery-snapshot-divergent'):
                recovery.dispatch(actor, {**request, 'expected_digest': '0' * 64})
            launch.assert_not_called()
            result = recovery.dispatch(actor, request)
            repeated = recovery.dispatch(actor, request)
            self.assertEqual(result['receipt'], repeated['receipt'])
            self.assertFalse(result['receipt']['commit_replayed'])
            launch.assert_called_once_with(row.pk)
            row.refresh_from_db()
            self.assertEqual((row.state, row.commit_oid, row.tag_oid), ('PENDING', HEAD, ''))
            self.assertTrue(row.plan['resume_committed'])


def main():
    global commands, models, recovery, workspaces
    with tempfile.TemporaryDirectory(prefix='postgit-pg-') as name:
        root = Path(name)
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        subprocess.run([str(PG / 'initdb'), '-D', str(root / 'data'), '-A', 'trust'],
                       check=True, stdout=subprocess.DEVNULL)
        command = [str(PG / 'pg_ctl'), '-D', str(root / 'data')]
        subprocess.run([*command, '-w', '-l', str(root / 'server.log'), '-o',
                        f"-h '' -p {port} -k {root}", 'start'], check=True, stdout=subprocess.DEVNULL)
        try:
            settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale',
                               USE_TZ=True, DATABASES={'default': {
                                   'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres',
                                   'HOST': name, 'PORT': port,
                               }})
            django.setup()
            from cab_platform.core import commands, models
            from cab_platform import postcommit_delivery_recovery as recovery, git_workspaces as workspaces

            with connection.schema_editor() as editor:
                for model in apps.get_app_config('cab_core').get_models():
                    editor.create_model(model)
            unittest.main()
        finally:
            connection.close()
            subprocess.run([*command, '-m', 'fast', '-w', 'stop'], check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    main()
