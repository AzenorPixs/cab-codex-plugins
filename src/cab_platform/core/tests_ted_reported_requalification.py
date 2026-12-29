"""Contrôles de reprise d’un report TED et des migrations déjà acquises."""

from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import ted_host, ted_stateful_plan
from cab_platform.core.commands import Refused
from cab_platform.ted_web import WebDeploymentError


class ReopenReportTests(unittest.TestCase):
    def setUp(self):
        self.runtime = 'src/cab_platform/example.py'
        self.migration = 'src/cab_platform/core/migrations/0100_example.py'
        self.run = SimpleNamespace(run_id='original', stage=6, review={}, suspension='',
                                   mandate={}, project=SimpleNamespace(root='/canonical'))
        self.record = {
            'state': 'REPORTED', 'profile': ted_host.ted_web.PROFILE,
            'version': '4.27.12', 'marker_digest': 'previous-marker',
            'web_adapter': {'stateful': {'target': 'cab'}},
            'files': {self.runtime: {'current': 'runtime-report', 'baseline': 'runtime-old', 'deployed': self.runtime},
                      self.migration: {'current': 'migration-report', 'baseline': None, 'deployed': self.migration}},
            'stateful_baseline': {'schema': 'schema-before'},
            'stateful_current': {'schema': 'schema-current', 'runtime': 'reported-runtime'},
            'web_active': 'reported-web', 'live_proof': {'digest': 'reported-web'},
        }
        self.args = {'request_id': 'same-run', 'digest': 'reported',
                     'authorization': 'Requalification du même RUN autorisée.'}
        self.version = self.mock('cab_platform.ted_host.ted_web.version',
                                 return_value=('4.27.12', 'previous-marker'))
        self.source_version = self.mock('cab_platform.ted_host.source_version', return_value='4.27.12')
        self.mock('cab_platform.ted_host.resolve_web_adapter', return_value=self.record['web_adapter'])
        self.mock('cab_platform.ted_host.deployment_digest', return_value='reported')
        self.events = self.mock('cab_platform.ted_host.Event.objects.filter')
        self.events.return_value.first.return_value = None
        self.events.return_value.exists.return_value = True
        absent = Mock()
        absent.exists.return_value = False
        for model in ('GitDelivery', 'GitSessionEffect'):
            self.mock('cab_platform.core.models.' + model + '.objects.filter', return_value=absent)
        for target in ('c.working', 'scoped_ted_authority', 'inspect_reported_web_files'):
            self.mock('cab_platform.ted_host.' + target)
        self.mock('cab_platform.ted_host.live_contract', return_value=True)
        self.guard = self.mock('cab_platform.core.run_lifecycle.guard')
        self.mock('cab_platform.publication_boundary.frozen', return_value=False)
        self.mock('cab_platform.stage_reservations.deployment_keys', return_value=['deployment:/example'])
        self.mock('cab_platform.stage_reservations.require_uses')
        self.mock('cab_platform.ted_host.web_slot', return_value=Path('/unused/slot'))
        self.mock('cab_platform.ted_host.os.path.lexists', return_value=False)
        self.mock('cab_platform.ted_host.deployment_source_root', return_value='/worktree')
        self.mock('cab_platform.ted_host.renewed_web_candidate', return_value=Path('/unused/candidate'))
        self.mock('cab_platform.ted_host.file', side_effect=lambda _run, _root, path, **_kw: {
            'digest': self.record['files'][path]['current'], 'text': path,
        })
        self.reference = {
            'state': 'ACTIVE', 'version': '4.27.12', 'web_baseline': 'reported-web',
            'stateful_baseline': deepcopy(self.record['stateful_current']),
            'files': {path: {**item, 'baseline': item['current']} for path, item in self.record['files'].items()},
        }
        self.qualify = self.mock('cab_platform.ted_host.qualify_web', side_effect=lambda *a, **k: deepcopy(self.reference))
        self.copy = self.mock('cab_platform.ted_host.deployment_file',
                              side_effect=lambda _r, _rec, path, **kw: {'digest': self.record['files'][path]['current']})
        self.save = self.mock('cab_platform.ted_host.save')
        self.event = self.mock('cab_platform.ted_host.c.event')

    def mock(self, name, **kwargs):
        patcher = patch(name, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def reopen(self):
        return ted_host.reopen_reported_web(self.run, self.record, self.args)

    def test_same_version_uses_the_worktree_and_retains_receipt(self):
        receipt = self.reopen()
        self.assertEqual(self.qualify.call_args.kwargs['reference_root'], '/worktree')
        self.assertEqual(receipt['migration_files_preserved'], [self.migration])
        self.assertEqual(self.save.call_args.args[1]['files'][self.runtime]['source_baseline'], 'runtime-report')
        self.copy.assert_not_called()
        previous = self.event.call_args.args[2]
        self.assertEqual(previous['previous'], self.record)
        self.events.return_value.first.return_value = SimpleNamespace(data=previous)
        self.assertEqual(self.reopen(), receipt)
        self.save.assert_called_once()

    def test_upgraded_base_reintegrates_sources_and_preserves_schema(self):
        self.version.return_value = ('4.27.13', 'new-marker')
        self.source_version.return_value = '4.27.13'
        self.reference.update(version='4.27.13', web_baseline='packaged-web')
        self.reference['files'] = {path: {**item, 'current': item['baseline']}
                                   for path, item in self.record['files'].items()}
        self.reopen()
        self.assertEqual(self.qualify.call_args.kwargs['reference_root'], '/canonical')
        self.assertEqual(self.copy.call_count, 2)
        result = self.save.call_args.args[1]
        self.assertEqual(result['files'][self.migration]['current'], 'migration-report')
        self.assertEqual(result['stateful_baseline']['schema'], 'schema-current')

    def test_upgraded_base_accepts_only_linked_earlier_report(self):
        older = deepcopy(self.record)
        self.record['files'][self.runtime].update(baseline='runtime-intermediate',
                                                   source_baseline='runtime-intermediate')
        older['files'][self.runtime]['current'] = 'runtime-intermediate'
        self.record['files'][self.migration]['source_baseline'] = 'migration-report'
        self.events.return_value.order_by.return_value.__iter__.return_value = [SimpleNamespace(
            pk=10, data={'previous': older, 'receipt': {'previous_deployment_digest': 'reported'}},
        )]
        self.version.return_value = ('4.27.13', 'new-marker')
        self.source_version.return_value = '4.27.13'
        self.reference.update(version='4.27.13')
        self.reference['files'][self.runtime].update(baseline='runtime-old', current='runtime-old')
        self.reopen()
        self.assertEqual(self.save.call_args.args[1]['files'][self.runtime]['current'], 'runtime-report')

        self.events.return_value.exists.side_effect = [True, False]
        with (patch.object(ted_host, 'packaged_report_base_matches', return_value=False),
              patch.object(ted_host, 'reconciled_report_source', return_value=False)):
            with self.assertRaisesRegex(Refused, 'ted-reopen-source-divergent'):
                self.reopen()

    def test_upgraded_base_accepts_an_unchanged_report_with_both_git_blobs(self):
        import hashlib

        payload = b'upstream source at report time'
        packaged = hashlib.sha256(payload).hexdigest()
        self.version.return_value = ('4.27.13', 'new-marker')
        self.source_version.return_value = '4.27.13'
        self.reference.update(version='4.27.13')
        self.reference['files'][self.runtime].update(baseline=packaged, current=packaged)
        report = SimpleNamespace(pk=20)
        anchor = SimpleNamespace(kind='git-worktree-baseline-refreshed', data={'target': 'report-base'})
        events = self.events.return_value.order_by.return_value
        with (patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', 'base': 'head'}),
              patch('cab_platform.git_commit_remove.context', return_value=({}, {})),
              patch('cab_platform.publication_changelog.git_blob') as blob,
              patch.object(ted_host, 'reconciled_report_source', return_value=False)):
            events.first.side_effect = [report, anchor]
            blob.return_value = payload
            self.reopen()
            self.assertEqual([call.args[-1] for call in blob.call_args_list],
                             ['report-base:' + self.runtime, 'head:' + self.runtime])
            self.events.assert_any_call(
                run=self.run, pk__lt=report.pk,
                kind__in=('git-worktree-prepared', 'git-worktree-baseline-refreshed'),
            )
            item = self.save.call_args.args[1]['files'][self.runtime]
            self.assertEqual(item['source_baseline'], 'runtime-report')
            self.assertEqual(item['current'], 'runtime-report')

            for history, blobs in (
                ([None], []),
                ([report, None], []),
                ([report, anchor], [None]),
                ([report, anchor], [payload, b'divergent base']),
            ):
                with self.subTest(history=history, blobs=blobs):
                    events.first.side_effect = history
                    blob.side_effect = blobs
                    with self.assertRaisesRegex(Refused, 'ted-reopen-source-divergent'):
                        self.reopen()

            blob.reset_mock()
            with patch.object(ted_host, 'file', return_value={'digest': 'unverified-local'}):
                with self.assertRaisesRegex(Refused, 'ted-reopen-source-divergent'):
                    self.reopen()
            blob.assert_not_called()

    def test_upgraded_base_preserves_merged_bytes_on_proof(self):
        self.version.return_value = ('4.27.13', 'new-marker')
        self.source_version.return_value = '4.27.13'
        self.reference.update(version='4.27.13')
        self.reference['files'][self.runtime].update(baseline='runtime-upstream', current='runtime-upstream')
        with (patch.object(ted_host, 'file', side_effect=lambda _run, _root, path, **_kw: {
                    'digest': 'runtime-merged' if path == self.runtime else 'migration-report',
                    'text': 'merged bytes',
              }),
              patch.object(ted_host, 'reconciled_report_source', return_value=True) as proof):
            self.copy.return_value = {'digest': 'runtime-merged'}
            self.copy.side_effect = None
            self.reopen()
        proof.assert_called_once_with(self.run, self.runtime, 'runtime-report', 'runtime-merged', 'runtime-upstream')
        item = self.save.call_args.args[1]['files'][self.runtime]
        self.assertEqual(item['source_baseline'], 'runtime-merged')
        self.assertEqual(item['current'], 'runtime-merged')

    def test_merge_proof_requires_matching_upstream_blob(self):
        import hashlib

        upstream = b'main source'
        event = SimpleNamespace(data={'writes': {
            'before': {self.runtime: {'sha256': 'report'}},
            'after': {self.runtime: {'sha256': 'merged'}},
        }})
        self.events.return_value.order_by.return_value.first.return_value = event
        with (patch('cab_platform.git_workspaces.view', return_value={'state': 'PREPARED', 'base': 'head'}),
              patch('cab_platform.git_commit_remove.context', return_value=({}, {})),
              patch('cab_platform.publication_changelog.git_blob', return_value=upstream)):
            digest = hashlib.sha256(upstream).hexdigest()
            self.assertTrue(ted_host.reconciled_report_source(self.run, self.runtime, 'report', 'merged', digest))
            self.assertFalse(ted_host.reconciled_report_source(self.run, self.runtime, 'report', 'different', digest))
            self.assertFalse(ted_host.reconciled_report_source(self.run, self.runtime, 'report', 'merged', 'other'))

    def test_drift_and_uncertain_effect_refuse_before_saving(self):
        self.reference['stateful_baseline']['schema'] = 'wrong-schema'
        with self.assertRaisesRegex(Refused, 'baseline-divergent'):
            self.reopen()
        self.guard.side_effect = Refused('closure-effects-protected')
        with self.assertRaisesRegex(Refused, 'closure-effects-protected'):
            self.reopen()
        self.save.assert_not_called()

    def test_runtime_plan_carries_only_verified_migration_files(self):
        with patch.object(ted_host, 'scoped_ted_authority'):
            plan = ted_host.managed_stateful_plan(self.run, {}, {
                self.migration: {'sha256': 'migration-report'},
            }, {}, retained={self.migration: 'migration-report'})
            self.assertIsNone(plan['migration'])
            self.assertEqual(plan['operations'], [])
            self.assertEqual(plan['applied_migrations'], [self.migration])
            with self.assertRaisesRegex(Refused, 'migration-divergent'):
                ted_host.managed_stateful_plan(self.run, {}, {self.migration: {'sha256': 'changed'}},
                                              {}, retained={self.migration: 'migration-report'})

    def test_expired_review_requires_the_report_receipt(self):
        from cab_platform import stage_reservations

        self.run.configuration = {'ted': self.record}
        proof = self.mock('cab_platform.stage_reservations.Event.objects.filter')
        proof.return_value.exists.return_value = True
        self.assertTrue(stage_reservations.reported_ted_review(self.run, {'stage': 8}))
        self.assertEqual(proof.call_args.kwargs['data__digest'], ted_host.c.digest(self.record))
        self.assertFalse(stage_reservations.reported_ted_review(self.run, {'stage': 7}))
        proof.return_value.exists.return_value = False
        self.assertFalse(stage_reservations.reported_ted_review(self.run, {'stage': 8}))

    def test_observer_requires_acquired_migration_in_database(self):
        db = MagicMock()
        cursor = db.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [('logical', False, True), (0,)]
        request = {'mode': 'observe', 'application_role': 'cab_app', 'applied_migrations': ['0100_example']}
        with self.assertRaisesRegex(WebDeploymentError, 'schema-divergent'):
            ted_stateful_plan.apply_database(db, request, MagicMock())
        sql, arguments = cursor.execute.call_args.args
        self.assertIn('django_migrations', sql)
        self.assertEqual(arguments, (['0100_example'],))


if __name__ == '__main__':
    unittest.main(verbosity=2)
