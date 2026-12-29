"""Régression du prévol TED accepté avant l'ajout du runtime."""
from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import ted_host
from cab_platform.core.commands import Refused


class AmendTedWebPreflightTests(unittest.TestCase):
    def setUp(self):
        self.run = SimpleNamespace(stage=1, mandate={'paths': ['web', 'runtime']})
        self.record = {
            'state': 'ACTIVE', 'profile': ted_host.ted_web.PROFILE, 'root': '/installed/web',
            'version': '4.27.4', 'marker_digest': 'version-marker', 'web_adapter': {},
            'web_active': 'web', 'web_baseline': 'web', 'web_baseline_checks': {'/': 'html'},
            'consumer': {'name': 'service', 'origin': 'http://127.0.0.1:8790'},
            'files': {'web/page.ts': {'baseline': 'page', 'current': 'page'}},
        }
        self.revision = {'runtime': 'original-runtime', 'schema': 'original-schema'}
        self.args = {
            'request_id': 'ted-amend-01', 'digest': ted_host.deployment_digest(self.record),
            'files': ['runtime/routes.py'], 'stateful': True,
        }
        self.mock(ted_host.c, 'working')
        self.pending = self.mock(ted_host.c, 'no_pending', True)
        self.started = self.mock(ted_host, 'work_started', False)
        self.mock(ted_host, 'inspect_deployment')
        self.mock(ted_host, 'web_slot', Path('/unused/test/ted-slot'))
        self.slot_exists = self.mock(ted_host.os.path, 'lexists', False)
        self.mock(ted_host, 'live_contract', True)
        self.mock(ted_host, 'view', side_effect=lambda record, _run: record)
        self.reserve = self.mock('cab_platform.stage_reservations', 'require_uses')
        self.mock('cab_platform.resource_reservations', 'resource_guard')
        self.mock('cab_platform.workshops', 'workshop', Path('/private/test/workshop'))
        self.events = self.mock(ted_host.Event.objects, 'filter', Mock())
        self.events.return_value.first.return_value = None
        self.save = self.mock(ted_host, 'save')
        self.event = self.mock(ted_host.c, 'event')
        self.qualify = self.mock(ted_host, 'qualify_web', side_effect=self.qualify_candidate)

    def mock(self, module, name, return_value=None, **kwargs):
        if isinstance(module, str):
            replacement = patch(module + '.' + name, return_value=return_value, **kwargs)
        else:
            replacement = patch.object(module, name, return_value=return_value, **kwargs)
        return self.enterContext(replacement)

    def qualify_candidate(self, _run, deployment, **kwargs):
        self.assertEqual(kwargs['previous_files'], self.record['files'])
        candidate = kwargs['candidate_path']
        self.assertEqual(candidate.parent, Path('/private/test/workshop'))
        self.assertRegex(candidate.name, r'^ted-package-refresh-[a-f0-9]{32}$')
        updated = deepcopy(self.record)
        for path in deployment['files']:
            updated['files'].setdefault(path, {'baseline': 'new-source', 'current': 'new-source'})
        if deployment.get('stateful'):
            updated.update(stateful_baseline=self.revision, stateful_current=self.revision)
        return updated

    def amend(self, **args):
        return ted_host.amend_web_preflight(self.run, self.record, {**self.args, **args})

    def test_promotes_unused_web_preflight_to_runtime_on_same_release(self):
        result = self.amend()
        self.assertEqual(result['version'], self.record['version'])
        self.assertEqual(result['stateful_baseline'], self.revision)
        self.assertEqual(set(result['files']), {'web/page.ts', 'runtime/routes.py'})
        self.reserve.assert_called_once_with(self.run, resources=['deployment:/installed/web'])
        self.save.assert_called_once_with(self.run, result)
        self.assertEqual(self.event.call_args.args[2]['previous'], self.record)

    def test_extends_a_web_only_candidate_with_another_framed_source(self):
        result = self.amend(files=['web/theme.css'], stateful=False)
        self.assertEqual(set(result['files']), {'web/page.ts', 'web/theme.css'})
        self.assertNotIn('stateful_baseline', result)

    def test_same_request_reads_original_receipt_even_after_stage_change(self):
        expected = self.amend()
        self.events.return_value.first.return_value = SimpleNamespace(data=self.event.call_args.args[2])
        self.run.stage = 7
        self.pending.return_value = False
        self.assertEqual(self.amend(), expected)
        self.qualify.assert_called_once()
        with self.assertRaisesRegex(Refused, 'ted-web-amend-request-conflict'):
            self.amend(files=['runtime/other.py'])

    def test_rejects_stale_concurrent_request_or_unframed_file(self):
        for args, code in [
            ({'digest': 'stale'}, 'ted-web-amend-stale'),
            ({'files': ['elsewhere/script.py']}, 'ted-source-outside-framing'),
        ]:
            with self.subTest(args=args), self.assertRaisesRegex(Refused, code):
                self.amend(**args)
        self.qualify.assert_not_called()
        self.save.assert_not_called()

    def test_protects_unknown_operation_and_partial_activation(self):
        self.pending.return_value = False
        with self.assertRaisesRegex(Refused, 'ted-web-amend-protected'):
            self.amend()
        self.pending.return_value = True
        self.slot_exists.return_value = True
        with self.assertRaisesRegex(Refused, 'ted-web-amend-protected'):
            self.amend()
        self.qualify.assert_not_called()
        self.save.assert_not_called()

    def test_rejects_edited_candidate_and_preserves_receipt_on_failure(self):
        self.record['files']['web/page.ts']['current'] = 'edited'
        self.args['digest'] = ted_host.deployment_digest(self.record)
        with self.assertRaisesRegex(Refused, 'ted-web-amend-protected'):
            self.amend()
        self.record['files']['web/page.ts']['current'] = 'page'
        self.args['digest'] = ted_host.deployment_digest(self.record)
        self.qualify.side_effect = OSError('candidate preparation interrupted')
        with self.assertRaises(OSError):
            self.amend()
        self.save.assert_not_called()
        self.event.assert_not_called()

    def test_rejects_baseline_drift_and_missing_reservation(self):
        self.reserve.side_effect = Refused('stage-reservation-required', 409)
        with self.assertRaisesRegex(Refused, 'stage-reservation-required'):
            self.amend()
        self.qualify.assert_not_called()
        self.reserve.side_effect = None
        divergent = {**self.record, 'marker_digest': 'different'}
        self.qualify.side_effect = None
        self.qualify.return_value = divergent
        with self.assertRaisesRegex(Refused, 'ted-web-amend-baseline-divergent'):
            self.amend()
        self.save.assert_not_called()


class TedPostgresqlResourceAmendmentTests(unittest.TestCase):
    def setUp(self):
        self.migration = '0095_inventory'
        self.path = 'src/cab_platform/core/migrations/' + self.migration + '.py'
        completed = Mock()
        completed.exists.return_value = False
        self.run = SimpleNamespace(
            run_id='run-existing', stage=6, mandate={'framing_digest': 'framing', 'resources': ['browser:test']},
            review={}, suspension='', configuration={}, finalization_evidence=completed, save=Mock(),
        )
        self.record = {
            'state': 'ACTIVE', 'profile': ted_host.ted_web.PROFILE,
            'web_adapter': {'stateful': {'adapter': 'cab-postgresql', 'managed': True}},
            'web_baseline': 'web', 'web_active': 'web',
            'stateful_baseline': {'schema': 'schema'}, 'stateful_current': {'schema': 'schema'},
            'files': {self.path: {'baseline': None, 'current': 'migration'}},
        }
        self.operation = {'kind': 'create-table', 'table': 'devops', 'columns': {'id': 'text'},
                          'primary_key': 'id', 'electric': False}
        self.args = {'request_id': 'resource-amend-01', 'digest': 'candidate',
                     'authorization': 'Validation explicite du développeur pour ce plan',
                     'plan': {'migration': self.migration, 'operations': [self.operation]}}
        self.prior = self.patch('cab_platform.ted_host.Event.objects.filter').return_value.first
        self.prior.return_value = None
        self.patch('cab_platform.ted_host.c.working')
        self.patch('cab_platform.ted_host.scoped_ted_authority')
        self.patch('cab_platform.ted_host.deployment_digest', return_value='candidate')
        self.patch('cab_platform.ted_host.live_contract', return_value=True)
        self.started = self.patch('cab_platform.ted_host.work_started', return_value=False)
        self.patch('cab_platform.core.models.GitDelivery.objects.filter', return_value=completed)
        self.patch('cab_platform.core.models.GitSessionEffect.objects.filter', return_value=completed)
        self.guard = self.patch('cab_platform.core.run_lifecycle.guard')
        self.patch('cab_platform.ted_host.web_slot', return_value=Path('/unused/slot'))
        self.slot_exists = self.patch('cab_platform.ted_host.os.path.lexists', return_value=False)
        self.patch('cab_platform.ted_host.inspect_deployment')
        self.event = self.patch('cab_platform.ted_host.c.event')

    def patch(self, target, **kwargs):
        patcher = patch(target, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def amend(self):
        return ted_host.amend_postgresql_resources(self.run, self.record, self.args)

    def test_create_table_preserves_candidate_and_replays_committed_receipt(self):
        baseline = deepcopy(self.record)
        receipt = self.amend()
        event = self.event.call_args.args[2]
        self.prior.return_value = SimpleNamespace(data=event)
        self.assertEqual(self.amend(), receipt)
        self.assertEqual(self.record, baseline)
        self.assertEqual(self.run.mandate['resources'], ['browser:test', 'postgresql:ted:devops'])
        self.assertEqual(receipt['previous_framing_digest'], 'framing')
        self.assertEqual(receipt['deployment_digest'], 'candidate')
        self.run.save.assert_called_once()
        self.event.assert_called_once()
        self.args['authorization'] = 'Autre autorisation explicite du développeur'
        with self.assertRaisesRegex(Refused, 'ted-resource-amend-request-conflict'):
            self.amend()

    def test_add_columns_to_another_table_with_unissued_preparation(self):
        self.args['plan']['operations'] = [
            {'kind': 'add-columns', 'table': 'inventory', 'columns': {'source': 'text'}, 'electric': True},
        ]
        self.slot_exists.return_value = True
        verify = self.patch('cab_platform.ted_host.unissued_web_preparation')
        self.assertEqual(self.amend()['resources_added'], ['postgresql:ted:inventory'])
        verify.assert_called_once_with(self.record, Path('/unused/slot'))

    def test_scope_and_effect_protections_do_not_modify_the_run(self):
        self.args['digest'] = 'obsolete'
        with self.assertRaisesRegex(Refused, 'ted-resource-amend-stale'):
            self.amend()
        self.args['digest'] = 'candidate'
        self.args['plan']['migration'] = '0096_outside'
        with self.assertRaisesRegex(Refused, 'ted-stateful-plan-invalid'):
            self.amend()
        self.args['plan']['migration'] = self.migration
        self.started.return_value = True
        with self.assertRaisesRegex(Refused, 'ted-resource-amend-protected'):
            self.amend()
        self.started.return_value = False
        self.guard.side_effect = Refused('closure-effects-protected')
        with self.assertRaisesRegex(Refused, 'closure-effects-protected'):
            self.amend()
        self.run.save.assert_not_called()
        self.event.assert_not_called()

    def test_build_rejects_missing_resource_before_preparation(self):
        self.record.update(root='/installed/web', web_source='/private/candidate')
        self.patch('cab_platform.ted_host.web_build_revision', return_value='candidate')
        self.patch('cab_platform.ted_host.require_matching_versions')
        build = self.patch('cab_platform.execution.build_active_web')
        with self.assertRaisesRegex(Refused, 'ted-stateful-plan-outside-framing') as rejected:
            ted_host.build_web_active(self.run, self.record, self.args['plan'])
        self.assertEqual(rejected.exception.details['missing_resources'], ['postgresql:ted:devops'])
        build.assert_not_called()

    def test_unverified_preparation_cannot_amend_framing(self):
        self.slot_exists.return_value = True
        self.patch('cab_platform.ted_host.unissued_web_preparation',
                   side_effect=Refused('ted-rebase-protected'))
        with self.assertRaisesRegex(Refused, 'ted-rebase-protected'):
            self.amend()
        self.run.save.assert_not_called()


class RefreshTedSameVersionTests(unittest.TestCase):
    def setUp(self):
        self.run = SimpleNamespace()
        self.record = {
            'state': 'ACTIVE', 'profile': ted_host.ted_web.PROFILE, 'root': '/installed/web',
            'version': '4.31.2', 'marker_digest': 'same-marker', 'web_adapter': {},
            'web_active': 'original-web', 'web_baseline': 'original-web',
            'files': {'frontend/src/page.tsx': {'baseline': 'original', 'current': 'original'}},
        }
        self.candidate = Path('/private/test/ted-package-refresh')
        self.updated = {**deepcopy(self.record), 'web_active': 'new-web', 'web_baseline': 'new-web'}
        self.enterContext(patch('cab_platform.version_skill.publication_only', return_value=True))
        self.enterContext(patch.object(ted_host, 'live_contract', return_value=True))
        self.started = self.enterContext(patch.object(ted_host, 'work_started', return_value=False))
        self.enterContext(patch.object(ted_host, 'web_slot', return_value=Path('/unused/slot')))
        self.enterContext(patch.object(ted_host.os.path, 'lexists', return_value=False))
        self.enterContext(patch.object(ted_host, 'resolve_web_adapter', return_value={}))
        self.enterContext(patch.object(ted_host, 'source_version', return_value='4.31.2'))
        self.version = self.enterContext(patch.object(ted_host.ted_web, 'version',
                                                     return_value=('4.31.2', 'same-marker')))
        self.enterContext(patch.object(ted_host, 'renewed_web_candidate', return_value=self.candidate))
        self.qualify = self.enterContext(patch.object(ted_host, 'qualify_web', return_value=self.updated))
        self.event = self.enterContext(patch.object(ted_host.c, 'event'))

    def renew(self, **args):
        return ted_host.refresh_web_preflight(self.run, self.record, {
            'digest': ted_host.deployment_digest(self.record), **args,
        })

    def test_renewal_verifies_previous_files_and_keeps_the_original_receipt(self):
        result = self.renew()
        self.qualify.assert_called_once_with(self.run, {
            'profile': ted_host.ted_web.PROFILE, 'files': ['frontend/src/page.tsx'],
        }, candidate_path=self.candidate, previous_files=self.record['files'])
        self.assertEqual(result['version'], self.record['version'])
        self.assertEqual(result['web_baseline'], 'new-web')
        self.assertEqual(result['web_slot_epoch'], self.candidate.name)
        self.assertEqual(self.event.call_args.args[2]['previous'], self.record)
        self.assertEqual(self.record['web_baseline'], 'original-web')

    def test_protects_unchanged_generation_and_changed_stateful_baseline(self):
        self.updated['web_baseline'] = self.record['web_baseline']
        with self.assertRaisesRegex(Refused, 'ted-rebase-web-generation-unchanged'):
            self.renew()
        self.updated.update(web_baseline='new-web', stateful_baseline={'runtime': 'changed'})
        with self.assertRaisesRegex(Refused, 'ted-rebase-stateful-baseline-divergent'):
            self.renew()
        self.event.assert_not_called()

    def test_protects_a_started_operation_a_local_edit_and_a_changed_marker(self):
        self.started.return_value = True
        with self.assertRaisesRegex(Refused, 'ted-rebase-protected'):
            self.renew()
        self.started.return_value = False
        item = self.record['files']['frontend/src/page.tsx']
        item['current'] = 'edited'
        with self.assertRaisesRegex(Refused, 'ted-rebase-protected'):
            self.renew()
        item['current'] = item['baseline']
        self.version.return_value = ('4.31.2', 'different-marker')
        with self.assertRaisesRegex(Refused, 'ted-rebase-version-divergent'):
            self.renew()
        self.qualify.assert_not_called()
        self.event.assert_not_called()

    def test_preserves_receipt_if_the_build_witness_or_preimages_diverge(self):
        for reason in ('ted-web-baseline-build-divergent', 'ted-live-digest-divergent',
                       'ted-source-drift:frontend/src/page.tsx'):
            with self.subTest(reason=reason):
                self.qualify.side_effect = Refused(reason)
                with self.assertRaisesRegex(Refused, reason):
                    self.renew()
        self.event.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
