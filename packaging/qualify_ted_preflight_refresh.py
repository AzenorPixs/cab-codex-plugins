"""Qualification de la reprise Git et du prévol Web TED avant effet."""

from contextlib import ExitStack
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

from django.conf import settings

settings.configure(
    SECRET_KEY='recette',
    INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes', 'cab_platform.core'],
    DEFAULT_AUTO_FIELD='django.db.models.BigAutoField',
)

import django

django.setup()

from cab_platform import git_commit_remove, git_workspaces, ted_host
from cab_platform.core.commands import Refused
from cab_platform.core.models import GitSessionIndex
from cab_platform.version_skill import PUBLICATION_ONLY


def git(root, *arguments):
    return subprocess.run(
        ['/usr/bin/git', '-C', str(root), *arguments], check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout.strip()


class GitRecovery(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name)
        main = home / 'main'
        main.mkdir()
        self.private = home / 'private'
        git(main, 'init', '-b', 'main')
        git(main, 'config', 'user.name', 'CAB')
        git(main, 'config', 'user.email', 'cab@localhost')
        (main / 'service.txt').write_text('Version initiale\n', encoding='utf-8')
        git(main, 'add', '.')
        git(main, 'commit', '-m', 'Base')
        self.base = git(main, 'rev-parse', 'HEAD')
        git(main, 'worktree', 'add', '-b', 'private', str(self.private))
        (main / 'service.txt').write_text('Nouvelle version\n', encoding='utf-8')
        git(main, 'add', '.')
        git(main, 'commit', '-m', 'Mise à jour')
        self.target = git(main, 'rev-parse', 'HEAD')
        self.source = SimpleNamespace(root=str(self.private), owner_uid=os.getuid(), owner_gid=os.getgid())
        self.run = SimpleNamespace(
            project=SimpleNamespace(root=str(main)), change_record_id=1, coding_session_id=2,
            configuration={git_workspaces.KEY: {
                'target': 'refs/heads/main', 'branch': 'private', 'base': self.base,
                'identity': {'device': self.private.stat().st_dev, 'inode': self.private.stat().st_ino},
            }},
            save=Mock(),
        )
        mocks = ExitStack()
        self.addCleanup(mocks.close)
        mocks.enter_context(patch.object(git_commit_remove, 'context', return_value=({}, os.environ)))
        mocks.enter_context(patch.object(git_workspaces, 'source_project', return_value=self.source))
        mocks.enter_context(patch.object(git_workspaces.c, 'no_pending', return_value=True))
        mocks.enter_context(patch.object(git_workspaces.c, 'event'))
        index = mocks.enter_context(patch.object(GitSessionIndex.objects, 'select_for_update'))
        index.return_value.filter.return_value.first.return_value = None

    def test_reconciles_verified_preview_with_untracked_work(self):
        local = self.private / 'proposal.md'
        local.write_text('Proposition locale\n', encoding='utf-8')
        preview = git_workspaces.refresh_baseline(self.run, preview=True)
        self.assertEqual(preview['state'], 'READY')
        self.assertEqual(preview['paths'], [])
        with self.assertRaisesRegex(Refused, 'git-worktree-reconciliation-preview-stale'):
            git_workspaces.refresh_baseline(self.run, resolutions={}, expected_digest='0' * 64)
        self.assertEqual(git(self.private, 'rev-parse', 'HEAD'), self.base)
        self.assertEqual((self.private / 'service.txt').read_text(), 'Version initiale\n')

        receipt = git_workspaces.refresh_baseline(self.run, resolutions={}, expected_digest=preview['digest'])
        self.assertEqual(receipt['target'], self.target)
        self.assertEqual(git(self.private, 'rev-parse', 'HEAD'), self.target)
        self.assertEqual(local.read_text(), 'Proposition locale\n')
        self.assertEqual((self.private / 'service.txt').read_text(), 'Nouvelle version\n')

    def test_preserves_clean_fast_forward(self):
        preview = git_workspaces.refresh_baseline(self.run, preview=True)
        self.assertEqual(preview['strategy'], 'fast-forward')
        receipt = git_workspaces.refresh_baseline(self.run, resolutions={}, expected_digest=preview['digest'])
        self.assertEqual(receipt['target'], self.target)
        self.assertEqual(git(self.private, 'status', '--porcelain'), '')


class TedRecovery(unittest.TestCase):
    def setUp(self):
        self.run = SimpleNamespace(
            project_id='p', run_id='r', generation=1,
            configuration={'versioning_policy': PUBLICATION_ONLY,
                           'catalog_actions': [{'type': 'mandat', 'code': 'TED', 'version': '0.2.1'}]},
        )
        self.adapter = {'stateful': {'target': 'recette'}}
        self.record = {
            'state': 'ACTIVE', 'profile': ted_host.ted_web.PROFILE, 'root': '/recette',
            'version': '1.2.3', 'marker_digest': 'ancienne-empreinte', 'web_active': 'web-ancien',
            'web_adapter': self.adapter, 'stateful_baseline': {'schema': 'avant'},
            'stateful_current': {'schema': 'avant'},
            'files': {'frontend/src/page.tsx': {'baseline': 'initial', 'current': 'initial'}},
        }
        candidate = {**self.record, 'version': '1.2.4', 'marker_digest': 'nouvelle-empreinte',
                     'stateful_baseline': {'schema': 'nouveau'}, 'stateful_current': {'schema': 'nouveau'}}
        self.digest = ted_host.deployment_digest(self.record)
        self.candidate = candidate
        mocks = ExitStack()
        self.addCleanup(mocks.close)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        folder = Path(temporary.name)
        self.slot = folder / 'slot'
        self.started = mocks.enter_context(patch.object(ted_host, 'work_started', return_value=False))
        mocks.enter_context(patch.object(ted_host, 'web_slot', return_value=self.slot))
        self.resolve = mocks.enter_context(patch.object(ted_host.ted_web, 'resolve_adapter',
                                                        return_value=self.adapter))
        self.version = mocks.enter_context(patch.object(ted_host.ted_web, 'version',
                                                        return_value=('1.2.4', 'nouvelle-empreinte')))
        mocks.enter_context(patch.object(ted_host, 'source_version', return_value='1.2.4'))
        mocks.enter_context(patch('cab_platform.workshops.workshop', return_value=folder))
        self.qualify = mocks.enter_context(patch.object(ted_host, 'qualify_web', return_value=candidate))
        self.event = mocks.enter_context(patch.object(ted_host.c, 'event'))

    def test_refreshes_unused_stateful_preflight(self):
        self.assertEqual(ted_host.refresh_web_preflight(self.run, self.record, {'digest': self.digest}),
                         self.candidate)
        self.resolve.assert_called_once_with('p', stateful=True)
        self.assertEqual(self.qualify.call_args.args[1]['stateful'], True)
        self.assertIn('-refresh-', self.qualify.call_args.kwargs['candidate_path'].name)
        self.assertEqual(self.event.call_args.args[2]['previous_digest'], self.digest)
        self.assertEqual(self.event.call_args.args[2]['previous'], self.record)
        ted_host.require_matching_versions(self.run, self.candidate)
        self.resolve.assert_called_with('p', stateful=True)

    def test_refuses_stale_digest_and_reused_baseline(self):
        with self.assertRaisesRegex(Refused, 'ted-rebase-stale'):
            ted_host.refresh_web_preflight(self.run, self.record, {'digest': 'stale'})
        self.version.return_value = ('1.2.3', 'ancienne-empreinte')
        with self.assertRaisesRegex(Refused, 'ted-rebase-version-divergent'):
            ted_host.refresh_web_preflight(self.run, self.record, {'digest': self.digest})
        self.qualify.assert_not_called()

    def test_preserves_edited_or_used_deployment(self):
        self.record['files']['frontend/src/page.tsx']['current'] = 'autre'
        with self.assertRaisesRegex(Refused, 'ted-rebase-protected'):
            ted_host.refresh_web_preflight(self.run, self.record, {'digest': self.digest})
        self.record['files']['frontend/src/page.tsx']['current'] = 'initial'
        self.started.return_value = True
        with self.assertRaisesRegex(Refused, 'ted-rebase-protected'):
            ted_host.refresh_web_preflight(self.run, self.record, {'digest': self.digest})
        self.started.return_value = False
        self.slot.mkdir()
        with self.assertRaisesRegex(Refused, 'ted-rebase-protected'):
            ted_host.refresh_web_preflight(self.run, self.record, {'digest': self.digest})
        self.qualify.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
