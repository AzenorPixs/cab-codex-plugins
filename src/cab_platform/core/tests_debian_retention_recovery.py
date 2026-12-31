"""Qualification de la reprise du différentiel Debian GitHub."""

import unittest
from unittest.mock import Mock, patch

import httpx

from cab_platform import forge_publish_artifacts as artifacts
from cab_platform.core import debian_release_recovery as recovery
from cab_platform.core.commands import Refused


class DebianRetentionRecoveryTests(unittest.TestCase):
    root = 'https://example.test/repos/team/cab'
    current = {'name': 'cab_4.0.4_amd64.deb', 'version': '4.0.4'}

    @staticmethod
    def release(serial):
        tag = f'4.0.{serial}'
        return {'tag_name': tag, 'published_at': f'2023-01-0{serial}T00:00:00Z', 'assets': [
            {'id': serial, 'name': f'cab_{tag}_amd64.deb', 'size': 100, 'state': 'uploaded'},
        ]}

    def test_retention_recovery_requires_an_acquired_release(self):
        receipt = {'executed': True, 'publisher': 'cab', 'error': 'artifact-forge-debian-cleanup-unconfirmed',
                   'progress': {'kinds': ['debian'], 'steps': [
                       {'key': 'debian-release', 'state': 'COMPLETED'},
                       {'key': 'debian-retention', 'state': 'FAILED', 'details': {'publication_confirmed': True}},
                   ]}}
        steps = {recovery.KEY: ('UNKNOWN', receipt), 'verify:package': ('PENDING', {})}
        recovery.validate_steps(steps, retention=True)
        with self.assertRaisesRegex(Refused, 'debian-release-recovery-issue-unproven'):
            recovery.validate_steps(steps)
        receipt['progress']['steps'][0]['state'] = 'FAILED'
        with self.assertRaisesRegex(Refused, 'debian-release-recovery-issue-unproven'):
            recovery.validate_steps(steps, retention=True)

    def test_differential_preserves_protected_assets_and_deletes_only_observed_surplus(self):
        releases = [self.release(i) for i in (4, 3, 2, 1)]
        client, mark = Mock(), Mock()
        targets = {f'{self.root}/releases/assets/{i}': self.release(i)['assets'][0] for i in (1, 2)}

        def unlink(_client, url, callback):
            callback()
            releases[:] = [row for row in releases if row['assets'][0]['id'] != targets[url]['id']]

        with (patch.object(artifacts, 'pages', side_effect=lambda *a, **kw: iter(releases)),
              patch.object(artifacts, 'get_json', side_effect=lambda c, u: (targets[u], {})),
              patch.object(artifacts, 'remove', side_effect=unlink) as remove):
            proof = artifacts.prune_debian(client, self.root, 'GITHUB', [self.current], None, (2, None), preview=True)
            self.assertEqual(set(proof['obsolete']), set(targets))
            remove.assert_not_called()
            actual = artifacts.prune_debian(client, self.root, 'GITHUB', [self.current], mark, (2, None), expected=proof)
            self.assertEqual(actual, proof)
            self.assertEqual([row['tag_name'] for row in releases], ['4.0.4', '4.0.3'])
            self.assertEqual(mark.call_count, 2)

    def test_refuses_contradictory_asset_and_does_not_repeat_an_absent_deletion(self):
        releases = [self.release(4), self.release(3), self.release(1)]
        client, mark = Mock(), Mock()
        root = self.root
        with (patch.object(artifacts, 'pages', side_effect=lambda *a, **kw: iter(releases)),
              patch.object(artifacts, 'get_json') as read,
              patch.object(artifacts, 'remove') as remove):
            expected = artifacts.prune_debian(client, root, 'GITHUB', [self.current], None, (2, None), preview=True)
            read.return_value = ({**self.release(1)['assets'][0], 'name': 'foreign.deb'}, {})
            with self.assertRaisesRegex(Refused, 'debian-retention-recovery-inventory-changed'):
                artifacts.prune_debian(client, root, 'GITHUB', [self.current], mark, (2, None), expected=expected)
            remove.assert_not_called()

            def gone(c, url):
                releases.pop()
                request = httpx.Request('GET', url)
                response = httpx.Response(404, request=request)
                raise httpx.HTTPStatusError('absent', request=request, response=response)

            read.side_effect = gone
            artifacts.prune_debian(client, root, 'GITHUB', [self.current], mark, (2, None), expected=expected)
            remove.assert_not_called()

    def test_fresh_preview_leaves_already_deleted_assets_out_of_the_differential(self):
        releases = [self.release(i) for i in (4, 3, 2)]
        with patch.object(artifacts, 'pages', return_value=iter(releases)):
            proof = artifacts.prune_debian(Mock(), self.root, 'GITHUB', [self.current], None, (2, None), preview=True)
        self.assertEqual(list(proof['obsolete']), [self.root + '/releases/assets/2'])
