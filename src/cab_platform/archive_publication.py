"""Preuves de déplacement OpenSpec pour le candidat de publication."""
from pathlib import Path

from .core import commands as c


def managed_change_files(project, directory):
    from .delivery_scope import publication_report
    from .session_git import _written_fingerprint, test_file

    root = Path(project.root)
    if not directory.exists():
        return {}
    found = {}
    for path in sorted(directory.rglob('*')):
        relative = str(path.relative_to(root))
        if publication_report(relative) or test_file(relative):
            continue
        c.safe_path(root, relative)
        if path.is_file():
            found[str(path.relative_to(directory))] = _written_fingerprint(project, relative)
    return found


def inspect_source(run):
    from .git_workspaces import source_project

    project = source_project(run)
    root = Path(project.root)
    source = 'openspec/changes/' + run.change
    directory = c.safe_path(root, source, exists=False)
    files = managed_change_files(project, directory)
    if not files:
        return {}
    for name in files:
        path = source + '/' + name
        c.require(any(path == base or path.startswith(base + '/') for base in run.mandate['paths']),
                  'archive-publication-source-outside-mandate')
    c.require({'proposal.md', 'tasks.md'} <= files.keys(), 'archive-publication-proofs-required')
    return {'source': source, 'files': files}


def record_moves(run, proof, archive):
    from .core.models import Event, GitSessionIndex
    from .session_git import _written_fingerprint
    from .git_workspaces import source_project

    if not proof:
        return
    project = source_project(run)
    root = Path(project.root)
    source = proof['source']
    c.require(not c.safe_path(root, source, exists=False).exists(),
              'archive-publication-active-source-present')
    directory = c.safe_path(root, archive)
    files = managed_change_files(project, directory)
    def content(values):
        return {name: (value['sha256'], value['mode'], value['size'])
                for name, value in values.items()}

    c.require(content(files) == content(proof['files']),
              'archive-publication-files-divergent')
    index = GitSessionIndex.objects.select_for_update().filter(
        change_id=run.change_record_id, session_id=run.coding_session_id, state__in=('OPEN', 'PENDING'),
    ).first()
    c.require(index is not None, 'archive-publication-index-required')
    identifier = c.digest({'source': source, 'archive': archive, 'files': files})
    if Event.objects.filter(run=run, kind='archive-publication-moves-recorded',
                            data__digest=identifier).exists():
        return
    moved = {archive + '/' + name: fingerprint for name, fingerprint in files.items()}
    for path, fingerprint in moved.items():
        c.require(_written_fingerprint(project, path) == fingerprint,
                  'archive-publication-files-divergent')
    previous = {source + '/' + name for name in files}
    pending = {name: value for name, value in index.origin.get('finished_writes', {}).items()
               if name not in previous}
    tracked = set(index.origin.get('staged_sources', ())) & previous
    if index.base_head:
        from .git_commit_remove import context
        from .session_delivery import _git

        options, env = context(project)
        baseline = _git(project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                        'ls-tree', '-r', '-z', '--name-only', index.base_head, '--', source)
        c.require(baseline.returncode == 0, 'archive-publication-baseline-unavailable')
        tracked.update(previous & set(baseline.stdout.decode('utf-8').split('\0')))
    index.origin = {
        **index.origin, 'archive_publication_moves': moved,
        'finished_writes': {**pending, **dict.fromkeys(tracked), **moved},
    }
    index.save(update_fields=['origin', 'updated'])
    c.event(run, 'archive-publication-moves-recorded',
            {'source': source, 'archive': archive, 'files': moved, 'digest': identifier})


def require_staged(index, names):
    removals = index.origin.get('archive_retirement_removals', ())
    if removals:
        from .git_commit_remove import context
        from .session_delivery import _git

        missing = sorted(set(removals) - set(names))
        c.require(not missing, 'archive-retirement-files-not-staged', details={'paths': missing})
        project = index.initial_run.project
        options, env = context(project)
        env = {**env, 'GIT_INDEX_FILE': index.index_path, 'GIT_LITERAL_PATHSPECS': '1'}
        staged = _git(project, options, env, 'ls-files', '-z', '--', *removals)
        c.require(staged.returncode == 0 and not staged.stdout, 'archive-retirement-removals-divergent')
    moves = index.origin.get('archive_publication_moves', {})
    missing = sorted(set(moves) - set(names))
    if missing:
        missing = unpublished_archive_paths(index, moves, missing)
    c.require(not missing, 'archive-publication-files-not-staged', details={'paths': missing})



def unpublished_archive_paths(index, moves, missing):
    from hashlib import sha256
    from .core.models import GitDelivery
    from .git_commit_remove import context
    from .session_delivery import _git, _head

    receipt = GitDelivery.objects.filter(
        git_index=index, state='PARTIAL', steps__key='commit', steps__state='COMPLETED',
    ).exclude(commit_oid='').select_related('run', 'project').first()
    if not receipt or not receipt.run:
        return missing
    recovery = receipt.run.configuration.get('delivery_recovery', {})
    if recovery.get('phase') != 'editing' or recovery.get('delivery_id') != receipt.pk:
        return missing
    project = receipt.project
    options, env = context(project)
    branch, head = _head(project, options, env)
    if branch != receipt.plan['git']['branch'] or head != receipt.commit_oid:
        return missing

    admitted_tree = receipt.plan['git'].get('full', {}).get('tree')
    if not admitted_tree:
        return missing
    unproven = []
    for path in missing:
        expected = moves[path]
        entry = _git(project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                     'ls-tree', '-z', head, '--', path)
        admitted = _git(project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                        'ls-tree', '-z', admitted_tree, '--', path)
        blob = _git(project, options, env, 'show', head + ':' + path)
        if (entry.returncode or admitted.returncode or not entry.stdout or entry.stdout != admitted.stdout or blob.returncode
                or len(blob.stdout) != expected['size'] or sha256(blob.stdout).hexdigest() != expected['sha256']):
            unproven.append(path)
    return unproven
