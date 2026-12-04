"""Reconnaissance des sorties de test par leur seul nom."""

from pathlib import PurePosixPath


HISTORICAL_TEST_ROOTS = frozenset({'.cab-cleanup-worktree', '.scm-web-stats-work'})


def test_artifact_path(path):
    parts = {part.casefold() for part in PurePosixPath(path).parts}
    if parts & (HISTORICAL_TEST_ROOTS | {'.cab-tests'}):
        return True
    if any(part.startswith(('cab-monitor-browser-', 'cab-project-deletion-browser-',
                            'two-uid-inputs-', 'cab-controller-command-test-',
                            'cab-controller-race-test-', 'cab-controller-reminder-',
                            'cab-controller-scope-test-', 'cab-controller-test-'))
           for part in parts):
        return True
    profiles = {'chromium', 'chrome', 'firefox', 'chrome-profile', 'chromium-profile', 'user-data-dir'}
    data = {'cookies', 'history', 'login data', 'local storage', 'local state',
            'storage', 'cache', 'places.sqlite', 'logins.json'}
    return bool(parts & profiles and parts & data)
