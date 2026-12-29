"""Régressions de la préparation privée et de la bascule exclusive TED."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import stage_reservations, ted_concurrent as concurrent, ted_host as host
from cab_platform.core.commands import Refused


class ConcurrentTedCandidatesTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.run = SimpleNamespace(pk=11, actor=SimpleNamespace(uid=self.root.stat().st_uid),
                                   project_id='cab', run_id='web-candidate', generation=1)
        self.record = {'root': '/installed/web', 'concurrent': True, 'candidate_only': True,
                       'concurrent_stateful': False,
                       'profile': 'active-web', 'state': 'ACTIVE', 'version': '4.30.5',
                       'marker_digest': 'version', 'web_baseline': 'web', 'web_active': 'web',
                       'web_adapter': {'inputs': ['page.js'], 'argv': []},
                       'files': {'page.js': {'deployed': 'page.js', 'baseline': 'original', 'current': 'new'}},
                       'queue_revision': 'tested', 'queue_ticket': 'first',
                       'candidate_build': {'root': '/private/built', 'source': 'source', 'web': 'built'}}

    def candidate(self, name, content):
        source = self.root / name
        source.mkdir()
        (source / 'page.js').write_text(content, encoding='utf-8')
        return {**self.record, 'web_source': str(source)}

    def test_candidate_inputs_are_isolated_and_fingerprinted(self):
        web = self.candidate('web', 'web candidate')
        runtime = self.candidate('runtime', 'runtime candidate')
        old = concurrent.source_digest(web)
        self.assertNotEqual(old, concurrent.source_digest(runtime))
        (Path(runtime['web_source']) / 'page.js').write_text('second revision', encoding='utf-8')
        self.assertEqual(concurrent.source_digest(web), old)

    def test_ready_queue_skips_superseded_tickets(self):
        peer = SimpleNamespace(pk=22, configuration={'ted': {'queue_ticket': 'peer'}})
        self.run.configuration = {'ted': self.record}
        stale = SimpleNamespace(run=peer, run_id=peer.pk, data={'ticket': 'stale'})
        active = SimpleNamespace(run=peer, run_id=peer.pk, data={'ticket': 'peer'})
        ours = SimpleNamespace(run=self.run, run_id=self.run.pk, data={'ticket': 'first'})
        with patch.object(concurrent.Event.objects, 'filter') as events:
            rows = events.return_value.select_related.return_value.order_by
            rows.return_value = [stale, ours, active]
            self.assertTrue(concurrent.first_in_queue(self.run, self.record))
            rows.return_value = [active, ours]
            self.assertFalse(concurrent.first_in_queue(self.run, self.record))

    def test_uncertain_web_only_slot_protects_the_shared_deployment(self):
        peer = SimpleNamespace(configuration={'ted': self.record})
        with patch.object(host.Run.objects, 'filter') as runs, patch.object(host, 'web_slot') as slot:
            slot.return_value = self.root / 'slot'
            historical = MagicMock()
            historical.exclude.return_value = historical
            historical.__iter__.return_value = []
            managed = Mock()
            managed.exclude.return_value = [peer]
            runs.side_effect = [historical, managed, historical, managed]
            self.assertFalse(stage_reservations.deployment_conflict(self.run, 'deployment:/installed/web'))
            slot.return_value.mkdir()
            self.assertTrue(stage_reservations.deployment_conflict(self.run, 'deployment:/installed/web'))

    def admit(self, *, changed=False, conflict=False):
        base = deepcopy(self.record)
        base['candidate_only'] = False
        if conflict:
            base['files']['page.js']['baseline'] = 'another edit'
        if changed:
            base['web_active'] = base['web_baseline'] = 'updated web'
        with (patch.object(stage_reservations, 'require_uses') as leases,
              patch.object(concurrent, 'first_in_queue', return_value=True),
              patch.object(concurrent, 'prepared_revision', return_value='tested'),
              patch.object(concurrent, 'edited_files', return_value={'page.js': {'text': 'new'}}),
              patch.object(concurrent, 'source_digest', return_value='source'),
              patch.object(host, 'renewed_web_candidate', return_value=self.root / 'new'),
              patch.object(host, 'web_slot', return_value=self.root / 'slot'),
              patch.object(host, 'qualify_web', return_value=base),
              patch.object(host, 'deployment_file', return_value={'digest': 'new'}),
              patch.object(host.c, 'event')):
            if conflict:
                with self.assertRaisesRegex(Refused, 'ted-source-drift:page.js'):
                    concurrent.admit(self.run, self.record)
                return
            self.record['web_adapter']['stateful'] = {'socket': '/control', 'target': 'cab'}
            self.record['concurrent_stateful'] = True
            base['web_adapter']['stateful'] = self.record['web_adapter']['stateful']
            result = concurrent.admit(self.run, self.record)
            leases.assert_called_once_with(self.run, resources=['deployment:/installed/web', 'deployment:/control/cab'])
            return result

    def test_exclusive_admission_preserves_valid_candidate(self):
        self.assertFalse(self.admit()['candidate_only'])

    def test_advanced_base_requires_candidate_requalification(self):
        result = self.admit(changed=True)
        self.assertTrue(result['candidate_only'])
        self.assertTrue(result['candidate_requalification_required'])

    def test_same_file_conflict_blocks_admission(self):
        self.admit(conflict=True)

    def test_concurrent_migration_rejected(self):
        from cab_platform.ted_stateful_plan import MIGRATION_PATH

        with self.assertRaisesRegex(Refused, 'ted-concurrent-migration-unsupported'):
            concurrent.require_stable_schema([MIGRATION_PATH + '0100_change.py'])
