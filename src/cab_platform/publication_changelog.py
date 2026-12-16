"""Contrat du journal maintenu par l’Action Changelog de Publication."""

import hashlib
import os
import re
from datetime import datetime
from pathlib import Path

from .core import commands as c
from . import changelog_refactoring as refactoring

PATH = 'CHANGELOG.md'
MAX_BYTES = 4 * 1024 * 1024
TITLE = '# Historique des versions'
DATE = r'[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{2}-[0-9]{2}'
PUBLISHED = 'Publié'
VERSION = re.compile(r'## ([0-9]+(?:\.[0-9]+){0,6}) - (' + DATE + r')(?: - (' + PUBLISHED + '))?')
CHANGE = re.compile(r'    - (' + DATE + r') - ([A-Za-z0-9][A-Za-z0-9_.-]*)')
BULLET = re.compile(r'        \* (\S.*)')
WAITING = 'CHANGELOG_WAITING'
PLAN_FORMAT = 2


def enabled(run):
    return run.configuration.get('publication_changelog') is True


class FormatError(ValueError):
    def __init__(self, reason, line):
        super().__init__(reason)
        self.line = line


def parse(raw: bytes) -> list:
    """Lire le squelette exact et vérifier les dates calendaires."""
    text = raw.decode('utf-8')
    lines = text.split('\n')
    if not text.endswith('\n') or lines[0] != TITLE:
        raise FormatError('titre ou fin de ligne', 1 if lines[0] != TITLE else len(lines))
    history = [[None, []]]
    versions = set()
    changes = set()
    change_lines = {}
    for number, line in enumerate(lines[1:], 2):
        if not line:
            continue
        if line != line.rstrip() or any(ord(char) < 32 or ord(char) == 127 for char in line):
            raise FormatError('espacement', number)
        heading = VERSION.fullmatch(line)
        change = CHANGE.fullmatch(line)
        bullet = BULLET.fullmatch(line)
        if heading:
            version, stamp, label = heading.groups()
            _check_stamp(stamp, number)
            if version in versions:
                raise FormatError('version dupliquée', number)
            versions.add(version)
            history.append([[version, stamp, label] if label else [version, stamp], []])
        elif change:
            stamp, identifier = change.groups()
            _check_stamp(stamp, number)
            if change.groups() in changes:
                raise FormatError('change dupliqué', number)
            changes.add(change.groups())
            change_lines[change.groups()] = number
            history[-1][1].append([stamp, identifier, []])
        elif bullet and history[-1][1]:
            if refactoring.embedded_structure(bullet[1]):
                raise FormatError('structure-historique-en-puce', number)
            history[-1][1][-1][2].append(bullet[1])
        else:
            raise FormatError('structure', number)
    for _, entries in history:
        for date, change, descriptions in entries:
            if not descriptions:
                raise FormatError('change sans modification', change_lines[(date, change)])
    return history


def _check_stamp(stamp, number):
    try:
        datetime.strptime(stamp, '%Y-%m-%d-%H-%M')
    except ValueError as error:
        raise FormatError('horodatage invalide', number) from error


def validate(raw: bytes, plan: dict, *, baseline=None) -> None:
    try:
        history = parse(raw)
    except ValueError as error:
        raise c.Refused('changelog-format-invalid', 409) from error
    pending = history[0][1]
    if plan['heading']:
        c.require(not pending and len(history) > 1 and history[1][0] == plan['heading'],
                  'changelog-version-heading-invalid')
        pending = history[1][1]
    if plan['change']:
        c.require(bool(pending) and pending[0][:2] == plan['change'], 'changelog-change-entry-invalid')
        pending.pop(0)
    if plan['heading']:
        previous_pending = history.pop(1)[1]
        history[0][1] = previous_pending
    if plan.get('refactoring'):
        c.require(baseline is not None, 'changelog-refactoring-baseline-missing')
        refactoring.require_preserved(history, baseline)
    elif plan['history'] is not None:
        c.require(c.digest(history) == plan['history'], 'changelog-history-changed')


def _source(run):
    from .git_workspaces import source_root
    target = c.safe_path(source_root(run), PATH, exists=False)
    if not target.exists():
        return None
    c.require(target.is_file() and target.stat().st_size <= MAX_BYTES, 'changelog-file-invalid')
    return target.read_bytes()


def _source_paths(paths):
    from .delivery_scope import publication_report
    from .session_git import test_file

    return sorted(path for path in paths if path != PATH and not test_file(path)
                  and not publication_report(path))


def _changed_sources(run, scope):
    from .core.models import GitSessionIndex
    from .delivery_scope import capture_full
    from .git_commit_remove import context
    from .session_delivery import _changed_paths, _gitdir
    from .session_git import git_snapshot, pending_publication_paths

    stage_only = run.configuration.get('git_at_publication') is True
    states = ('OPEN', 'RELEASED', 'PENDING') if stage_only else ('OPEN', 'RELEASED')
    index = GitSessionIndex.objects.filter(change_id=run.change_record_id,
                                           session_id=run.coding_session_id,
                                           state__in=states).first()
    if scope == 'project':
        head = git_snapshot(run.project)['head']
        c.require(head and index, 'session-delivery-index-invalid')
        options, env = context(run.project)
        try:
            full = capture_full(run.project, index, options, env, head, _gitdir(run.project, options, env))
        except c.Refused as error:
            if error.code == 'session-delivery-full-empty':
                return []
            raise
        return _source_paths(full['paths'])
    if index is None:
        return []
    changed = pending_publication_paths(run, index) if stage_only else []
    if index.state != 'PENDING':
        options, env = context(run.project)
        changed.extend(_changed_paths(run.project, options, {**env, 'GIT_INDEX_FILE': index.index_path},
                                      index.base_head))
    return _source_paths(set(changed))


def git_blob(git, project, options, env, reference, *, required=False):
    result = git(project, options, env, 'cat-file', 'blob', reference)
    if result.returncode and not required:
        return None
    c.require(result.returncode == 0 and len(result.stdout) <= MAX_BYTES,
              'changelog-published-history-unavailable')
    return result.stdout


def recovered_journal_history(published, draft, candidate, change):
    """Vérifie que la nouvelle base et l'entrée du RUN sont toutes deux conservées."""
    from .publication_history import _journal_contains

    try:
        draft_history = parse(draft)
        source_history = parse(candidate)
        published_history = parse(published)
    except ValueError as error:
        raise c.Refused('stage-write-recovery-journal-conflict') from error
    c.require(len(draft_history) > 1 and len(source_history) > 1 and draft_history[1][0]
              and draft_history[1][1] and draft_history[1][1][0][1] == change
              and source_history[1] == draft_history[1]
              and _journal_contains(draft, candidate) and _journal_contains(published, candidate),
              'stage-write-recovery-journal-incomplete')
    validate(candidate, {'heading': draft_history[1][0],
                         'change': draft_history[1][1][0][:2],
                         'history': c.digest(published_history)})
    return published_history


def recovered_project_history(run, scope, version, raw):
    from .core.models import Event, GitSessionIndex
    from .git_commit_remove import context
    from .run_recovery import APPLIED, RECONCILE_EXPIRED_WRITE
    from .session_delivery import _git, _head

    if scope != 'project' or raw is None or not version:
        return None
    receipt = Event.objects.filter(run=run, kind=APPLIED, data__proof__action=RECONCILE_EXPIRED_WRITE,
                                   data__proof__previous_stage=11).order_by('-pk').first()
    if receipt is None:
        return None
    proof = receipt.data['proof']
    snapshot = proof.get('snapshots', {}).get(PATH, {})
    if 'draft_object' not in snapshot:
        return None
    project = run.project
    options, env = context(project)
    _, head = _head(project, options, env)
    c.require(proof['head'] == head and GitSessionIndex.objects.filter(
        change_id=run.change_record_id, session_id=run.coding_session_id,
        state='OPEN', base_head=head,
    ).exists(), 'stage-write-recovery-preview-stale')
    published = git_blob(_git, project, options, env, head + ':' + PATH, required=True)
    draft = git_blob(_git, project, options, env, snapshot['draft_object'], required=True)
    c.require(hashlib.sha256(published).hexdigest() == snapshot['published_journal_sha256'],
              'stage-write-recovery-journal-conflict')
    recovered_journal_history(published, draft, raw, run.change)
    heading = parse(draft)[1][0]
    c.require(heading[0] == version, 'stage-write-recovery-journal-conflict')
    return published, head, heading


def publication_history(run, raw):
    """Retrouve uniquement une base attestée qui correspond aux octets reçus."""
    from .delivery_scope import unprojected_preimages
    from .git_commit_remove import context
    from .session_delivery import _git, _head

    if raw is None:
        return raw, None
    project = run.project
    options, env = context(project)
    _, head = _head(project, options, env)
    staged = _git(project, options, env, 'diff', '--cached', '--quiet', '--', PATH)
    if staged.returncode != 0:
        return raw, None
    from .git_workspaces import KEY, source_project
    from .session_delivery import git_only_scope
    from .version_skill import rule

    workspace = run.configuration.get(KEY)
    if (workspace and git_only_scope(run) == 'change' and rule(run)['mode'] == 'preserve'
            and source_project(run).root != project.root and workspace['base'] != head):
        ancestor = _git(project, options, env, 'merge-base', '--is-ancestor', workspace['base'], head)
        c.require(ancestor.returncode == 0, 'git-worktree-target-divergent')
        return git_blob(_git, project, options, env, head + ':' + PATH, required=True), head
    old = unprojected_preimages(_git, project, options, env, head, {PATH}).get(PATH)
    if old is None or git_blob(_git, project, options, env, old[1]) != raw:
        return raw, None
    published = git_blob(_git, project, options, env, head + ':' + PATH, required=True)
    return published, head if published != raw else None


def project_changelog(run, commit):
    """Reporte le seul journal sur preuves, même si d’autres chemins divergent."""
    from subprocess import TimeoutExpired
    import time

    from .core.models import GitFileReservation
    from .delivery_scope import unprojected_preimages
    from .execution import BeforeEffect, child
    from .git_commit_remove import context
    from .preexisting_git import git_guard
    from .session_delivery import _git, _head
    from .stage_reservations import current

    entry = current(run)
    proof = entry.get('changelog', {})
    if not enabled(run) or entry.get('stage') != 11 or proof.get('state') != 'COMPLETED':
        return None

    def result(state, reason=None):
        return {'state': state, 'reason': reason, 'commit': commit, 'sha256': proof.get('sha256')}

    project = run.project
    with git_guard():
        options, env = context(project)
        _, head = _head(project, options, env)
        if head != commit:
            return result('PENDING', 'changelog-projection-head-changed')
        published = git_blob(_git, project, options, env, commit + ':' + PATH)
        if published is None or hashlib.sha256(published).hexdigest() != proof.get('sha256'):
            return result('PENDING', 'changelog-projection-proof-divergent')
        entry_mode = _git(project, options, env, 'ls-tree', '-z', commit, '--', PATH)
        mode = entry_mode.stdout.split(b' ', 1)[0]
        if entry_mode.returncode != 0 or mode not in (b'100644', b'100755'):
            return result('PENDING', 'changelog-projection-proof-divergent')

        staged = _git(project, options, env, 'diff', '--cached', '--quiet', commit, '--', PATH)
        if staged.returncode != 0:
            return result('PENDING', 'changelog-projection-index-divergent')
        packet = {'action': 'changelog-file', 'directory': project.root, 'path': PATH}
        try:
            snapshot = child(packet, project.owner_uid, timeout=5)
        except (BeforeEffect, OSError, TimeoutExpired):
            return result('PENDING', 'changelog-projection-local-unavailable')
        if snapshot['executable'] != (mode == b'100755'):
            return result('PENDING', 'changelog-projection-local-divergent')
        if snapshot['digest'] == proof['sha256']:
            return result('SYNCHRONIZED')
        foreign = GitFileReservation.objects.filter(project=project, path=PATH, active=True).exclude(
            git_index__change_id=run.change_record_id, git_index__session_id=run.coding_session_id)
        if foreign.exists():
            return result('PENDING', 'changelog-projection-reserved')

        prior = _git(project, options, env, 'rev-parse', '--verify', commit + '^')
        if prior.returncode != 0:
            return result('PENDING', 'changelog-projection-parent-unavailable')
        parent = prior.stdout.decode('ascii').strip()
        previous = git_blob(_git, project, options, env, parent + ':' + PATH)
        raw = snapshot['text'].encode() if snapshot['digest'] is not None else None
        if raw != previous:
            older = unprojected_preimages(_git, project, options, env, parent, {PATH}).get(PATH)
            if raw is None or older is None or git_blob(_git, project, options, env, older[1]) != raw:
                return result('PENDING', 'changelog-projection-local-divergent')
        if previous is None and raw is None:
            present = _git(project, options, env, 'ls-tree', '-z', parent, '--', PATH)
            if present.returncode != 0 or present.stdout:
                return result('PENDING', 'changelog-projection-parent-unavailable')
        if not snapshot['editable']:
            return result('PENDING', 'changelog-projection-local-unavailable')
        try:
            child({**packet, 'content': published.decode(), 'digest': snapshot['digest'],
                   'deadline': time.time() + 5}, project.owner_uid, timeout=5)
            written = child(packet, project.owner_uid, timeout=5)
        except BeforeEffect as error:
            if str(error) == 'reservation-file-changed':
                return result('PENDING', 'changelog-projection-local-divergent')
            return result('UNKNOWN', 'changelog-projection-update-unconfirmed')
        except (OSError, TimeoutExpired, UnicodeError):
            return result('UNKNOWN', 'changelog-projection-update-unconfirmed')
        if written['digest'] != proof['sha256'] or _head(project, options, env)[1] != commit:
            return result('UNKNOWN', 'changelog-projection-update-unconfirmed')
        return result('SYNCHRONIZED')


def attested_draft_history(run, raw, previous):
    """Retire le seul brouillon du RUN d’un historique dont la base est attestée."""
    if raw is None or not previous or previous.get('state') != 'PENDING':
        return None
    change = previous.get('change')
    if not change or previous.get('heading') or change[1] != run.change:
        return None
    try:
        history = parse(raw)
    except ValueError:
        return None
    pending = history[0][1]
    if not pending or pending[0][:2] != change:
        return None
    pending.pop(0)
    if c.digest(history) == previous.get('history'):
        return history

    from .git_commit_remove import context
    from .session_delivery import _git, _head

    options, env = context(run.project)
    _, head = _head(run.project, options, env)
    committed = git_blob(_git, run.project, options, env, head + ':' + PATH)
    try:
        if committed is not None and parse(committed) == history:
            return history
    except ValueError:
        pass
    return None


def plan(run, scope, version, current_version, *, previous=None, artifact_publication=False):
    from django.utils import timezone
    from .session_delivery import delivery_version_order

    from .shared_delivery_recovery import KEY

    shared = run.configuration.get(KEY) if not version and scope == 'change' else None
    changed = _changed_sources(run, scope)
    increased = bool(version and (not current_version or
                                    delivery_version_order(version) > delivery_version_order(current_version)))
    sources = c.digest(changed)
    basis = [scope, version, current_version, sources, artifact_publication]
    raw = _source(run) if changed or increased or shared else None
    recovered = recovered_project_history(run, scope, version, raw)
    if recovered:
        history, history_commit, recovered_heading = recovered
    else:
        history, history_commit = publication_history(run, raw) if raw is not None else (raw, None)
    draft_history = None if shared or recovered or history_commit is not None else attested_draft_history(run, raw, previous)
    if (not shared and previous and previous.get('basis') == basis and previous['state'] == 'PENDING'
            and previous.get('format_version') == PLAN_FORMAT
            and (draft_history is None or c.digest(draft_history) == previous.get('history'))
            and (history_commit is None or history_commit == previous.get('history_commit'))):
        return previous
    stamp = timezone.now().astimezone().strftime('%Y-%m-%d-%H-%M')
    if previous and previous.get('basis', [])[:3] == basis[:3] and previous.get('change'):
        stamp = previous['change'][0]
    heading = [version, stamp] if increased else None
    if heading and artifact_publication:
        heading.append(PUBLISHED)
    if recovered:
        c.require(heading is not None and heading[2:] == recovered_heading[2:],
                  'stage-write-recovery-journal-conflict')
        heading = recovered_heading
        stamp = recovered_heading[1]
    result = {
        'basis': basis,
        'format_version': PLAN_FORMAT,
        'state': 'PENDING' if changed or increased or shared else 'SKIPPED',
        'heading': heading,
        'artifact_publication': artifact_publication,
        'change': shared['draft_change'] if shared else ([stamp, run.change] if changed else None),
        'source_count': len(changed),
        'sources': sources,
        'history': None,
        'migration_required': False,
        'create': False,
    }
    if result['state'] == 'SKIPPED':
        return result
    result['create'] = raw is None
    raw = history
    if history_commit is not None:
        result['history_commit'] = history_commit
    if previous and previous.get('state') == 'PENDING' and previous.get('refactoring'):
        result['migration_required'] = True
        result['refactoring'] = previous['refactoring']
        return result
    try:
        history = draft_history if draft_history is not None else parse(raw) if raw is not None else [[None, []]]
        if shared:
            pending = history[0][1]
            c.require(raw is not None and hashlib.sha256(raw).hexdigest() == shared['reconciled_journal_sha256']
                      and pending and pending[0][:2] == shared['draft_change'],
                      'stage-write-recovery-journal-conflict')
            pending.pop(0)
            result['reconciliation_sha256'] = shared['reconciled_journal_sha256']
        result['history'] = c.digest(history)
    except ValueError as error:
        result['migration_required'] = True
        result['refactoring'] = refactoring.request(raw, error)
    return result


def initialize(run):
    """Créer uniquement le squelette du fichier absent, sous le bail du codeur."""
    from .git_workspaces import source_root
    path = c.safe_path(source_root(run), PATH, exists=False)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o660)
    except FileExistsError:
        return
    except OSError as error:
        raise c.Refused('changelog-create-failed', 409) from error
    with os.fdopen(fd, 'wb') as stream:
        if os.geteuid() == 0:
            os.fchown(stream.fileno(), run.actor.uid, -1)
        stream.write((TITLE + '\n').encode())
        stream.flush()
        os.fsync(stream.fileno())


def require_access(run, paths):
    if not enabled(run) or PATH not in paths:
        return
    from .stage_reservations import current, require_uses

    entry = current(run)
    c.require(entry.get('stage') == 11 and entry.get('cab', {}).get('state') == WAITING,
              'changelog-action-reservation-required', 403)
    require_uses(run, paths=[PATH])


def _baseline_event(run, plan):
    from .core.models import Event

    return Event.objects.filter(run=run, kind=refactoring.BASELINE_EVENT,
                                data__source_sha256=plan['refactoring']['source_sha256']).first()


def record_refactoring_baseline(run, plan):
    wanted = plan.get('refactoring')
    if not wanted or _baseline_event(run, plan) is not None:
        return
    raw = _source(run)
    c.require(raw is not None and hashlib.sha256(raw).hexdigest() == wanted['source_sha256'],
              'changelog-refactoring-baseline-divergent')
    c.event(run, refactoring.BASELINE_EVENT, {'source_sha256': wanted['source_sha256'],
                                            'inventory': refactoring_inventory(raw)})


def _baseline(run, plan):
    event = _baseline_event(run, plan) if plan.get('refactoring') else None
    return event.data['inventory'] if event else None


def refactoring_inventory(raw):
    return refactoring.inventory(raw)


def review_source(run, plan):
    raw = _source(run)
    if raw is None:
        return {'state': 'CORRECTION_REQUIRED', 'reason': 'changelog-file-missing'}
    try:
        validate(raw, plan, baseline=_baseline(run, plan))
    except c.Refused as error:
        if error.code == 'changelog-format-invalid' and error.__cause__ is not None:
            return {**refactoring.request(raw, error.__cause__),
                    'original_sha256': plan.get('refactoring', {}).get('source_sha256')}
        return {'state': 'CORRECTION_REQUIRED', 'reason': error.code,
                'details': error.details, 'expected_structure': refactoring.EXPECTED,
                'refactoring': plan.get('refactoring')}
    return {'state': 'READY', 'sha256': hashlib.sha256(raw).hexdigest()}


def validate_source(run, plan):
    raw = _source(run)
    c.require(raw is not None, 'changelog-file-missing')
    validate(raw, plan, baseline=_baseline(run, plan))
    return hashlib.sha256(raw).hexdigest()


def validate_index(run, plan):
    from .core.models import GitSessionIndex
    from .git_workspaces import source_project
    from .session_git import verify_releasable_index

    digest = validate_source(run, plan)
    index = GitSessionIndex.objects.filter(change_id=run.change_record_id,
                                           session_id=run.coding_session_id, state='OPEN').first()
    c.require(index is not None and PATH in index.origin.get('staged_sources', []),
              'changelog-index-missing')
    verify_releasable_index(source_project(run), index.index_path, [PATH])
    return digest


def require_publication(run, entry, selected_paths):
    if not enabled(run):
        return
    proof = (entry or {}).get('changelog', {})
    c.require(proof.get('state') in ('COMPLETED', 'SKIPPED'), 'changelog-action-required')
    c.require(c.digest(_source_paths(selected_paths)) == proof.get('sources'),
              'changelog-publication-sources-changed')
    if proof['state'] == 'COMPLETED':
        c.require(PATH in selected_paths and validate_index(run, proof) == proof.get('sha256'),
                  'changelog-publication-divergent')
    else:
        c.require(PATH not in selected_paths, 'changelog-publication-unexpected')


def require_artifact_publication(entry, publishes_artifacts):
    proof = (entry or {}).get('changelog', {})
    if proof.get('heading') and 'artifact_publication' in proof:
        c.require(proof['artifact_publication'] == publishes_artifacts,
                  'changelog-artifact-publication-divergent')
