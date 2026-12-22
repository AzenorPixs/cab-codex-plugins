"""Conservation Git NV et reprise d’un RUN qualifié après une mise à jour."""
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from cab_platform import stage_protocol, version_skill
from cab_platform.core.commands import Refused


class GitNVVersionTests(SimpleTestCase):
    def setUp(self):
        self.run = SimpleNamespace(
            generation=1, project=SimpleNamespace(root='/project'),
            configuration={'versioning_policy': version_skill.PUBLICATION_ONLY},
        )
        self.policy = {'nature': 'delivery', 'target_version': '7.3.2'}
        self.current = self.enterContext(patch('cab_platform.session_delivery.version_policy'))
        self.current.return_value = {'current_version': '7.3.2'}
        self.retention = self.enterContext(patch.object(version_skill, '_retention_receipt', return_value=None))
        self.align = self.enterContext(patch.object(version_skill, '_aligned_without_version_write', return_value=False))
        self.enterContext(patch('cab_platform.git_workspaces.worktree_required', return_value=True))

    def test_equal_targets_only_preserve_git_nv(self):
        for mandate, expected in ((['GIT', 'NV'], 'preserve'), (['GITF', 'NV'], 'preserve'),
                                  (['CICD', 'NV'], 'explicit'), (['GIT'], 'explicit')):
            with self.subTest(mandates=mandate):
                self.assertEqual(version_skill.rule(self.run, policy=self.policy, mandates=mandate)['mode'], expected)

    def test_new_target_preserves_explicit_version_selection(self):
        policy = {**self.policy, 'target_version': '7.3.3'}
        result = version_skill.rule(self.run, policy=policy, mandates=['GIT', 'NV'])
        self.assertEqual(result, {'mode': 'explicit', 'target_version': '7.3.3'})

    def test_newer_public_version_uses_original_no_write_receipt(self):
        self.current.return_value = {'current_version': '7.3.3'}
        self.align.return_value = True
        finalization = Mock()
        finalization.order_by.return_value.first.return_value = SimpleNamespace(policy=self.policy)
        finalization.first.return_value = SimpleNamespace(policy=self.policy)
        with (patch('cab_platform.stage_actions.mandates_for', return_value=['GIT', 'NV']),
              patch.object(version_skill.FinalizationPlan.objects, 'filter', return_value=finalization),
              patch('cab_platform.git_workspaces.source_project', return_value=SimpleNamespace(root='/worktree')),
              patch('cab_platform.session_delivery.delivery_version_selection') as select):
            receipt = stage_protocol._publication_parameters(self.run, {})
        self.assertEqual(receipt['version'], '7.3.3')
        self.assertTrue(receipt['git_only'])
        self.assertTrue(receipt['preserve_version'])
        self.assertFalse(receipt['project_version_after_commit'])
        select.assert_not_called()
        self.assertEqual(self.policy['target_version'], '7.3.2')

    def test_legacy_recovery_refuses_without_proof_and_for_project_scope(self):
        self.current.return_value = {'current_version': '7.3.3'}
        self.assertEqual(version_skill.rule(self.run, policy=self.policy, mandates=['GIT', 'NV'])['mode'],
                         'explicit')
        self.align.return_value = True
        self.assertEqual(version_skill.rule(self.run, policy=self.policy, mandates=['GITF', 'NV'])['mode'],
                         'explicit')

    def test_equal_target_cannot_invent_missing_retention(self):
        with (patch('cab_platform.stage_actions.mandates_for', return_value=['GIT', 'NV']),
              patch.object(version_skill.FinalizationPlan.objects, 'filter') as plan):
            plan.return_value.first.return_value = SimpleNamespace(policy=self.policy)
            with self.assertRaisesRegex(Refused, 'session-version-preservation-stale'):
                version_skill.preserved_version(self.run)


class VersionPreparationReceiptTests(SimpleTestCase):
    def test_receipt_requires_same_intent_and_no_later_preparation(self):
        request = SimpleNamespace(pk=11, data={'request_id': 'prepare', 'fingerprint': 'cas',
                                              'receipt': {'version': '2.7', 'aligned': True,
                                                          'updated_paths': []}})
        with patch.object(version_skill.Event.objects, 'filter') as query:
            events = query.return_value
            events.filter.side_effect = lambda **kwargs: (
                SimpleNamespace(order_by=lambda *args: SimpleNamespace(first=lambda: request))
                if kwargs['kind']=='package-version-prepared' else
                SimpleNamespace(exists=lambda: kwargs.get('data__request_id')=='prepare')
            )
            run = object()
            self.assertTrue(version_skill._aligned_without_version_write(run, '2.7'))
            request.data['receipt']['updated_paths'] = ['pyproject.toml']
            self.assertFalse(version_skill._aligned_without_version_write(run, '2.7'))
            request.data['receipt']['updated_paths'] = []
            events.filter.side_effect = lambda **kwargs: (
                SimpleNamespace(order_by=lambda *args: SimpleNamespace(first=lambda: request))
                if kwargs['kind']=='package-version-prepared' else SimpleNamespace(exists=lambda: True)
            )
            self.assertFalse(version_skill._aligned_without_version_write(run, '2.7'))
