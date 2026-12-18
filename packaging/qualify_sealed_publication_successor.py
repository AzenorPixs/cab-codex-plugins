"""Qualification CCAB du reçu de publication sélectionné au scellement."""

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
                                   'cab_platform.core'], SECRET_KEY='ccab-successor-fixture')
django.setup()

from cab_platform.core.commands import digest
from cab_platform.core.run_evidence import identity
from cab_platform.git_workspaces import sealed_publication_matches, verified_publication_successor


class SealedSuccessorTests(unittest.TestCase):
    def fixture(self, project='engineering', receipt_id=41, generation=1, forge='FORGEJO'):
        revision = 'a' * 64
        producer = 'cab-delivery:' + project
        run = SimpleNamespace(project_id=project, run_id='delivery-'+project,
                              change='sample-change', session_id='session-'+project,
                              generation=generation, finalization_evidence=Mock())
        payload = {'kind': 'publication', 'result': 'passed', 'scope': identity(run),
                   'reference': f'cab-delivery-{receipt_id}', 'source_revision': revision,
                   'rule_id': 'package'}
        row = SimpleNamespace(pk=11, digest=digest(payload), payload=payload)
        qualifiers = {'source': 'producer:'+producer,
                      **{'payload__'+key: value for key, value in payload.items() if key != 'rule_id'}}
        run.finalization_evidence.filter.side_effect = lambda **scope: [row] if scope == qualifiers else []
        delivery = SimpleNamespace(project_id=project, project=project, run=run, pk=receipt_id,
                                   commit_oid='b'*40, steps=Mock(), plan={
                                       'source_revision': revision, 'evidence_producer': producer,
                                       'git': {'branch': 'refs/heads/stable'},
                                       'forges': [{'name': forge, 'branch': 'stable'}],
                                   })
        delivery.steps.filter.return_value = [SimpleNamespace(
            key='verify:'+forge, receipt={'verified': True, 'commit': delivery.commit_oid, 'branch': 'stable'})]
        seal = {'source_revision': 'c'*64, 'delivered': True,
                'proofs': [{'id': row.pk, 'digest': row.digest, 'rule_id': payload['rule_id']}]}
        return delivery, seal, row

    def test_differing_revisions_use_the_selected_proof(self):
        delivery, seal, _ = self.fixture()
        original = SimpleNamespace(pk=7, project=delivery.project, commit_oid='e'*40,
                                   plan={'git': {'branch': 'refs/heads/stable'}})
        with patch('cab_platform.session_delivery._git', return_value=SimpleNamespace(returncode=0)), \
             patch('cab_platform.core.run_lifecycle.terminal_proof', return_value={'receipt': seal}), \
             patch('cab_platform.core.models.GitDelivery.objects.filter') as query:
            query.return_value.exclude.return_value.select_related.return_value = [delivery]
            self.assertIs(verified_publication_successor(original, 'refs/heads/stable',
                                                         delivery.commit_oid, {}, {}), delivery)
            delivery.steps.filter.return_value = []
            self.assertIsNone(verified_publication_successor(original, 'refs/heads/stable',
                                                             delivery.commit_oid, {}, {}))

    def test_second_project_and_generation_are_repeatable_under_concurrency(self):
        delivery, seal, _ = self.fixture('documentation', 92, 3, 'GITLAB')
        before = digest(seal)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda value: sealed_publication_matches(delivery, value), [seal, seal]))
        self.assertEqual(results, [True, True])
        self.assertEqual(digest(seal), before)

    def test_unselected_or_tampered_proof_is_rejected(self):
        delivery, seal, row = self.fixture()
        self.assertFalse(sealed_publication_matches(delivery, {**seal, 'proofs': []}))
        self.assertFalse(sealed_publication_matches(delivery, {**seal, 'proofs': [{'id': row.pk}]}))
        row.payload['rule_id'] = 'another-rule'
        self.assertFalse(sealed_publication_matches(delivery, seal))

    def test_foreign_generation_or_receipt_is_rejected(self):
        delivery, seal, _ = self.fixture()
        delivery.run.generation += 1
        self.assertFalse(sealed_publication_matches(delivery, seal))
        delivery.run.generation -= 1
        delivery.pk += 1
        self.assertFalse(sealed_publication_matches(delivery, seal))

    def test_unpublished_run_is_rejected_even_with_evidence(self):
        delivery, seal, _ = self.fixture()
        self.assertFalse(sealed_publication_matches(delivery, {**seal, 'delivered': False}))

    def test_matching_legacy_revisions_still_validate(self):
        delivery, seal, _ = self.fixture()
        seal.update(source_revision=delivery.plan['source_revision'], proofs=[])
        self.assertTrue(sealed_publication_matches(delivery, seal))
        delivery.run.finalization_evidence.filter.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
