"""Retrait vérifiable de la copie Git privée d'un RUN supprimé."""
import logging
import os
import re
import stat
from pathlib import Path
from types import SimpleNamespace

from django.db import DatabaseError, transaction
from django.db.models import Q
from django.utils import timezone

from cab_platform.branch_alignment import SESSION_REF, _git_common, _integrated, _worktrees, local_heads
from cab_platform.git_commit_remove import context
from cab_platform.preexisting_git import git_guard
from cab_platform.resource_reservations import resource_guard
from cab_platform.session_delivery import _git, _gitdir

from . import commands as c
from .models import Event, Lease, Maintenance, Project, ResourceReservation, Run

LOG = logging.getLogger(__name__)
UNCERTAIN = 'session-delivery-result-unknown'


def require_unshared(plan, excluded_run=None):
    root, branch = plan['root'], plan['branch']
    owners = Run.objects.filter(Q(configuration__git_worktree__root=root) |
                                Q(configuration__git_worktree__branch=branch))
    if excluded_run is not None:
        owners = owners.exclude(pk=excluded_run)
    reservations = ResourceReservation.objects.filter(expires__gt=timezone.now()).filter(
        Q(description=root) | Q(description__startswith=root + '/') |
        Q(description='file:' + root) | Q(description__startswith='file:' + root + '/')
    )
    leases = Lease.objects.filter(state='HELD').filter(
        Q(resource__key='file:' + root) | Q(resource__key__startswith='file:' + root + '/')
    )
    c.require(not owners.exists() and not Project.objects.filter(root=root).exists()
              and not reservations.exists() and not leases.exists(),
              'session-private-git-shared')


def clean_checkout(root, common, identity, options, env):
    info = root.lstat()
    c.require(stat.S_ISDIR(info.st_mode) and identity == {'device': info.st_dev, 'inode': info.st_ino},
              'session-private-git-identity-changed')
    with open('/proc/self/mountinfo', 'rb') as mounts:
        directory = os.fsencode(root)
        for line in mounts:
            mount = re.sub(rb'\\([0-7]{3})', lambda match: bytes((int(match[1], 8),)), line.split(b' ', 5)[4])
            c.require(mount != directory and not mount.startswith(directory + b'/'),
                      'session-private-git-mount-present')
    source = SimpleNamespace(root=str(root))
    gitdir = _gitdir(source, options, env)
    c.require(gitdir.parent == common / 'worktrees'
              and not any(os.path.lexists(gitdir / marker) for marker in
                          ('index.lock', 'MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD',
                           'rebase-apply', 'rebase-merge', 'sequencer', 'BISECT_LOG')),
              'session-private-git-checkout-protected')
    flags = _git(source, options, env, 'ls-files', '-v', '-z')
    status = _git(source, options, env, '-c', 'core.filemode=true', 'status', '--porcelain=v1',
                  '-z', '--untracked-files=all', '--ignored', '--ignore-submodules=none')
    c.require(flags.returncode == status.returncode == 0 and not status.stdout
              and all(line.startswith(b'H ') for line in flags.stdout.split(b'\0') if line),
              'session-private-git-dirty')


def observe(project, plan, *, excluded_run=None, resume=False):
    """Relit l'identité, l'intégration et l'état physique de la seule copie prévue."""
    require_unshared(plan, excluded_run)
    root, branch, target = Path(plan['root']), plan['branch'], plan['target']
    ref = 'refs/heads/' + branch
    options, env = context(project)
    common = _git_common(project, options, env)
    c.require(project.root == plan['project_root'] and SESSION_REF.fullmatch(ref)
              and target != ref and root.is_absolute() and root.resolve() == root
              and root == common / 'cab-change-worktrees' / branch.rsplit('/', 1)[-1],
              'session-private-git-identity-changed')
    trees = _worktrees(project, options, env)
    heads = local_heads(project, options, env, trees=trees)
    registered = [path for path, entry in trees.items() if entry.get('branch') == ref]
    exists = os.path.lexists(root)
    current = heads.get(ref)
    if not exists:
        c.require(not registered and str(root) not in trees
                  and (resume or current is None), 'session-private-git-registration-divergent')
    else:
        c.require(registered == [str(root)] and current and current[1] == str(root)
                  and trees[str(root)].get('HEAD') == current[0]
                  and not ({'locked', 'prunable'} & trees[str(root)].keys()),
                  'session-private-git-registration-divergent')
        clean_checkout(root, common, plan['identity'], options, env)
    tip = current[0] if current else None
    if tip is not None:
        c.require((not resume or tip == plan['tip']) and target in heads
                  and _integrated(project, options, env, tip, heads[target][0]),
                  'session-private-git-not-integrated')
    return tip, exists, options, env


def preview(run):
    workspace = run.configuration.get('git_worktree') or {}
    if not isinstance(workspace, dict):
        return {'state': 'preserved', 'reason': 'session-private-git-identity-changed'}
    if not workspace or workspace.get('state') in ('RETIRED', 'TRANSFERRED'):
        return {'state': 'absent'}
    plan = {'project_root': run.project.root, **{key: workspace.get(key) for key in
                                              ('root', 'target', 'branch', 'identity')}}
    try:
        c.require(all(isinstance(plan[key], str) and plan[key] for key in ('root', 'target', 'branch'))
                  and isinstance(plan['identity'], dict), 'session-private-git-identity-changed')
        tip, exists, _, _ = observe(run.project, plan, excluded_run=run.pk)
        return {'state': 'eligible', **plan, 'tip': tip} if exists else {'state': 'absent'}
    except (c.Refused, OSError, ValueError) as error:
        return {'state': 'preserved', 'reason': getattr(error, 'code', 'session-private-git-unavailable')}


def remove_private_git(project, plan):
    tip, exists, options, env = observe(project, plan, resume=True)
    if exists:
        removal = _git(project, options, env, 'worktree', 'remove', '--', plan['root'])
        c.require(removal.returncode == 0, 'session-private-git-removal-refused')
        tip, exists, options, env = observe(project, plan, resume=True)
        c.require(not exists, 'session-private-git-removal-unconfirmed')
    if tip is not None:
        ref = 'refs/heads/' + plan['branch']
        removed = _git(project, options, env, 'update-ref', '-d', ref, tip)
        c.require(removed.returncode == 0, 'session-private-git-ref-removal-refused')
    tip, exists, _, _ = observe(project, plan, resume=True)
    c.require(tip is None and not exists, 'session-private-git-removal-unconfirmed')


def receipt(event):
    result = event.data.get('git_cleanup_result')
    if result is None and (plan := event.data.get('private_git')):
        result = {'state': 'pending', 'branch': plan['branch']} if plan['state'] == 'eligible' else plan
    return {**event.data['receipt'], **({'private_git': result} if result is not None else {})}


def settle(project_id, request_id):
    """Le reçu reste en attente si un effet local a un résultat indéterminé."""
    try:
        with git_guard(), transaction.atomic():
            resource_guard()
            if Maintenance.objects.filter(state__in=('PREPARED', 'INSTALLING')).exists():
                return
            event = Event.objects.select_for_update().filter(
                project_id=project_id, kind='session-deleted', data__request_id=request_id,
                data__private_git__state='eligible',
            ).exclude(data__has_key='git_cleanup_result').first()
            if event is None:
                return
            plan = event.data['private_git']
            try:
                remove_private_git(event.project, plan)
                result = {'state': 'removed', 'branch': plan['branch']}
            except c.Refused as error:
                if error.code == UNCERTAIN:
                    return
                result = {'state': 'preserved', 'reason': error.code, 'branch': plan['branch']}
            event.data = {**event.data, 'git_cleanup_result': result}
            event.save(update_fields=['data'])
    except (DatabaseError, OSError, ValueError) as error:
        LOG.warning('RUN private Git cleanup pending', extra={'code': type(error).__name__})


def recover_pending():
    targets = Event.objects.filter(
        kind='session-deleted', data__private_git__state='eligible',
    ).exclude(data__has_key='git_cleanup_result').order_by('pk').values_list(
        'project_id', 'data__request_id',
    )[:20]
    for project_id, request_id in list(targets):
        settle(project_id, request_id)
