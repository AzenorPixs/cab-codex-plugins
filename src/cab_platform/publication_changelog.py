"""Contrat du journal maintenu par l’Action Changelog de Publication."""

import hashlib
import os
import re
from datetime import datetime
from pathlib import Path

from .core import commands as c

PATH = 'CHANGELOG.md'
TITLE = '# Historique des versions'
DATE = r'[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{2}-[0-9]{2}'
PUBLISHED = 'Publié'
VERSION = re.compile(r'## ([0-9]+(?:\.[0-9]+){0,6}) - (' + DATE + r')(?: - (' + PUBLISHED + '))?')
CHANGE = re.compile(r'    - (' + DATE + r') - ([A-Za-z0-9][A-Za-z0-9_.-]*)')
BULLET = re.compile(r'        \* (\S.*)')
WAITING = 'CHANGELOG_WAITING'


def enabled(run):
    return run.configuration.get('publication_changelog') is True


def parse(raw: bytes) -> list:
    """Lire le squelette exact et vérifier les dates calendaires."""
    text = raw.decode('utf-8')
    lines = text.split('\n')
    if not text.endswith('\n') or lines[0] != TITLE:
        raise ValueError('titre ou fin de ligne')
    history = [[None, []]]
    versions = set()
    changes = set()
    for line in lines[1:]:
        if not line:
            continue
        if line != line.rstrip() or any(ord(char) < 32 or ord(char) == 127 for char in line):
            raise ValueError('espacement')
        heading = VERSION.fullmatch(line)
        change = CHANGE.fullmatch(line)
        bullet = BULLET.fullmatch(line)
        if heading:
            version, stamp, label = heading.groups()
            datetime.strptime(stamp, '%Y-%m-%d-%H-%M')
            if version in versions:
                raise ValueError('version dupliquée')
            versions.add(version)
            history.append([[version, stamp, label] if label else [version, stamp], []])
        elif change:
            stamp, identifier = change.groups()
            datetime.strptime(stamp, '%Y-%m-%d-%H-%M')
            if change.groups() in changes:
                raise ValueError('change dupliqué')
            changes.add(change.groups())
            history[-1][1].append([stamp, identifier, []])
        elif bullet and history[-1][1]:
            history[-1][1][-1][2].append(bullet[1])
        else:
            raise ValueError('structure')
    if any(not entry[2] for _, entries in history for entry in entries):
        raise ValueError('change sans modification')
    return history


def validate(raw: bytes, plan: dict) -> None:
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
    if plan['history'] is not None:
        c.require(c.digest(history) == plan['history'], 'changelog-history-changed')


def _source(run):
    target = c.safe_path(Path(run.project.root), PATH, exists=False)
    if not target.exists():
        return None
    c.require(target.is_file() and target.stat().st_size <= 4 * 1024 * 1024, 'changelog-file-invalid')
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
    from .session_git import git_snapshot

    index = GitSessionIndex.objects.filter(change_id=run.change_record_id,
                                           session_id=run.coding_session_id,
                                           state__in=('OPEN', 'RELEASED')).first()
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
    options, env = context(run.project)
    return _source_paths(_changed_paths(run.project, options, {**env, 'GIT_INDEX_FILE': index.index_path},
                                        index.base_head))


def plan(run, scope, version, current_version, *, previous=None, artifact_publication=False):
    from django.utils import timezone
    from .session_delivery import delivery_version_order

    changed = _changed_sources(run, scope)
    increased = bool(version and (not current_version or
                                    delivery_version_order(version) > delivery_version_order(current_version)))
    sources = c.digest(changed)
    basis = [scope, version, current_version, sources, artifact_publication]
    if previous and previous.get('basis') == basis and previous['state'] == 'PENDING':
        return previous
    stamp = timezone.now().astimezone().strftime('%Y-%m-%d-%H-%M')
    heading = [version, stamp] if increased else None
    if heading and artifact_publication:
        heading.append(PUBLISHED)
    result = {
        'basis': basis,
        'state': 'PENDING' if changed or increased else 'SKIPPED',
        'heading': heading,
        'artifact_publication': artifact_publication,
        'change': [stamp, run.change] if changed else None,
        'source_count': len(changed),
        'sources': sources,
        'history': None,
        'migration_required': False,
        'create': False,
    }
    if result['state'] == 'SKIPPED':
        return result
    raw = _source(run)
    result['create'] = raw is None
    try:
        result['history'] = c.digest(parse(raw)) if raw is not None else c.digest([[None, []]])
    except ValueError:
        result['migration_required'] = True
    return result


def initialize(run):
    """Créer uniquement le squelette du fichier absent, sous le bail du codeur."""
    path = c.safe_path(Path(run.project.root), PATH, exists=False)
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


def validate_source(run, plan):
    raw = _source(run)
    c.require(raw is not None, 'changelog-file-missing')
    validate(raw, plan)
    return hashlib.sha256(raw).hexdigest()


def validate_index(run, plan):
    from .core.models import GitSessionIndex
    from .session_git import verify_releasable_index

    digest = validate_source(run, plan)
    index = GitSessionIndex.objects.filter(change_id=run.change_record_id,
                                           session_id=run.coding_session_id, state='OPEN').first()
    c.require(index is not None and PATH in index.origin.get('staged_sources', []),
              'changelog-index-missing')
    verify_releasable_index(run.project, index.index_path, [PATH])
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
