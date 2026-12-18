"""Recette sans effet externe de la reprise d’une release Debian GitHub."""

from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes',
                                   'cab_platform.core'], SECRET_KEY='ccab-release-fixture')
django.setup()

from cab_platform.core import debian_release_recovery as recovery
from cab_platform.core.commands import Refused
from cab_platform.forge_publish_artifacts import release_debian


class ReleaseReconciliationTests(unittest.TestCase):
    def fixture(self):
        return {
            'version': ('COMPLETED', {}),
            'commit': ('COMPLETED', {'commit': 'fixture'}),
            'forge:FORGEJO': ('COMPLETED', {}),
            'forge:GITHUB': ('COMPLETED', {}),
            'build:debian': ('COMPLETED', {}),
            'release:FORGEJO': ('COMPLETED', {}),
            'release:GITHUB': ('UNKNOWN', {
                'executed': True, 'publisher': 'cab',
                'error': 'session-delivery-artifact-publication-unconfirmed',
                'progress': {'kinds': ['debian'], 'steps': [
                    {'key': 'debian-release', 'state': 'FAILED'},
                    {'key': 'debian-retention', 'state': 'PENDING'},
                ]},
            }),
            'verify:FORGEJO': ('PENDING', {}),
            'verify:GITHUB': ('PENDING', {}),
            'verify:package': ('PENDING', {}),
            'retire': ('PENDING', {}),
        }

    def test_only_the_uncertain_release_may_be_reopened(self):
        steps = self.fixture()
        recovery.validate_steps(steps)
        for key in ('commit', 'build:debian', 'release:FORGEJO', 'verify:package'):
            with self.subTest(key=key):
                altered = {**steps, key: ('UNKNOWN', {})}
                with self.assertRaisesRegex(Refused, 'debian-release-recovery-steps-divergent'):
                    recovery.validate_steps(altered)

    def test_an_unrelated_publisher_failure_is_protected(self):
        steps = self.fixture()
        state, old = steps[recovery.KEY]
        steps[recovery.KEY] = (state, {**old, 'error': 'session-delivery-config-changed'})
        with self.assertRaisesRegex(Refused, 'debian-release-recovery-issue-unproven'):
            recovery.validate_steps(steps)

    def test_authenticated_absence_is_generic_and_reads_only(self):
        for root, version in (('https://api.example/repos/owner/alpha', '2.0.1'),
                              ('https://api.example/repos/other/bravo', '7.1.3')):
            with self.subTest(root=root):
                client = Mock()
                client.get.return_value.status_code = 404
                with patch.object(recovery, 'get_json', return_value=([{'tag_name': '1.0.0'}], {})) as read:
                    recovery.require_absence(client, root, version)
                client.get.assert_called_once_with(root + '/releases/tags/' + version)
                read.assert_called_once_with(client, root + '/releases', params={'page': 1, 'per_page': 50})
                client.post.assert_not_called()

    def test_unknown_http_or_an_existing_draft_remains_protected(self):
        client = Mock()
        client.get.return_value.status_code = 403
        with self.assertRaisesRegex(Refused, 'debian-release-recovery-release-unconfirmed'):
            recovery.require_absence(client, 'https://api.example/repos/owner/repo', '2.0.1')
        client.get.return_value.status_code = 404
        with patch.object(recovery, 'get_json', return_value=([{'tag_name': '2.0.1', 'draft': True}], {})):
            with self.assertRaisesRegex(Refused, 'debian-release-recovery-release-present'):
                recovery.require_absence(client, 'https://api.example/repos/owner/repo', '2.0.1')

    def test_known_request_reads_its_receipt_without_starting_another_worker(self):
        data = {'action': recovery.ACTIONS[1], 'project_id': 'fixture-project', 'run_id': 'fixture-run',
                'delivery_id': 12, 'request_id': 'stable-request', 'expected_digest': 'a' * 64,
                'authorization': 'Portée de reprise du reçu attestée.'}
        run = SimpleNamespace(project_id=data['project_id'], run_id=data['run_id'])
        record = SimpleNamespace(data={'fingerprint': recovery.c.digest(data),
                                       'proof': {'delivery_id': data['delivery_id']}})
        with patch.object(recovery, 'admin'), patch.object(recovery.c, 'run_scope', return_value=run), \
                patch.object(recovery, 'git_guard', side_effect=nullcontext), \
                patch.object(recovery.transaction, 'atomic', side_effect=nullcontext), \
                patch.object(recovery.Project.objects, 'select_for_update'), \
                patch.object(recovery.GitDelivery.objects, 'select_related') as rows, \
                patch.object(recovery.Event.objects, 'filter') as events, \
                patch.object(recovery.delivery, '_delivery_view', return_value={'state': 'PENDING'}), \
                patch.object(recovery, 'snapshot') as snapshot, \
                patch.object(recovery.delivery, '_launch_delivery') as launch:
            rows.return_value.filter.return_value.select_for_update.return_value.first.return_value = object()
            events.return_value.first.return_value = record
            answer = recovery.dispatch(object(), data)
            self.assertEqual(answer, recovery.dispatch(object(), data))
            self.assertEqual(answer['receipt']['delivery_id'], 12)
            with self.assertRaisesRegex(Refused, 'debian-release-recovery-request-conflict'):
                recovery.dispatch(object(), {**data, 'expected_digest': 'b' * 64})
        snapshot.assert_not_called()
        launch.assert_not_called()

    def test_divergent_asset_is_never_deleted_in_recovery(self):
        name = 'product_2.0.1_amd64.deb'
        data = b'fixture-package'
        release = {'id': 42, 'tag_name': '2.0.1', 'draft': False,
                   'upload_url': 'https://uploads.github.com/repos/owner/repo/releases/42/assets',
                   'assets': [{'name': name, 'digest': 'sha256:' + '0' * 64, 'state': 'uploaded'}]}
        with TemporaryDirectory() as directory:
            (Path(directory) / name).write_bytes(data)
            package = {'name': name, 'version': '2.0.1', 'size': len(data),
                       'sha256': sha256(data).hexdigest(), 'storage': directory}
            project = Mock(root=directory)
            with patch('cab_platform.forge_publish_artifacts.existing', side_effect=[{'ref': 'fixture'}, release]), \
                    patch('cab_platform.forge_publish_artifacts.remove') as remove, \
                    patch('cab_platform.forge_publish_artifacts.mutate') as mutate:
                with self.assertRaisesRegex(Refused, 'debian-release-recovery-asset-present'):
                    release_debian(project, Mock(), 'https://github.com', 'https://api.github.com/repos/owner/repo',
                                   'GITHUB', True, [package], Mock(), preserve_assets=True)
                remove.assert_not_called()
                mutate.assert_not_called()


if __name__ == '__main__':
    unittest.main()
