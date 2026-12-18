"""Qualification de la preuve terminale Git NV sur des RUN indépendants."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes',
                                   'cab_platform.core'], SECRET_KEY='ccab-nv-closure-fixture')
django.setup()

from cab_platform.core.commands import Refused, digest
from cab_platform.core.run_evidence import identity
from cab_platform.stage_protocol import close_missing
from cab_platform.version_skill import preserved_version_at_closure, require_acknowledged


class NvClosureTests(unittest.TestCase):
    def fixture(self, project, version, forge, receipt_id, generation=1):
        commit = 'd' * 40
        revision = 'e' * 64
        ref = 'publication-stage-13'
        flags = {'git_only': True, 'preserve_version': True, 'source_revision': revision,
                 'scope': 'change'}
        publication = {'validated': True, 'cab': {**flags, 'state': 'ADMITTED',
                                                 'reference': ref, 'version': version}}
        config = {'git_worktree': {'state': 'RETIRED', 'retirement': receipt_id, 'commit': commit},
                  'stage_protocol': {'active': {'11': publication}}}
        run = SimpleNamespace(project_id=project, run_id='delivery-'+project, change='sample-change',
                              session_id='session-'+project, generation=generation, configuration=config)
        verified = {'verified': True, 'commit': commit, 'branch': 'stable', 'tag': None}
        steps = [SimpleNamespace(key='retire', state='COMPLETED', receipt={'verified': True}),
                 SimpleNamespace(key='verify:'+forge, state='COMPLETED', receipt=verified)]
        delivery = SimpleNamespace(pk=receipt_id, version=version, commit_oid=commit, tag_oid='',
                                   plan={**flags, 'forges': [{'name': forge, 'branch': 'stable'}]},
                                   steps=Mock())
        delivery.steps.all.return_value = steps
        evidence = {'kind': 'publication', 'result': 'passed', 'scope': identity(run),
                    'reference': f'cab-delivery-{receipt_id}', 'source_revision': revision}
        run.finalization_evidence = Mock()
        run.finalization_evidence.filter.side_effect = lambda **scope: [
            SimpleNamespace(digest=digest(evidence), payload=evidence)
        ] if scope == {'source': 'producer:cab-delivery:'+project,
                       **{'payload__'+key: value for key, value in evidence.items()}} else []
        return run, delivery, steps, evidence

    def terminal(self, run, delivery):
        with patch('cab_platform.session_delivery.git_only_scope', return_value='change'), \
             patch('cab_platform.git_workspaces.source_projection_delivery', return_value=delivery), \
             patch('cab_platform.session_delivery.version_policy', side_effect=AssertionError('live version')):
            return preserved_version_at_closure(run)

    def test_retired_worktree_uses_existing_publication_receipt(self):
        run, delivery, _, _ = self.fixture('engineering', '4.24.5', 'FORGEJO', 539)
        self.assertEqual(self.terminal(run, delivery), '4.24.5')

    def test_second_project_with_different_generation_version_forge_and_concurrent_reads(self):
        run, delivery, _, _ = self.fixture('documentation', '13.2.7.4', 'GITLAB', 21, generation=4)
        before = digest(run.configuration)
        with patch('cab_platform.session_delivery.git_only_scope', return_value='change'), \
             patch('cab_platform.git_workspaces.source_projection_delivery', return_value=delivery), \
             patch('cab_platform.session_delivery.version_policy', side_effect=AssertionError('later version')):
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(list(pool.map(preserved_version_at_closure, [run, run])),
                                 ['13.2.7.4', '13.2.7.4'])
        self.assertEqual(digest(run.configuration), before)

    def test_foreign_generation_or_stage_revision_is_rejected(self):
        run, delivery, _, _ = self.fixture('p', '1.2.3', 'GITHUB', 10)
        run.generation += 1
        with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
            self.terminal(run, delivery)
        run.generation -= 1
        run.configuration['stage_protocol']['active']['11']['cab']['source_revision'] = 'f' * 64
        with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
            self.terminal(run, delivery)

    def test_missing_receipt_or_unrelated_worktree_retirement_is_rejected(self):
        run, delivery, _, _ = self.fixture('p', '1.2.3', 'GITHUB', 10)
        with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
            self.terminal(run, None)
        run.configuration['git_worktree']['retirement'] = 999
        with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
            self.terminal(run, delivery)

    def test_unknown_forge_and_tag_effects_remain_protected(self):
        run, delivery, steps, _ = self.fixture('p', '1.2.3', 'GITHUB', 10)
        steps[1].state = 'UNKNOWN'
        with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
            self.terminal(run, delivery)
        steps[1].state = 'COMPLETED'
        steps[1].receipt['tag'] = '1.2.3'
        with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
            self.terminal(run, delivery)

    def test_forge_branch_and_commit_must_match_the_terminal_receipt(self):
        run, delivery, steps, _ = self.fixture('p', '1.2.3', 'GITHUB', 10)
        verified = steps[1].receipt.copy()
        for field, value in (('branch', 'other'), ('commit', 'f' * 40), ('verified', False)):
            with self.subTest(field=field):
                steps[1].receipt = {**verified, field: value}
                with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
                    self.terminal(run, delivery)

    def test_tampered_attestation_is_rejected(self):
        run, delivery, _, evidence = self.fixture('p', '1.2.3', 'GITHUB', 10)
        run.finalization_evidence.filter.side_effect = None
        run.finalization_evidence.filter.return_value = [SimpleNamespace(digest='0' * 64, payload=evidence)]
        with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
            self.terminal(run, delivery)

    def test_prepublication_retains_original_version_check(self):
        run, _, _, _ = self.fixture('p', '1.2.3', 'GITHUB', 10)
        with patch('cab_platform.version_skill.status', return_value={'required': False, 'mode': 'preserve'}), \
             patch('cab_platform.version_skill.preserved_version') as before, \
             patch('cab_platform.version_skill.preserved_version_at_closure') as closing:
            require_acknowledged(run)
            before.assert_called_once_with(run)
            closing.assert_not_called()
            require_acknowledged(run, closing=True)
            closing.assert_called_once_with(run)

    def test_closure_projection_uses_successor_aware_proof(self):
        run = SimpleNamespace(configuration={'stage_protocol': {
            'current': {'stage': 12, 'validated': True},
            'active': {str(i): {'validated': True} for i in range(1, 13)},
        }})
        with patch('cab_platform.stage_protocol.enabled', return_value=True), \
             patch('cab_platform.stage_protocol.reports', return_value=[]), \
             patch('cab_platform.git_workspaces.source_projection_issue', return_value=None) as projection:
            self.assertEqual(close_missing(run), [])
            projection.assert_called_once_with(run, closing=True)
            projection.return_value = 'publication-source-projection-pending'
            self.assertIn('publication-source-projection-pending', close_missing(run))


if __name__ == '__main__':
    unittest.main(verbosity=2)
