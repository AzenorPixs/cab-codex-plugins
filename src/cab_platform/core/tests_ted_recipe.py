"""Garde et preuve de clôture d'une recette TED privée."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import ted_concurrent, ted_host, ted_recipe
from cab_platform.core import commands, run_evidence
from cab_platform.finalization_contract import ContractError, TED_RECIPE, validate
from cab_platform.statistics_documents import sha


class TedRecipeTests(unittest.TestCase):
    def setUp(self):
        self.plan = SimpleNamespace(digest='policy', policy={'checks': [{'id': 'browser'}]})
        self.run = SimpleNamespace(configuration={ted_recipe.PROFILE: True}, generation=1,
                                   finalization_plan=self.plan)
        self.record = {'concurrent': True, 'candidate_only': True}

    def test_policy_requires_direct_local_verification_and_automatic_archive(self):
        policy = {'nature': TED_RECIPE, 'checks': [{'id': 'browser', 'argv': ['/usr/bin/true'],
                                                  'criteria': ['Interface']}]}
        self.assertTrue(validate(policy, ['Interface'], 'direct')['archive_on_close'])
        with self.assertRaisesRegex(ContractError, 'ted-recipe-policy-invalid'):
            validate(policy, ['Interface'], 'piloted')
        with self.assertRaisesRegex(ContractError, 'ted-recipe-policy-invalid'):
            validate({**policy, 'requirements': [{'id': 'git', 'kind': 'publication',
                      'producer': 'forge', 'criteria': ['Interface']}]}, ['Interface'], 'direct')

    def test_only_a_receipt_for_the_same_private_candidate_qualifies(self):
        receipt = {'execution_environment': 'ted-candidate', 'ted_environment': 'candidate', 'exit_code': 0}
        op = SimpleNamespace(request={'ted_candidate': True, 'ted_environment': 'candidate'},
                             receipt=receipt, receipt_digest=commands.digest(receipt))
        with (patch.object(run_evidence, 'qualified_operations', return_value={'browser': 42}),
              patch.object(ted_recipe.Operation.objects, 'filter') as rows):
            rows.return_value.in_bulk.return_value = {42: op}
            self.assertEqual(ted_recipe.passing_operations(self.run, self.plan, 'candidate'), {
                'browser': {'operation': 42, 'receipt_digest': op.receipt_digest},
            })
            with self.assertRaisesRegex(commands.Refused, 'ted-recipe-test-target-divergent'):
                ted_recipe.passing_operations(self.run, self.plan, 'new-candidate')
            op.request['ted_candidate'] = False
            with self.assertRaisesRegex(commands.Refused, 'ted-recipe-test-target-divergent'):
                ted_recipe.passing_operations(self.run, self.plan, 'candidate')

    def test_seal_remains_verifiable_after_private_workshop_removal(self):
        evidence = {'browser': {'operation': 42, 'receipt_digest': 'operation'}}
        with (patch.object(commands, 'no_pending', return_value=True),
              patch.object(commands, 'revision', return_value='source') as revision,
              patch.object(commands, 'event') as audit,
              patch.object(ted_host, 'state', return_value=self.record),
              patch.object(ted_concurrent, 'prepared_revision', return_value='candidate') as prepared,
              patch.object(ted_recipe, 'passing_operations', return_value=evidence),
              patch.object(ted_recipe, 'sealed', return_value=None) as sealed):
            proof = ted_recipe.seal(self.run)
            audit.assert_called_once_with(self.run, ted_recipe.SEALED, proof)
            sealed.return_value = SimpleNamespace(pk=11, data=proof)
            prepared.side_effect = AssertionError('The private workspace was removed')
            self.assertEqual(ted_recipe.verified_seal(self.run), {'event': 11, 'sha256': commands.digest(proof)})
            revision.return_value = 'changed'
            with self.assertRaisesRegex(commands.Refused, 'ted-recipe-proof-divergent'):
                ted_recipe.verified_seal(self.run)

    def test_uncertain_operation_prevents_sealing(self):
        with patch.object(commands, 'no_pending', return_value=False):
            with self.assertRaisesRegex(commands.Refused, 'ted-recipe-effects-protected'):
                ted_recipe.seal(self.run)

    def test_recipe_rejects_the_active_build_action(self):
        actor = SimpleNamespace(pk=11)
        self.run.actor_id = actor.pk
        self.run.mandate = {}
        self.run.project_id = 'project'
        self.run.run_id = 'recipe'
        with (patch.object(commands, 'run_scope', return_value=self.run),
              patch.object(ted_host, 'selected', return_value=True),
              patch.object(ted_host, 'state', return_value=self.record),
              patch.object(ted_host, 'build_web_active') as build):
            with self.assertRaisesRegex(commands.Refused, 'ted-recipe-action-protected'):
                ted_host._command(actor, self.run, 'build', {})
            build.assert_not_called()

    def test_regular_ted_run_still_requires_an_active_report(self):
        self.run.configuration = {}
        with (patch.object(ted_host, 'selected', return_value=True),
              patch.object(ted_host, 'state', return_value={**self.record, 'state': 'ACTIVE'})):
            with self.assertRaisesRegex(commands.Refused, 'ted-report-required'):
                ted_host.require_report(self.run)

    def test_archive_requires_the_sealed_report_bytes(self):
        from cab_platform import canonical_statistics

        self.run.project = SimpleNamespace(root=self.enterContext(TemporaryDirectory()))
        relative = 'statistics/runs/test/STATISTICS.md'
        path = Path(self.run.project.root) / relative
        path.parent.mkdir(parents=True)
        path.write_bytes(b'CAB recipe report\n')
        seal = SimpleNamespace(pk=9, data={'candidate': 'protected'})
        receipt = {'private_ted_recipe': {'event': 9, 'sha256': commands.digest(seal.data)},
                   'report': relative, 'sha256': sha(path.read_bytes()), 'delivered': False}
        with (patch.object(canonical_statistics, 'directory', return_value='statistics/runs/test'),
              patch.object(ted_recipe, 'sealed', return_value=seal)):
            ted_recipe.verify_archive(self.run, receipt)
            path.write_bytes(b'Altered report\n')
            with self.assertRaisesRegex(commands.Refused, 'closure-report-stale'):
                ted_recipe.verify_archive(self.run, receipt)
