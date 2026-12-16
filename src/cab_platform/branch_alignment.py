"""Convergence Git vérifiée des copies de session gérées par CAB."""
import os
import re
import subprocess
from pathlib import Path

from django.db import transaction

from .core import commands as c
from .core.models import Event, GitDelivery, Project, Run
from .git_commit_remove import context
from .preexisting_git import git_guard

EVENT = 'git-branch-alignment'
SESSION_REF = re.compile(r'refs/heads/cab/change/[a-f0-9]{32}')


def local_heads(project, options, env):
    command = ['/usr/bin/git', '-C', project.root, 'for-each-ref',
               '--format=%(refname)%00%(objectname)%00%(worktreepath)', 'refs/heads']
    try:
        result = subprocess.run(command, cwd='/', env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=15, **options)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise c.Refused('git-alignment-references-unavailable') from error
    c.require(result.returncode == 0 and not result.stderr,
              'git-alignment-references-unavailable')
    return {
        name: (revision, checkout)
        for name, revision, checkout in
        (line.decode('utf-8', 'strict').split('\0') for line in result.stdout.splitlines())
    }


def _integrated(project, options, env, revision, target):
    from .session_delivery import _git

    result = _git(project, options, env, 'merge-base', '--is-ancestor', revision, target)
    c.require(result.returncode in (0, 1), 'git-alignment-ancestry-unavailable')
    return result.returncode == 0


def _workspace(run):
    from .git_workspaces import KEY

    return run.configuration.get(KEY, {})


def _shared_workspace(run, branch):
    return Run.objects.filter(project=run.project,
                              configuration__git_worktree__branch=branch).exclude(
        pk=run.pk).exclude(state__in=('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START')).exists()


def integrated_report_paths(delivery, revision, options, env):
    """Identifie les rapports ajoutés depuis l’index commun au commit attesté."""
    from .core.models import GitSessionEffect
    from .reports_git import report_path
    from .session_delivery import _git

    snapshot = delivery.plan['git'].get('publication_reports', {}).get('snapshot') or {}
    paths = snapshot.get('paths', [])
    if not paths or snapshot.get('head') != revision:
        return []
    effect = GitSessionEffect.objects.filter(
        run_id=delivery.run_id, git_index_id=delivery.git_index_id,
        request_id=f'delivery-{delivery.pk}-commit', state='COMPLETED',
    ).first()
    c.require(effect is not None and effect.receipt.get('commit') == delivery.commit_oid
              and set(effect.receipt.get('system_paths', ())) == set(paths)
              and all(report_path(path) for path in paths), 'git-alignment-reports-unproven')
    from .git_workspaces import _tree_entries

    committed = _tree_entries(delivery.project, options, env, delivery.commit_oid, paths)
    expected = _tree_entries(delivery.project, options, env, snapshot['tree'], paths)
    c.require(committed == expected, 'git-alignment-reports-unproven')
    return paths


def imported_preimages(delivery, revision, options, env):
    """Retient les importations dues à une projection précédente et attestée."""
    import hashlib

    from .core.models import GitDelivery
    from .git_workspaces import _tree_entries, source_project
    from .session_delivery import _git
    from .session_git import _written_fingerprint

    workspace = _workspace(delivery.run)
    initial = workspace.get('initial_files', {})
    if not initial or revision != workspace.get('base'):
        return {}
    previous = GitDelivery.objects.filter(
        project=delivery.project, commit_oid=revision, state='COMPLETED',
        plan__workspace_projection__state='SYNCHRONIZED',
    ).exclude(pk=delivery.pk).order_by('-pk').first()
    if previous is None:
        return {}
    projection = previous.plan['workspace_projection']
    parent = _git(delivery.project, options, env, 'rev-parse', '--verify', revision + '^')
    if parent.returncode or projection.get('parent') != parent.stdout.decode('ascii').strip():
        return {}
    forges = {target['name'] for target in previous.plan.get('forges', ())}
    verified = {step.key.removeprefix('verify:') for step in previous.steps.all()
                if step.state == 'COMPLETED' and step.receipt.get('verified')}
    if not forges or not forges <= verified:
        return {}
    paths = sorted(set(initial) & set(projection.get('paths', ())))
    source = source_project(delivery.run)
    old, base, integrated = (
        _tree_entries(delivery.project, options, env, ref, paths)
        for ref in (projection['parent'], revision, delivery.commit_oid)
    )
    safe = {}
    for path in paths:
        entry = old.get(path)
        captured = initial[path]
        observed = _written_fingerprint(source, path)
        if not entry or entry == base.get(path) or base.get(path) != integrated.get(path) or not observed:
            continue
        blob = _git(delivery.project, options, env, 'cat-file', 'blob', entry[1])
        if (blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == captured['sha256']
                and observed['sha256'] == captured['sha256']
                and bool(observed['mode'] & 0o100) == bool(captured['mode'] & 0o100)
                and bool(observed['mode'] & 0o100) == (entry[0] == '100755')):
            safe[path] = entry
    return safe


def _clean_checkout(run, checkout, options, env, revision, integrated, *, delivery=None):
    from .git_workspaces import source_project
    from .session_delivery import _git, _gitdir, _head, _temp_index

    source = source_project(run)
    c.require(source.root == checkout and _head(source, options, env) ==
              ('refs/heads/' + _workspace(run)['branch'], revision),
              'git-alignment-worktree-identity-changed')
    status = _git(source, options, env, 'status', '--porcelain', '-z',
                  '--untracked-files=all', '--ignored')
    c.require(status.returncode == 0, 'git-alignment-worktree-status-unavailable')
    if not status.stdout:
        return
    c.require(integrated is not None, 'git-alignment-worktree-local-content')
    staged = _git(source, options, env, 'diff', '--cached', '--quiet', revision, '--')
    recorded = _git(source, options, env, 'diff', '--cached', '--quiet', integrated, '--')
    c.require(0 in (staged.returncode, recorded.returncode),
              'git-alignment-worktree-index-protected')
    temporary = Path(_temp_index(str(_gitdir(source, options, env)), run.project))
    temporary.unlink()
    isolated = {**env, 'GIT_INDEX_FILE': str(temporary)}
    try:
        index = _git(source, options, isolated, 'read-tree', integrated)
        c.require(index.returncode == 0, 'git-alignment-commit-unavailable')
        comparison = _git(source, options, isolated, 'diff', '--quiet', '--no-ext-diff', '--')
        extra = _git(source, options, isolated, 'ls-files', '--others', '-z')
        if comparison.returncode == 1 and extra.returncode == 0 and not extra.stdout and delivery:
            local = _git(source, options, isolated, 'diff', '--name-only', '-z', '--no-ext-diff', '--')
            c.require(local.returncode == 0, 'git-alignment-worktree-status-unavailable')
            paths = [os.fsdecode(path) for path in local.stdout.split(b'\0') if path]
            allowed = integrated_report_paths(delivery, revision, options, env)
            imported = {} if set(paths) <= set(allowed) else imported_preimages(delivery, revision, options, env)
            c.require(paths and set(paths) <= set(allowed) | imported.keys(), 'git-alignment-worktree-local-content')
            from .git_workspaces import _tree_entries
            from .delivery_scope import write_entries

            prior = _tree_entries(source, options, env, revision, paths)
            write_entries(_git, source, options, isolated,
                          {path: imported.get(path, prior.get(path)) for path in paths}, len(revision))
            c.require(_git(source, options, isolated, 'diff', '--quiet', '--no-ext-diff', '--').returncode == 0
                      and not _git(source, options, isolated, 'ls-files', '--others', '-z').stdout,
                      'git-alignment-worktree-local-content')
            tree = _git(source, options, isolated, 'write-tree')
            c.require(tree.returncode == 0, 'git-alignment-commit-unavailable')
            updated = _git(source, options, isolated, 'read-tree', '-m', '-u',
                           tree.stdout.decode('ascii').strip(), integrated)
            c.require(updated.returncode == 0
                      and _git(source, options, isolated, 'diff', '--quiet', '--no-ext-diff', '--').returncode == 0,
                      'git-alignment-worktree-reports-unconfirmed')
        else:
            c.require(comparison.returncode == extra.returncode == 0 and not extra.stdout,
                      'git-alignment-worktree-local-content')
        c.require(_head(source, options, env) ==
                  ('refs/heads/' + _workspace(run)['branch'], revision),
                  'git-alignment-worktree-identity-changed')
        reset = _git(source, options, env, 'read-tree', integrated)
        c.require(reset.returncode == 0, 'git-alignment-worktree-index-unconfirmed')
        ref = 'refs/heads/' + _workspace(run)['branch']
        moved = _git(source, options, env, 'update-ref', ref, integrated, revision)
        c.require(moved.returncode == 0, 'git-alignment-worktree-reset-unconfirmed')
    finally:
        temporary.unlink(missing_ok=True)
        Path(str(temporary) + '.lock').unlink(missing_ok=True)


def retire_workspace(run, target, *, integrated=None, intent=None, delivery=None):
    """S’exécute sous le verrou Git. Chaque retrait est confirmé par relecture."""
    from .git_workspaces import KEY
    from .session_delivery import _git

    project = run.project
    options, env = context(project)
    env = {**env, 'GIT_OPTIONAL_LOCKS': '0'}
    workspace = _workspace(run)
    branch = workspace.get('branch', '')
    ref = 'refs/heads/' + branch
    root = workspace.get('root')
    c.require(SESSION_REF.fullmatch(ref) and workspace.get('target') == target
              and workspace.get('state') != 'TRANSFERRED' and root,
              'git-alignment-worktree-authority-unproven')
    c.require(not _shared_workspace(run, branch), 'git-alignment-worktree-in-use')
    heads = local_heads(project, options, env)
    c.require(target in heads, 'git-alignment-primary-unavailable')
    if integrated:
        c.require(_integrated(project, options, env, integrated, heads[target][0]),
                  'git-alignment-delivery-commit-not-integrated')
    if ref in heads:
        revision, checkout = heads[ref]
        c.require(_integrated(project, options, env, revision, heads[target][0]),
                  'git-alignment-branch-not-integrated')
        if checkout:
            c.require(checkout == root, 'git-alignment-worktree-identity-changed')
            _clean_checkout(run, checkout, options, env, revision, integrated, delivery=delivery)
            revision = local_heads(project, options, env)[ref][0]
            removed = _git(project, options, env, 'worktree', 'remove', '--', root)
            c.require(removed.returncode == 0, 'git-worktree-remove-refused')
        c.require(not os.path.lexists(root), 'git-alignment-worktree-path-remains')
        current = local_heads(project, options, env)
        c.require(current.get(ref) == (revision, '') and target in current and
                  _integrated(project, options, env, revision, current[target][0]),
                  'git-alignment-branch-changed')
        deleted = _git(project, options, env, 'update-ref', '-d', ref, revision)
        c.require(deleted.returncode == 0, 'git-alignment-branch-removal-unconfirmed')
    c.require(ref not in local_heads(project, options, env) and not os.path.lexists(root),
              'git-alignment-retirement-unconfirmed')
    registered = _git(project, options, env, 'worktree', 'list', '--porcelain', '-z')
    c.require(registered.returncode == 0 and
              os.fsencode('worktree ' + root) not in registered.stdout.split(b'\0'),
              'git-alignment-worktree-registration-remains')
    run.refresh_from_db(fields=['configuration'])
    run.configuration = {**run.configuration, KEY: {
        **workspace, 'state': 'RETIRED', 'commit': integrated, 'retirement': intent,
    }}
    run.save(update_fields=['configuration', 'updated'])
    return {'state': 'COMPLETED', 'branch': branch, 'worktree': root, 'commit': integrated}


def _archived(run):
    from .core.run_lifecycle import archive_state

    try:
        archive_state(run)
    except (c.Refused, OSError, UnicodeError):
        return False
    return True


def _event(project, request_id, state, steps, result=None):
    return Event.objects.create(project=project, kind=EVENT, data={
        'request_id': request_id, 'state': state, 'steps': steps, 'branch_count': result,
    }).data


def _row(label, state, **detail):
    return {'label': label, 'state': state, **detail}


def _fast_forward(run, project, options, env, target, previous, revision):
    from .session_delivery import _git, _head

    c.require(GitDelivery.objects.filter(run=run, commit_oid=revision, state='COMPLETED',
                                         steps__key='commit', steps__state='COMPLETED').exists(),
              'git-alignment-qualification-unproven')
    c.require(not Run.objects.filter(project=project).exclude(
        state__in=('CLOSED', 'BLOCKED', 'CANCELLED_BEFORE_START')).exists(),
        'git-alignment-project-in-use')
    c.require(_integrated(project, options, env, previous, revision),
              'git-alignment-fast-forward-unavailable')
    c.require(_head(project, options, env) == (target, previous), 'git-alignment-primary-not-checked-out')
    status = _git(project, options, env, 'status', '--porcelain', '-z', '--untracked-files=all')
    c.require(status.returncode == 0 and not status.stdout, 'git-alignment-primary-local-content')
    result = _git(project, options, env, '-c', 'core.hooksPath=/dev/null', 'merge',
                  '--ff-only', '--no-overwrite-ignore', '--', revision)
    c.require(result.returncode == 0 and _head(project, options, env) == (target, revision),
              'git-alignment-merge-unconfirmed')


def status(project, request_id):
    c.identifier(request_id)
    row = Event.objects.filter(project=project, kind=EVENT,
                               data__request_id=request_id).order_by('-pk').first()
    return row.data if row else {'request_id': request_id, 'state': 'PENDING', 'steps': []}


def align(project, request_id):
    """Aligne uniquement les RUN attestés et consigne chaque étape."""
    c.identifier(request_id)
    with git_guard():
        prior = status(project, request_id)
        if prior['state'] != 'PENDING':
            return prior
        steps = []
        label = 'Inventorier'
        _event(project, request_id, 'RUNNING', steps)
        try:
            values = project.public_metadata.get('values', {})
            target = 'refs/heads/' + values.get('LOCAL_DEFAULT_BRANCH', '')
            options, env = context(project)
            env = {**env, 'GIT_OPTIONAL_LOCKS': '0'}
            heads = local_heads(project, options, env)
            c.require(target in heads, 'git-alignment-primary-unavailable')
            candidates = Run.objects.filter(project=project, state='CLOSED',
                                            configuration__has_key='git_worktree').select_related(
                                                'change_record', 'project', 'actor').order_by('-pk')
            owners = {}
            for run in candidates:
                workspace = _workspace(run)
                if workspace.get('state') != 'TRANSFERRED':
                    owners.setdefault('refs/heads/' + workspace['branch'], run)
            steps.append(_row(label, 'COMPLETED', branch_count=len(heads)))
            _event(project, request_id, 'RUNNING', steps)
            for ref in sorted(heads.keys() - {target}):
                branch = ref.removeprefix('refs/heads/')
                label = 'Qualifier'
                with transaction.atomic():
                    run = owners.get(ref)
                    if run is None:
                        reason = 'git-alignment-session-not-eligible'
                    elif _shared_workspace(run, branch):
                        reason = 'git-alignment-worktree-in-use'
                    elif not _archived(run):
                        reason = 'git-alignment-archive-unverified'
                    elif not c.no_pending(run):
                        reason = 'git-alignment-session-pending'
                    else:
                        reason = None
                    if reason is not None:
                        steps.append(_row(label, 'WARNING', branch=branch, reason=reason))
                        _event(project, request_id, 'RUNNING', steps)
                        continue
                    steps.append(_row(label, 'COMPLETED', branch=branch))
                    try:
                        label = 'Intégrer'
                        current = local_heads(project, options, env)
                        revision = current[ref][0]
                        if not _integrated(project, options, env, revision, current[target][0]):
                            _fast_forward(run, project, options, env, target, current[target][0], revision)
                        steps.append(_row(label, 'COMPLETED', branch=branch, commit=revision))
                        label = 'Nettoyer'
                        verified = GitDelivery.objects.filter(run=run, state='COMPLETED',
                                                              commit_oid__gt='').order_by('-pk').first()
                        proof = verified.commit_oid if verified and _integrated(
                            project, options, env, verified.commit_oid, local_heads(project, options, env)[target][0]
                        ) else None
                        receipt = retire_workspace(run, target, integrated=proof, intent=request_id)
                        steps.append(_row(label, 'COMPLETED', branch=branch, worktree=receipt['worktree']))
                    except c.Refused as error:
                        protected = ('protected', 'local-content', 'in-use', 'unproven', 'fast-forward')
                        steps.append(_row(label, 'WARNING' if any(word in error.code for word in protected)
                                          else 'FAILED', branch=branch, reason=error.code))
                        if error.code.endswith('unconfirmed'):
                            break
                _event(project, request_id, 'RUNNING', steps)
            label = 'Vérifier'
            count = len(local_heads(project, options, env))
            steps.append(_row(label, 'COMPLETED' if count == 1 else 'WARNING',
                              branch_count=count,
                              **({'reason': 'git-alignment-branches-remain'} if count != 1 else {})))
        except (c.Refused, OSError, UnicodeError) as error:
            steps.append(_row(label, 'FAILED', reason=getattr(error, 'code', type(error).__name__)))
            return _event(project, request_id, 'FAILED', steps)
        result = next((state for state in ('FAILED', 'WARNING')
                       if any(step['state'] == state for step in steps)), 'COMPLETED')
        return _event(project, request_id, result, steps, count)


def _record_cleanup(delivery, state, receipt):
    from .stage_substeps import phase

    run = delivery.run
    reference = 'worktree-cleanup-' + str(delivery.pk)
    phase(run, 'cleanup', reference, state, receipt)
    if state == 'RUNNING':
        stage, name = 10, 'CLEANUP'
    elif state == 'COMPLETED':
        stage, name = 11, 'PUBLICATION'
    else:
        return
    if (run.stage, run.phase) != (stage, name):
        run.stage, run.phase = stage, name
        run.save(update_fields=['stage', 'phase', 'updated'])
        c.event(run, 'run-progress', {
            'stage': stage, 'phase': name, 'delivery_id': delivery.pk, 'receipt': receipt,
        })
        c.projection(run, refresh_stage_progress=True)


def complete_publication_cleanup(delivery_id, commit, *, retention=None):
    """Retire le worktree ou atteste sa conservation avant les effets externes."""
    from .session_delivery import _set_delivery_state

    with git_guard():
        delivery = GitDelivery.objects.select_related('run__project', 'run__actor').get(pk=delivery_id)
        run = delivery.run
        workspace = _workspace(run)
        if not workspace or not delivery.plan.get('publication_ref'):
            return True
        previous = delivery.plan.get('worktree_cleanup', {})
        if previous.get('state') == 'COMPLETED':
            c.require(previous.get('commit') == commit and workspace.get('state') == 'RETIRED',
                      'git-alignment-delivery-proof-divergent')
            c.require(not os.path.lexists(workspace['root']),
                      'git-alignment-worktree-path-remains')
            return True
        if previous.get('state') == 'DEFERRED' and previous.get('reason') == retention:
            return True
        if previous.get('state') == 'DEFERRED' and previous.get('reason') in (
                'git-alignment-worktree-local-content', 'git-alignment-projection-reserved'):
            c.require(previous.get('commit') == commit and previous.get('worktree') == workspace['root']
                      and previous.get('branch') == workspace['branch'],
                      'git-alignment-delivery-proof-divergent')
            return True
        if workspace.get('state') in ('TRANSFERRED', 'RETIRED') and not previous:
            return True
        if not previous and not _archived(run):
            return True
        proof = {'commit': commit, 'branch': workspace['branch'], 'worktree': workspace['root']}
        with transaction.atomic():
            delivery.plan = {**delivery.plan, 'worktree_cleanup': {**proof, 'state': 'RUNNING'}}
            delivery.save(update_fields=['plan', 'updated'])
            _record_cleanup(delivery, 'RUNNING', proof)
        if retention:
            result = {**proof, 'state': 'DEFERRED', 'reason': retention}
            with transaction.atomic():
                delivery.plan = {**delivery.plan, 'worktree_cleanup': result}
                delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'COMPLETED', result)
            return True
        projection = delivery.plan.get('workspace_projection') or {}
        conflicts = projection.get('conflicts', [])
        if (projection.get('state') == 'PENDING' and projection.get('head') == projection.get('commit') == commit
                and not projection.get('reason') and conflicts
                and all(item.get('reason') == 'foreign-reservation' for item in conflicts)):
            result = {**proof, 'state': 'DEFERRED', 'reason': 'git-alignment-projection-reserved',
                      'conflicts': conflicts}
            with transaction.atomic():
                delivery.plan = {**delivery.plan, 'worktree_cleanup': result}
                delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'COMPLETED', result)
            return True
        try:
            c.require(projection.get('state') == 'SYNCHRONIZED' and projection.get('commit') == commit,
                      projection.get('reason') or 'git-alignment-projection-unconfirmed')
            result = retire_workspace(run, workspace['target'], integrated=commit, intent=delivery.pk, delivery=delivery)
        except (c.Refused, OSError, UnicodeError) as error:
            reason = getattr(error, 'code', type(error).__name__)
            deferred = reason == 'git-alignment-worktree-local-content'
            result = {**proof, 'state': 'DEFERRED' if deferred else 'RETAINED', 'reason': reason}
            with transaction.atomic():
                delivery.plan = {**delivery.plan, 'worktree_cleanup': result}
                delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'COMPLETED' if deferred else 'FAILED', result)
            if deferred:
                return True
            _set_delivery_state(delivery.pk, 'UNKNOWN' if reason.endswith('unconfirmed') else 'PARTIAL')
            return False
        with transaction.atomic():
            delivery.plan = {**delivery.plan, 'worktree_cleanup': result}
            delivery.save(update_fields=['plan', 'updated'])
            _record_cleanup(delivery, 'COMPLETED', result)
        return True
