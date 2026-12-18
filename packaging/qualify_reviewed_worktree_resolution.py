"""Recette Git isolée d’une résolution explicite pour une réservation expirée."""

from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

fixture = runpy.run_path(str(Path(__file__).with_name('qualify_expired_worktree_reconciliation.py')))

from cab_platform.core.commands import Refused
from cab_platform.session_git import _written_fingerprint
from cab_platform.stage_reservations import expired_worktree_merge, read_expired_worktree_resolutions


class ReviewedResolutionTests(fixture['ExpiredWorktreeMergeTests']):
    def reviewed(self, resolutions):
        workspace = {'state': 'PREPARED', 'target': 'refs/heads/main',
                     'branch': 'cab/change/fixture', 'base': self.base}
        observed = {self.path: {'file': _written_fingerprint(self.source, self.path)}}
        with patch('cab_platform.git_workspaces.view', return_value=workspace):
            return expired_worktree_merge(self.run, self.index, self.source, {}, self.env,
                                          workspace['target'], self.head, observed, {self.path},
                                          resolutions=resolutions)

    def test_explicit_resolution_is_recovered_from_same_blob_without_moving_sources(self):
        lines = list(self.base_lines)
        lines[2] = 'contribution du RUN privé\n'
        self.write(self.private, lines)
        before = (self.private / self.path).read_bytes()
        combined = list(self.base_lines)
        combined[2:3] = ['publication de l’équipe amont\n', 'contribution du RUN privé\n']
        content = ''.join(combined)
        proof = self.reviewed({self.path: content})
        with patch('cab_platform.git_commit_remove.context', return_value=({}, self.env)):
            restored = read_expired_worktree_resolutions(self.run, proof['resolution_blobs'])
        self.assertEqual(restored, {self.path: content})
        self.assertEqual(self.reviewed(restored), proof)
        self.assertEqual((self.private / self.path).read_bytes(), before)
        self.assertEqual(self.git(self.private, 'rev-parse', 'HEAD'), self.base)

    def test_resolution_for_another_path_is_protected(self):
        with self.assertRaisesRegex(Refused, 'stage-write-recovery-resolution-outside-framing'):
            self.reviewed({'foreign.txt': 'contenu étranger\n'})

    def test_missing_blob_is_protected(self):
        with patch('cab_platform.git_commit_remove.context', return_value=({}, self.env)):
            with self.assertRaisesRegex(Refused, 'stage-write-recovery-resolution-unavailable'):
                read_expired_worktree_resolutions(self.run, {self.path: 'a' * 40})


if __name__ == '__main__':
    unittest.main()
