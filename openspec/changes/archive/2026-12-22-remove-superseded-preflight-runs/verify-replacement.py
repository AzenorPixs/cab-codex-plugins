"""Exerce l'admission et le retrait sur PostgreSQL isolé."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import django
from django.conf import settings

socket, scratch = sys.argv[1:]
settings.configure(
    SECRET_KEY='isolated-tests',
    INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth', 'cab_platform.core'],
    DATABASES={'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres', 'HOST': socket}},
    USE_TZ=True,
)
django.setup()

from django.apps import apps
from django.db import close_old_connections, connection
from cab_platform.core import commands, run_replacement as replacement
from cab_platform.core.models import (
    Actor, Change, CodingSession, Event, GitDelivery, GitSessionIndex, Operation, Project, Run,
)


class ReplacementTests(unittest.TestCase):
    def pair(self, label, *, ted=True):
        project = Project.objects.create(id=label, name=label, owner_uid=os.getuid(),
                                         root=str(Path(scratch) / label))
        Path(project.root).mkdir()
        actor = Actor.objects.create(id=label, uid=os.getuid(), agent='codex', role='admin',
                                     token_hash=label)
        change = Change.objects.create(id=label, project=project, identifier='same-change')
        sid = CodingSession.objects.create(id=label, project=project, native_id='same-sid',
                                           agent='codex', uid=os.getuid())
        identity = dict(project=project, actor=actor, change=change.identifier, change_record=change,
                        coding_session=sid, session_id=sid.native_id, mode='direct')
        config = {'stage_protocol': {'current': {'stage': 1, 'attempt': 1, 'validated': False}}}
        if ted:
            config['ted'] = {'state': 'REFUSED', 'reason': 'ted-deployment-reserved'}
        old = Run.objects.create(**identity, run_id='INITIAL', stage=1, configuration=config)
        new = Run.objects.create(**identity, run_id='SUCCESSOR', stage=1)
        return old, new

    def close_successor(self, new):
        new.state = 'CLOSED'
        new.save(update_fields=['state'])
        index = GitSessionIndex.objects.create(change=new.change_record, session=new.coding_session,
                                               initial_run=new, state='RETIRED')
        return GitDelivery.objects.create(project=new.project, run=new, git_index=index,
                                          state='COMPLETED', version='1.0.0',
                                          plan={'source_revision': 'source'})

    def git(self, project, *args, check=True):
        return subprocess.run(['/usr/bin/git', '-C', project.root, *args], check=check,
                              text=True, capture_output=True)

    def private_worktree(self, run):
        git = self.git
        project = run.project
        git(project, 'init', '-b', 'main')
        git(project, '-c', 'user.name=CAB Fixture', '-c', 'user.email=cab@example.test',
            'commit', '--allow-empty', '-m', 'Fixture')
        git(project, 'branch', 'shared-fixture')
        tip = git(project, 'rev-parse', 'HEAD').stdout.strip()
        leaf = '1234567890abcdef' * 2
        branch = 'cab/change/' + leaf
        root = Path(project.root) / '.git' / 'cab-change-worktrees' / leaf
        root.parent.mkdir()
        git(project, 'worktree', 'add', '-b', branch, str(root))
        info = root.stat()
        run.configuration = {**run.configuration, 'git_worktree': {
            'state': 'PREPARED', 'root': str(root), 'branch': branch, 'target': 'refs/heads/main',
            'base': tip, 'identity': {'device': info.st_dev, 'inode': info.st_ino},
        }}
        run.save(update_fields=['configuration'])
        return branch, root, tip

    def test_removes_only_the_explicit_preflight_after_verified_delivery(self):
        old, new = self.pair('ted')
        branch, root, tip = self.private_worktree(old)
        replacement.cancelled(old, new, old.actor, 'replace-ted', preflight=True)
        self.assertEqual(Run.objects.get(pk=old.pk).state, replacement.CANCELLED)
        with self.assertRaisesRegex(commands.Refused, 'run-replacement-not-delivered'):
            replacement.retire_replaced_preflight(new)
        self.close_successor(new)
        terminal = {'receipt': {'branch': 'TERMINÉ', 'delivered': True,
                                'source_revision': 'source', 'receipt_id': 'verified'}}
        with patch('cab_platform.core.run_lifecycle.terminal_proof', return_value=terminal), \
                patch('cab_platform.core.run_lifecycle.require_closed_change'):
            def retire():
                try:
                    close_old_connections()
                    return replacement.retire_replaced_preflight(Run.objects.get(pk=new.pk))
                finally:
                    close_old_connections()

            with ThreadPoolExecutor(max_workers=2) as executor:
                first, second = executor.map(lambda _: retire(), range(2))
            self.assertEqual(first, second)
            self.assertEqual(first['run_id'], old.run_id)
        self.assertFalse(Run.objects.filter(pk=old.pk).exists())
        self.assertTrue(Run.objects.filter(pk=new.pk).exists())
        self.assertTrue(CodingSession.objects.filter(pk=new.coding_session_id).exists())
        self.assertTrue(GitDelivery.objects.filter(run=new, state='COMPLETED').exists())
        self.assertEqual(Event.objects.filter(project=new.project, kind='session-deleted').count(), 1)
        self.assertEqual(Event.objects.filter(run=new, kind='run-replaced-preflight-removed').count(), 1)
        removal = Event.objects.get(project=new.project, kind='session-deleted')
        self.assertEqual(removal.data['git_cleanup_result'], {'state': 'removed', 'branch': branch})
        self.assertFalse(root.exists())
        self.assertNotEqual(self.git(new.project, 'show-ref', '--verify', 'refs/heads/' + branch,
                                     check=False).returncode, 0)
        self.assertEqual(self.git(new.project, 'rev-parse', 'main', 'shared-fixture').stdout.split(),
                         [tip, tip])

    def test_may_replace_ordinary_preflight_but_dirty_worktree_is_protected(self):
        old, new = self.pair('ordinary', ted=False)
        with patch('cab_platform.core.session_git_cleanup.preview',
                   return_value={'state': 'preserved', 'reason': 'session-private-git-dirty'}):
            with self.assertRaisesRegex(commands.Refused, 'run-replacement-preflight-worktree-protected'):
                replacement.cancelled(old, new, old.actor, 'replace-dirty', preflight=True)
        self.assertEqual(Run.objects.get(pk=old.pk).state, 'WORKING')
        replacement.cancelled(old, new, old.actor, 'replace-ordinary', preflight=True)
        self.assertEqual(Run.objects.get(pk=old.pk).state, replacement.CANCELLED)

    def test_unknown_effect_prevents_replacement_and_no_implicit_match(self):
        old, new = self.pair('unknown')
        Operation.objects.create(run=old, request_id='unknown', state='UNKNOWN', dispatched=True)
        with self.assertRaisesRegex(commands.Refused, 'closure-effects-protected'):
            replacement.cancelled(old, new, old.actor, 'replace-unknown', preflight=True)
        self.close_successor(new)
        self.assertIsNone(replacement.retire_replaced_preflight(new))
        self.assertTrue(Run.objects.filter(pk=old.pk).exists())

    def test_validated_preflight_protects_the_old_run(self):
        old, new = self.pair('validated')
        config = deepcopy(old.configuration)
        config['stage_protocol']['current']['validated'] = True
        old.configuration = config
        old.save(update_fields=['configuration'])
        with self.assertRaisesRegex(commands.Refused, 'run-replacement-preflight-protected'):
            replacement.cancelled(old, new, old.actor, 'replace-validated', preflight=True)


if __name__ == '__main__':
    with connection.schema_editor() as editor:
        for model in apps.get_models():
            if model._meta.managed and not model._meta.proxy:
                editor.create_model(model)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ReplacementTests)
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
