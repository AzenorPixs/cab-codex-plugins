"""Vérifications ciblées des preuves de reprise après initialisation du jalon."""

import base64
from contextlib import ExitStack, nullcontext
from copy import deepcopy
from datetime import timedelta
import hashlib
import os
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import SimpleTestCase
from django.utils import timezone

from cab_platform import project_metadata, release_project_state_recovery as recovery
from cab_platform import session_delivery as delivery
from cab_platform.core.commands import Refused


def encoded(raw):
    return base64.b64encode(raw).decode('ascii')


class ProjectStateReleaseRecoveryTests(SimpleTestCase):
    def test_inverse_of_real_automatic_writer_with_and_without_final_newline(self):
        for final in (b'', b'\n'):
            with self.subTest(final=final), TemporaryDirectory() as root:
                root = Path(root).resolve()
                before = b'PROJECT_ID=fixture\nPROJECT_VERSION=0.0.1' + final
                source = root / 'project.env'
                source.write_bytes(before)
                project = SimpleNamespace(root=str(root), owner_uid=os.getuid())
                snapshot = {'source_digest': hashlib.sha256(before).hexdigest()}
                with (patch.object(project_metadata, '_project_state_projection'),
                      patch.object(recovery.Event.objects, 'create') as event):
                    project_metadata._initialize_project_state(project, snapshot, 'operational', 'a' * 64)
                self.assertEqual(event.call_args.kwargs['data'], {
                    'state': 'operational', 'observation': 'a' * 64, 'automatic': True,
                })
                after = encoded(source.read_bytes())
                frozen = delivery.configuration_digest(encoded(before))
                self.assertEqual(recovery.configuration_proof(after, 'operational', frozen),
                                 delivery.configuration_digest(after))
                self.assertEqual(encoded(source.read_bytes()), after)

    def test_rejects_additional_change_duplicate_or_noncanonical_assignment(self):
        before = b'PROJECT_ID=fixture\nPROJECT_VERSION=0.0.1\n'
        frozen = delivery.configuration_digest(encoded(before))
        invalid = (
            before + b'PROJECT_DOCKERED=yes\nPROJECT_STATE=operational\n',
            before + b'PROJECT_STATE=operational\nPROJECT_STATE=operational\n',
            before + b'PROJECT_STATE = operational\n',
        )
        for raw in invalid:
            with self.subTest(raw=raw), self.assertRaises(Refused):
                recovery.configuration_proof(encoded(raw), 'operational', frozen)

    def test_requires_exact_historical_event(self):
        now = timezone.now()
        row = SimpleNamespace(project_id='fixture', created=now - timedelta(minutes=2))
        event = SimpleNamespace(created=now - timedelta(minutes=1), run_id=None,
                                kind='project-state-initialized',
                                data={'state': 'operational', 'observation': 'a' * 64, 'automatic': True})
        with patch.object(recovery.Event.objects, 'filter') as events:
            history = events.return_value.order_by.return_value
            history.__getitem__.return_value = [event]
            self.assertEqual(recovery.automatic_event(row, now), event)
            for entries in ([], [event, event]):
                history.__getitem__.return_value = entries
                with self.assertRaisesRegex(Refused, 'release-project-state-event-ambiguous'):
                    recovery.automatic_event(row, now)
            history.__getitem__.return_value = [event]
            with self.assertRaisesRegex(Refused, 'release-project-state-event-unproven'):
                recovery.automatic_event(row, event.created)
            event.data = {'state': 'operational', 'observation': 'a' * 64, 'actor': 'fixture-admin'}
            with self.assertRaisesRegex(Refused, 'release-project-state-event-unproven'):
                recovery.automatic_event(row, now)

    def test_refuses_any_progress_beyond_configuration_and_unknown(self):
        now = timezone.now()
        progress = recovery.PublicationProgress(('docker',))
        progress.set('configuration', 'FAILED', error=recovery.DRIFT, details={}, at=now.isoformat())
        receipt = {'error': recovery.DRIFT, 'publisher': 'cab', 'progress': progress.snapshot()}
        step = SimpleNamespace(state='FAILED', receipt=receipt, updated=now)
        self.assertEqual(recovery.failure_time(step), now)
        for state, extra in (('UNKNOWN', {}), ('FAILED', {'executed': True})):
            pending = SimpleNamespace(state=state, receipt={**receipt, **extra}, updated=now)
            with self.subTest(state=state, extra=extra), self.assertRaises(Refused):
                recovery.failure_time(pending)
        for key in ('inventory', 'connection', 'docker-login', 'docker-push'):
            changed = deepcopy(receipt)
            item = next(item for item in changed['progress']['steps'] if item['key'] == key)
            item['state'] = 'RUNNING'
            with self.subTest(key=key), patch.object(step, 'receipt', changed), self.assertRaises(Refused):
                recovery.failure_time(step)

    def test_snapshot_after_native_postcommit_resume_preserves_historical_receipts(self):
        now = timezone.now()
        intent_id = 81
        prior = {'delivery_id': 2, 'version': '0.0.1', 'commit': '1' * 40, 'tag_oid': '2' * 40}
        request = {'kind': 'resume', 'mode': 'recovery', 'project_id': 'fixture',
                   'run_id': 'run', 'delivery_id': 2, 'request_id': 'native-resume'}
        admitted = SimpleNamespace(pk=intent_id, created=now - timedelta(minutes=5), data={
            'request': request, 'request_id': request['request_id'],
            'observed': {'kind': 'resume', 'mode': 'recovery', 'version': '0.0.1', 'delivery': prior},
        })
        started = SimpleNamespace(pk=82, created=now - timedelta(minutes=4),
                                  data={'intent_id': intent_id, 'original': prior})
        effect = SimpleNamespace(pk=4, created=started.created, updated=now - timedelta(minutes=3))
        automatic = SimpleNamespace(pk=83, created=now - timedelta(minutes=2),
                                    data={'automatic': True, 'state': 'operational'})
        commit = {'branch': 'refs/heads/main', 'commit': '3' * 40, 'tag_oid': '4' * 40}
        markers = recovery.preservation_markers(intent_id)
        progress = recovery.PublicationProgress(('docker',))
        progress.set('configuration', 'FAILED', error=recovery.DRIFT, details={}, at=now.isoformat())
        failure = {**markers, 'error': recovery.DRIFT, 'publisher': 'cab', 'progress': progress.snapshot()}
        stage = {'state': 'ADMITTED', 'delivery_id': 2, 'version': '0.0.1',
                 'scope': 'project', 'source_revision': 'source', 'reference': 'publication'}
        run = SimpleNamespace(project_id='fixture', run_id='run', configuration={
            'stage_protocol': {'current': {'stage': 11, 'attempt': 1, 'cab': stage}},
        })
        plan = {'scope': 'project', 'docker': True, 'debian': False, 'isolated_artifacts': True,
                'publication_ref': 'publication', 'source_revision': 'source',
                'artifact_config_digest': '5' * 64, 'recovery_intent': intent_id,
                'forges': [{'name': forge} for forge in ('FORGEJO', 'GITHUB', 'GITLAB')]}
        steps = {key: SimpleNamespace(key=key, state='COMPLETED', receipt={}, updated=now)
                 for key in delivery._delivery_keys(plan)}
        steps['commit'].receipt = {**commit, 'intent_id': intent_id}
        steps['release:GITLAB'].state = 'FAILED'
        steps['release:GITLAB'].receipt = failure
        for key in ('verify:FORGEJO', 'verify:GITHUB', 'verify:GITLAB', 'retire'):
            steps[key].state = 'PENDING'
            steps[key].receipt = markers.copy()
        row = SimpleNamespace(pk=2, project_id='fixture', run=run, version='0.0.1', state='PARTIAL',
                              commit_oid=commit['commit'], tag_oid=commit['tag_oid'], git_index_id=3,
                              git_index=SimpleNamespace(state='COMMITTED'), plan=plan,
                              created=now - timedelta(minutes=6),
                              steps=SimpleNamespace(order_by=lambda _: steps.values()))
        with ExitStack() as stack:
            stack.enter_context(patch.object(recovery, 'protection'))
            events = stack.enter_context(patch.object(recovery.Event.objects, 'filter'))
            scope = events.return_value
            scope.filter.side_effect = lambda **kwargs: ([started] if 'data__intent_id' in kwargs
                                                          else SimpleNamespace(first=lambda: admitted))
            effects = stack.enter_context(patch.object(recovery.GitSessionEffect.objects, 'filter'))
            selected = effects.return_value.filter
            selected.return_value.first.return_value = effect
            stack.enter_context(patch.object(recovery.GitDeliveryReservation.objects, 'filter', return_value=[]))
            stack.enter_context(patch.object(recovery, 'automatic_event', return_value=automatic))
            stack.enter_context(patch.object(recovery, 'configuration', return_value=('raw', 'normalized', {})))
            stack.enter_context(patch.object(recovery, 'observe_identity', return_value={'artifact': 'verified'}))
            proof, failed_step = recovery.snapshot(row)
            selected.assert_called_once_with(request_id='EFFECT-81', receipt=commit)
            self.assertEqual(proof['native_resume']['commit_effect'], effect.pk)
            self.assertEqual(failed_step.receipt, failure)
            for name in ('verify:FORGEJO', 'verify:GITHUB', 'verify:GITLAB', 'retire'):
                self.assertEqual(steps[name].receipt, markers)
            for invalid in ({**markers, 'intent_id': 999}, {**markers, 'executed': True}):
                with patch.object(steps['retire'], 'receipt', invalid):
                    with self.assertRaisesRegex(Refused, 'release-project-state-step-divergent'):
                        recovery.snapshot(row)
            with patch.object(steps['release:GITLAB'], 'receipt', {**failure, 'executed': True}):
                with self.assertRaisesRegex(Refused, 'release-project-state-effect-protected'):
                    recovery.snapshot(row)
            with patch.dict(request, delivery_id=3):
                with self.assertRaisesRegex(Refused, 'release-project-state-native-resume-unproven'):
                    recovery.snapshot(row)
            selected.return_value.first.return_value = None
            with self.assertRaisesRegex(Refused, 'release-project-state-commit-unproven'):
                recovery.snapshot(row)

    def test_worker_checks_source_digest_before_publication(self):
        project = SimpleNamespace()
        before = encoded(b'PROJECT_VERSION=0.0.1\nPROJECT_STATE=operational\n')
        normalized = delivery.configuration_digest(before)
        with patch.object(delivery, 'file_operation', return_value={'content': before, 'digest': 'a' * 64}):
            with self.assertRaisesRegex(Refused, recovery.DRIFT):
                delivery.artifact_source(project, '0.0.1', config_digest=normalized,
                                         expected_source_digest='b' * 64)

    def test_existing_request_returns_receipt_without_dispatch_and_rejects_reuse(self):
        run = SimpleNamespace(run_id='run', project_id='fixture')
        row = SimpleNamespace(pk=2)
        actor = SimpleNamespace(active=True, pk='system-admin', uid=0, role='admin')
        args = {'action': recovery.ACTIONS[1], 'project_id': 'fixture', 'run_id': 'run',
                'delivery_id': 2, 'request_id': 'repeat-request', 'expected_digest': 'b' * 64,
                'authorization': 'Validation administrative du reçu d’origine.'}
        prior = SimpleNamespace(data={'fingerprint': recovery.c.digest(args), 'receipt': {'delivery_id': 2}})
        with ExitStack() as stack:
            stack.enter_context(patch.object(recovery, 'git_guard', side_effect=nullcontext))
            stack.enter_context(patch.object(recovery.transaction, 'atomic', side_effect=nullcontext))
            stack.enter_context(patch.object(recovery.c, 'run_scope', return_value=run))
            stack.enter_context(patch.object(recovery.Project, 'objects'))
            deliveries = stack.enter_context(patch.object(recovery.GitDelivery, 'objects'))
            events = stack.enter_context(patch.object(recovery.Event, 'objects'))
            snapshot = stack.enter_context(patch.object(recovery, 'snapshot'))
            dispatch = stack.enter_context(patch.object(delivery, '_launch_delivery'))
            stack.enter_context(patch.object(delivery, '_delivery_view', return_value={'state': 'COMPLETED'}))
            deliveries.select_related.return_value.filter.return_value.select_for_update.return_value.first.return_value = row
            events.filter.return_value.first.return_value = prior
            self.assertEqual(recovery.dispatch(actor, args)['receipt'], prior.data['receipt'])
            with self.assertRaisesRegex(Refused, 'release-project-state-request-conflict'):
                recovery.dispatch(actor, {**args, 'authorization': 'Une autre intention pour la même demande.'})
            snapshot.assert_not_called()
            dispatch.assert_not_called()
            events.filter.return_value.first.return_value = None
            snapshot.return_value = ({'delivery_id': 2}, object())
            with self.assertRaisesRegex(Refused, 'release-project-state-preview-stale'):
                recovery.dispatch(actor, args)
            deliveries.select_related.return_value.filter.return_value.select_for_update.assert_called()
            dispatch.assert_not_called()

    def test_resumed_worker_uses_only_target_release_and_normal_end(self):
        targets = [{'name': forge, 'signature': forge, 'branch': 'main'}
                   for forge in ('FORGEJO', 'GITHUB', 'GITLAB')]
        project = SimpleNamespace(pk='fixture')
        row = SimpleNamespace(pk=2, project=project, run='run', version='0.0.1',
                              tag_oid='a' * 40, concurrent=False,
                              plan={'docker': True, 'debian': False, 'forges': targets,
                                    'changelog_projection': {}})
        acquired = {'release:FORGEJO', 'release:GITHUB'}
        calls = []

        def find(key):
            return SimpleNamespace(state='COMPLETED' if key in acquired else 'PENDING')

        def publish(_project, target, _version, _plan, _mark):
            calls.append(target['name'])
            return {'exit_code': 0}

        row.steps = SimpleNamespace(get=find)
        with (patch.object(delivery, '_start_reserved_step', return_value=True) as start,
              patch.object(delivery.Project if hasattr(delivery, 'Project') else recovery.Project,
                           'objects') as projects,
              patch.object(delivery, 'execute_native_publication', side_effect=publish),
              patch.object(delivery, 'verify_version') as verify,
              patch.object(delivery, '_set_step'), patch.object(delivery, '_retire_index') as retire,
              patch.object(delivery, 'attest_delivery') as attest,
              patch.object(delivery, '_set_delivery_state') as state):
            projects.get.return_value = project
            delivery._finish_after_artifacts(row, {'commit': 'b' * 40, 'tag_oid': row.tag_oid}, row.plan,
                                             only_release='release:GITLAB')
        self.assertEqual(calls, ['GITLAB'])
        start.assert_called_once_with(row, 'release:GITLAB')
        self.assertEqual(verify.call_count, 3)
        retire.assert_called_once_with(row.pk)
        attest.assert_called_once_with(row.pk)
        state.assert_called_once_with(row.pk, 'COMPLETED')
