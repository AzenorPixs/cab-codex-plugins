"""Projection des déclarations OpenSpec pour la page Changes."""

from collections import defaultdict
import re
from datetime import date, datetime, time, timedelta, timezone as utc
from pathlib import Path
from secrets import randbelow

from django.db import transaction
from django.utils import timezone

from .core.commands import Refused
from .core.models import Change, Project, ProjectStatistics
from .core.monitor import identity, parse_tasks, published_task_observation, store_task_observation
from .logging import redact
from .statistics_documents import catalogue


def published_archive_scope(slug, records, moves, selected):
    """Identifie l’archive à partir du mandat ou des déplacements attestés par CAB."""
    pattern = r'openspec/changes/archive/(\d{4}-\d{2}-\d{2})-' + re.escape(slug)
    selected = set(selected) & moves.keys()
    if len(records) > 1:
        return None
    if records:
        candidates = {records[0]['archive_path']}
        selected &= set(records[0]['paths'].values())
    else:
        candidates = {path.removesuffix('/tasks.md') for path in selected if path.endswith('/tasks.md')}
    admitted = []
    for archive in candidates:
        match = re.fullmatch(pattern, archive)
        if not match or not {archive + '/proposal.md', archive + '/tasks.md'} <= selected:
            continue
        try:
            stamp = date.fromisoformat(match[1]).isoformat()
        except ValueError:
            continue
        admitted.append((archive, stamp, selected))
    return admitted[0] if len(admitted) == 1 else None


def published_archives(project, *, identifier=None, local=(), run=None, related=False):
    """Lit les archives attestées, avec secours explicite pour un RUN clôturé."""
    from django.db.models import Case, F, Value, When
    from .core.models import GitDelivery
    from .git_commit_remove import context, run as git
    from .statistics_documents import sha

    if related and (run is None or run.state != 'CLOSED' or not run.change_record_id
                    or run.project_id != project.pk or identifier != run.change):
        return {}

    deliveries = GitDelivery.objects.filter(
        project=project, state='COMPLETED',
        run__change_record__project=project, git_index__change_id=F('run__change_record_id'),
    ).exclude(run__change__in=local).select_related('run', 'git_index').prefetch_related('steps')
    if identifier is not None:
        deliveries = deliveries.filter(run__change=identifier)
    if related:
        deliveries = deliveries.filter(run__change_record_id=run.change_record_id).order_by(
            Case(When(run_id=run.pk, then=Value(0)), default=Value(1)), '-pk',
        )
    else:
        if run is None:
            deliveries = deliveries.filter(plan__workspace_projection__state='PENDING')
        else:
            deliveries = deliveries.filter(run=run, run__configuration__has_key='git_worktree')
        deliveries = deliveries.order_by('-pk')
    result = {}
    for delivery in deliveries:
        slug = delivery.run.change
        commit = delivery.commit_oid
        if slug in result or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', commit):
            continue
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}', slug):
            continue
        forges = {forge['name'] for forge in delivery.plan.get('forges', ())}
        verified = {step.key.removeprefix('verify:') for step in delivery.steps.all()
                    if step.key.startswith('verify:') and step.state == 'COMPLETED'
                    and step.receipt.get('commit') == commit and step.receipt.get('verified') is True}
        if not forges or not forges <= verified:
            continue
        moves = delivery.git_index.origin.get('archive_publication_moves', {})
        scope = published_archive_scope(
            slug, delivery.run.mandate.get('archive_reconciliations', ()), moves,
            delivery.plan.get('git', {}).get('paths', ()),
        )
        if scope is None:
            continue
        archive, archived_at, selected = scope
        options, env = context(project)
        manifest, documents = {}, {}
        for path, proof in sorted(moves.items()):
            if path not in selected or not path.startswith(archive + '/'):
                continue
            name = path.removeprefix(archive + '/')
            if not re.fullmatch(r'proposal\.md|design\.md|tasks\.md|\.openspec\.yaml|specs/[A-Za-z0-9_.-]+/spec\.md', name):
                continue
            size = proof['size']
            if not 0 <= size <= 1024 * 1024:
                raise ValueError('published-change-document-too-large')
            listing = git(project, options, env, 'ls-tree', '-z', commit, '--', path)
            rows = listing.stdout.rstrip(b'\0').split(b'\0')
            if listing.returncode or len(rows) != 1 or not rows[0].startswith((b'100644 blob ', b'100755 blob ')):
                raise ValueError('published-change-document-invalid')
            spec = commit + ':' + path
            measured = git(project, options, env, 'cat-file', '-s', spec)
            if measured.returncode or measured.stdout.strip() != str(size).encode('ascii'):
                raise ValueError('published-change-document-size-divergent')
            content = git(project, options, env, 'cat-file', 'blob', spec)
            raw = content.stdout
            if content.returncode or len(raw) != size or sha(raw) != proof['sha256']:
                raise ValueError('published-change-document-divergent')
            documents[name] = raw
            manifest[name] = {'sha256': proof['sha256'], 'mtime': proof['mtime_ns']}
        if not {'proposal.md', 'tasks.md'} <= documents.keys():
            continue
        tasks = parse_tasks(documents['tasks.md'])
        if not tasks:
            raise ValueError('published-change-tasks-empty')
        title = re.search(r'^#\s+([^\n]+)', documents['proposal.md'].decode('utf-8'), re.MULTILINE)
        item = {
            'identifier': slug, 'path': archive, 'archived': True, 'archived_at': archived_at,
            'commit': commit, 'delivery_id': delivery.pk, 'source_run_id': delivery.run.run_id,
            'manifest': manifest, 'directory_mtime': max(info['mtime'] for info in manifest.values()),
            'metadata': {'title': title[1].strip() if title else None,
                         'tasks_done': sum(task['completed'] for task in tasks), 'tasks_total': len(tasks)},
        }
        result[slug] = item, tasks
    return result


def next_daily_sync(now):
    tomorrow = now.astimezone(utc.utc).date() + timedelta(days=1)
    return datetime.combine(tomorrow, time(), utc.utc) + timedelta(seconds=randbelow(86400))


def directory_identity(item):
    directory = item['manifest'].get('_directory', {})
    if 'device' in directory and 'inode' in directory:
        return identity([directory['device'], directory['inode']])
    return None


def public_projection(change, sources, now, *, verified_archive=False):
    previous = {row['source']: row for row in change.catalogue}
    seen = {source['path'] for source in sources}
    removed = [row for path, row in previous.items() if not row['archived'] and path not in seen]
    removed_open = bool(removed)
    former = removed[0] if len(removed) == 1 else None
    rows = []
    hashes = {}
    for item in sorted(sources, key=lambda source: source['path']):
        source = item['path']
        files = {name: info for name, info in item['manifest'].items() if name != '_directory'}
        digest = {name: info['sha256'] for name, info in files.items()}
        hashes[source] = digest
        old = previous.get(source)
        old_hashes = change.catalogue_hashes.get(source)
        if old is not None and old_hashes == digest:
            changed_at = old['changed_at']
        elif old is None and not (item['archived'] and removed_open):
            modified = max((info['mtime'] for info in files.values()), default=item['directory_mtime'])
            changed_at = datetime.fromtimestamp(modified / 1_000_000_000, tz=utc.utc).isoformat()
        else:
            changed_at = now.isoformat()
        metadata = item['metadata']
        directory = directory_identity(item)
        origin = old
        if origin is None and former is not None and item['archived']:
            prior_proposal = change.catalogue_hashes.get(former['source'], {}).get('proposal.md')
            if ((directory is not None and directory == former.get('pin_directory'))
                    or (verified_archive and len(sources) == 1 and prior_proposal
                        and prior_proposal == digest.get('proposal.md'))):
                origin = former
        pin_identity = (origin.get('pin_identity') or origin['source']) if origin else (
            identity([change.pk, source, directory]) if directory else source
        )
        rows.append({
            'pin_identity': pin_identity,
            'pin_directory': directory,
            'source': source,
            'identifier': change.identifier,
            'title': redact(metadata['title'], limit=250) if metadata.get('title') else None,
            'tasks_done': metadata.get('tasks_done'),
            'tasks_total': metadata.get('tasks_total'),
            'changed_at': changed_at,
            'archived': item['archived'],
            'archived_at': item['archived_at'],
        })
    return rows, hashes


@transaction.atomic
def refresh(project_id, *, identifier=None):
    project = Project.objects.select_for_update().get(pk=project_id)
    root = Path(project.root)
    if project.creation_state != 'READY' or not root.is_dir() or root.resolve() != root:
        raise Refused('change-catalogue-unavailable', 503)
    try:
        sources = catalogue(root, identifier=identifier, projection=True)
        fallback = published_archives(
            project, identifier=identifier, local={item['identifier'] for item in sources},
        )
        directories = {(item['manifest']['_directory']['device'], item['manifest']['_directory']['inode'])
                       for item in sources}
        if len(directories) != len(sources):
            raise ValueError('change-directory-moved-during-scan')
    except (OSError, ValueError) as error:
        raise Refused('change-catalogue-unavailable', 503) from error

    by_identifier = defaultdict(list)
    for item in sources:
        by_identifier[item['identifier']].append(item)
    for key, (item, _) in fallback.items():
        by_identifier[key].append(item)
    existing = Change.objects.filter(project=project)
    if identifier is not None:
        existing = existing.filter(identifier=identifier)
    changes = {change.identifier: change for change in existing}
    for key in by_identifier.keys() - changes.keys():
        changes[key], _ = Change.objects.get_or_create(
            project=project, identifier=key, defaults={'id': identity([project.pk, key])})

    now = timezone.now()
    for key, change in changes.items():
        rows, hashes = public_projection(change, by_identifier.get(key, []), now, verified_archive=key in fallback)
        if rows != change.catalogue or hashes != change.catalogue_hashes:
            Change.objects.filter(pk=change.pk).update(catalogue=rows, catalogue_hashes=hashes)
        if key in fallback:
            item, tasks = fallback[key]
            store_task_observation(change, published_task_observation(item, tasks))
    if identifier is None:
        state, _ = ProjectStatistics.objects.get_or_create(project=project)
        if state.next_catalogue_sync is None or state.next_catalogue_sync <= now:
            state.next_catalogue_sync = next_daily_sync(now)
            state.save(update_fields=['next_catalogue_sync'])
