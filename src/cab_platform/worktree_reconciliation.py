"""Fusion protégée des écritures de worktree avant qualification."""

from contextlib import contextmanager
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path

from .core import commands as c
from .session_delivery import _git, _gitdir, _head, _temp_index

MAX_FILE = 2 * 1024 * 1024
REGULAR_MODES = ('100644', '100755')


def _checked(project, options, env, *args, data=None):
    value = _git(project, options, env, *args, data=data)
    c.require(value.returncode == 0, 'git-worktree-reconciliation-io-failed')
    return value.stdout


def _paths(project, options, env, *revisions):
    raw = _checked(project, options, env, 'diff', '--name-only', '--no-renames',
                   '--no-ext-diff', '--no-textconv', '-z', *revisions, '--')
    return set(raw.decode('utf-8', 'strict').split('\0')) - {''}


def _oid(project, options, env, *args, data=None):
    from .git_commit_remove import OID
    raw = _checked(project, options, env, *args, data=data).decode('ascii', 'strict').strip()
    c.require(OID.fullmatch(raw) is not None, 'git-worktree-reconciliation-object-invalid')
    return raw


@contextmanager
def _index(project, options, env, revision):
    path = Path(_temp_index(_gitdir(project, options, env), project))
    path.unlink()
    isolated = {**env, 'GIT_INDEX_FILE': str(path)}
    try:
        _checked(project, options, isolated, 'read-tree', revision)
        yield isolated
    finally:
        path.unlink(missing_ok=True)


def _put(project, options, env, path, mode, oid):
    _checked(project, options, env, 'update-index', '--add', '--cacheinfo',
             mode + ',' + oid + ',' + path)


def _text(raw):
    c.require(len(raw) <= MAX_FILE and b'\0' not in raw, 'git-worktree-reconciliation-text-required')
    try:
        return raw.decode('utf-8', 'strict')
    except UnicodeError as error:
        raise c.Refused('git-worktree-reconciliation-text-required') from error


def _blob(project, options, env, oid):
    size = _checked(project, options, env, 'cat-file', '-s', oid)
    c.require(int(size) <= MAX_FILE, 'git-worktree-reconciliation-text-required')
    return _checked(project, options, env, 'cat-file', 'blob', oid)


def _candidate(project, options, env, previous, head, path, recorded):
    from .delivery_recovery import entry
    from .session_git import _git_content, _written_fingerprint
    from .statistics_documents import read_source

    root = Path(project.root)
    location = c.safe_path(root, path, exists=False)
    before = _written_fingerprint(project, path)
    initial = entry(project, options, env, previous, path)
    target = entry(project, options, env, head, path)
    c.require(before is not None and _git_content(before) == _git_content(recorded.get(path)),
              'git-worktree-reconciliation-write-unproven')
    mode = '100755' if before['mode'] & 0o111 else '100644'
    c.require(initial and target and mode in REGULAR_MODES
              and initial['mode'] == target['mode'] == mode, 'git-worktree-reconciliation-mode-conflict')
    local, _ = read_source(root, location, MAX_FILE)
    c.require(sha256(local).hexdigest() == before['sha256'], 'git-worktree-reconciliation-source-changed')
    ours = _oid(project, options, env, 'hash-object', '-w', '--stdin', data=local)
    if ours in (target['oid'], initial['oid']):
        return before, mode, ours, target['oid'], None
    outcome = _git(project, options, env, 'merge-file', '--object-id', ours, initial['oid'], target['oid'])
    if outcome.returncode == 0:
        merged = outcome.stdout.decode('ascii', 'strict').strip()
        from .git_commit_remove import OID
        c.require(OID.fullmatch(merged) is not None, 'git-worktree-reconciliation-object-invalid')
        return before, mode, ours, merged, None
    context = {
        'base': _text(_blob(project, options, env, initial['oid'])),
        'target': _text(_blob(project, options, env, target['oid'])),
        'local': _text(local),
    }
    return before, mode, ours, None, context


def reconciled_index_entries(staged, names, resolutions):
    c.require(set(resolutions) <= names and set(staged) <= names,
              'git-worktree-reconciliation-index-scope-divergent')
    return {path: resolutions.get(path, staged.get(path)) for path in sorted(names)}


@contextmanager
def checkout(project, shared, options, env, target, previous, head, branch, recorded,
             *, preview=False, resolutions=None, expected_digest=None):
    """Prépare une fusion dans des index distincts et vérifie avant la bascule."""
    from .git_workspaces import materialization_options
    from .session_git import _written_fingerprint

    overlaps = sorted(_paths(project, options, env, previous, head)
                      & _paths(project, options, env, previous))
    details = {'previous': previous, 'target': head, 'paths': overlaps}
    c.require(len(overlaps) <= 128, 'git-worktree-content-conflict', details=details)
    c.require(_git(project, options, env, 'diff', '--cached', '--quiet', previous, '--').returncode == 0,
              'git-worktree-reconciliation-index-dirty')
    resolutions = {} if resolutions is None else resolutions
    c.require(isinstance(resolutions, dict) and set(resolutions) <= set(overlaps)
              and all(isinstance(value, str) for value in resolutions.values()),
              'git-worktree-reconciliation-resolutions-invalid', 400)
    initial = {}
    conflicts = {}
    diffs = {}
    entries = {}
    with _index(project, options, env, previous) as before_env, _index(project, options, env, head) as after_env:
        for path in overlaps:
            try:
                before, mode, ours, merged, conflict = _candidate(
                    project, options, env, previous, head, path, recorded)
            except (c.Refused, OSError, ValueError) as error:
                conflicts[path] = {'reason': getattr(error, 'code', 'git-worktree-reconciliation-file-unavailable')}
                continue
            initial[path] = before
            if conflict is not None:
                if path not in resolutions:
                    conflicts[path] = conflict if preview else {'reason': 'git-worktree-reconciliation-conflict'}
                    continue
                planned = resolutions[path]
                raw = planned.encode('utf-8')
                _text(raw)
                merged = _oid(project, options, env, 'hash-object', '-w', '--stdin', data=raw)
                diffs[path] = {
                    'local': ''.join(unified_diff(conflict['local'].splitlines(keepends=True),
                                                 planned.splitlines(keepends=True),
                                                 fromfile=path, tofile=path)),
                    'target': ''.join(unified_diff(conflict['target'].splitlines(keepends=True),
                                                  planned.splitlines(keepends=True),
                                                  fromfile=path, tofile=path)),
                }
            else:
                c.require(path not in resolutions, 'git-worktree-reconciliation-resolution-unnecessary')
            _put(project, options, before_env, path, mode, ours)
            _put(project, options, after_env, path, mode, merged)
            entries[path] = (mode, merged)

        if conflicts:
            if preview:
                yield {'state': 'CONFLICT', **details, 'conflicts': conflicts}
                return
            raise c.Refused('git-worktree-content-conflict', details={**details, 'conflicts': sorted(conflicts)})
        before_tree = _oid(project, options, before_env, 'write-tree')
        after_tree = _oid(project, options, after_env, 'write-tree')
        proof = {**details, 'preimages': {path: (item['sha256'], item['mode'] & 0o111)
                                         for path, item in initial.items()},
                 'before_tree': before_tree, 'after_tree': after_tree}
        digest = c.digest(proof)
        if preview:
            yield {'state': 'READY', **details, 'digest': digest, 'diffs': diffs, 'entries': entries}
            return
        c.require((expected_digest is None and not resolutions) or expected_digest == digest,
                  'git-worktree-reconciliation-preview-stale')
        c.require(_head(shared, options, env) == (target, head)
                  and _head(project, options, env) == (branch, previous)
                  and all(_written_fingerprint(project, path) == fingerprint for path, fingerprint in initial.items()),
                  'git-worktree-reconciliation-preview-stale')
        _checked(project, options, before_env, 'update-index', '-q', '--refresh')
        checkout_options = materialization_options(project, project.root, options)
        _checked(project, checkout_options, before_env, 'read-tree', '-m', '-u', before_tree, after_tree)
        try:
            _checked(project, options, env, 'read-tree', head)
            yield {'before': initial, 'after': {path: _written_fingerprint(project, path) for path in initial}}
        except (c.Refused, OSError):
            _checked(project, options, before_env, 'update-index', '-q', '--refresh')
            _checked(project, checkout_options, before_env, 'read-tree', '-m', '-u', after_tree, before_tree)
            _checked(project, options, env, 'read-tree', previous)
            raise
