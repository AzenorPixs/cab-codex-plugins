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
