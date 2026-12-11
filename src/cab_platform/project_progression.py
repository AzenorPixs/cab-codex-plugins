"""Faits CAB et progression du jalon déclaré dans project.env."""

import logging
import re
import stat
from pathlib import Path

from django.db import transaction
from django.utils import timezone

from .core.commands import Refused, digest
from .core.models import Event, GitDelivery, GitDeliveryStep, Project, ProjectForgeArtifact, ProjectForgeArtifactPublication

COUNT_FIELDS = ('docker_publication_count', 'package_publication_count',
                'open_change_count', 'archived_change_count')
log = logging.getLogger(__name__)
CHANGE_NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}')
ARCHIVE_NAME = re.compile(r'\d{4}-\d{2}-\d{2}-[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}')
HISTORICAL_PACKAGE_TARGET = 'package-publication-target-bound'


def _change_paths(root, framework):
    if framework.casefold() != 'openspec':
        return None
    active = root / 'openspec' / 'changes'
    groups = []
    try:
        if root.resolve() != root or not stat.S_ISDIR(root.stat().st_mode):
            return None
        for folder, pattern in ((active, CHANGE_NAME), (active / 'archive', ARCHIVE_NAME)):
            if folder.resolve() != folder:
                return None
            try:
                entries = sorted(folder.iterdir())
            except FileNotFoundError:
                entries = []
            names = []
            for entry in entries:
                if entry.name == 'archive' or not pattern.fullmatch(entry.name):
                    continue
                mode = entry.lstat().st_mode
                if stat.S_ISLNK(mode):
                    return None
                if stat.S_ISDIR(mode):
                    names.append(entry.name)
            groups.append(names)
    except (OSError, RuntimeError):
        return None
    return groups


def _verified_receipts(project):
    checks = {'docker': 'docker-confirm', 'debian': 'debian-release'}
    result = {kind: False for kind in checks}
    histories = (
        GitDeliveryStep.objects.filter(delivery__project=project, key__startswith='release:', state='COMPLETED'),
        ProjectForgeArtifactPublication.objects.filter(project=project, state='COMPLETED'),
    )
    for history in histories:
        for receipt in history.values_list('receipt', flat=True).iterator():
            completed = {step.get('key') for step in receipt.get('progress', {}).get('steps', ())
                         if step.get('state') == 'COMPLETED'}
            for kind, step in checks.items():
                result[kind] |= step in completed
    return result


def verified_package_receipts(project, delivery_ids=None):
    from .forge_artifacts import DEB
    from .project_metadata import FORGES
    from .versioning import historical_version

    deliveries = GitDelivery.objects.filter(project=project, state='COMPLETED')
    if delivery_ids is not None:
        deliveries = deliveries.filter(pk__in=delivery_ids)
    steps = GitDeliveryStep.objects.filter(delivery__in=deliveries, key='verify:package',
                                           state='COMPLETED', receipt__verified=True)
    receipts = list(steps.values_list('delivery_id', 'delivery__version', 'delivery__plan', 'receipt'))
    repairs = Event.objects.filter(project=project, kind='publication-package-proof-corrected')
    for receipt in repairs.values_list('data__receipt', flat=True):
        if not isinstance(receipt, dict) or not receipt.get('original_proofs_preserved'):
            continue
        delivery = deliveries.filter(pk=receipt.get('delivery_id'), version=receipt.get('version')
                                     ).values_list('pk', 'version', 'plan').first()
        if delivery:
            receipts.append((*delivery, receipt))

    for delivery_id, version, plan, receipt in receipts:
        fingerprint = receipt.get('package_sha256')
        if not isinstance(fingerprint, str) or not re.fullmatch(r'[a-f0-9]{64}', fingerprint):
            continue
        try:
            version = historical_version(version)
        except ValueError:
            continue
        signatures = {target['name']: target.get('signature') for target in plan.get('forges', ())}
        for item in receipt.get('forges', ()):
            filename, forge = item.get('filename'), item.get('forge')
            if (forge not in FORGES or item.get('sha256') != fingerprint
                    or not isinstance(filename, str) or not DEB.fullmatch(filename)):
                continue
            yield {'delivery_id': delivery_id, 'forge': forge, 'version': version,
                   'signature': signatures.get(forge), 'filename': filename, 'sha256': fingerprint,
                   'package': filename.removesuffix('.deb').split('_', 1)[0]}


def _package_receipt_identities(project, values):
    from .forge_artifacts import source
    from .forge_repository import identity
    from .project_metadata import FORGES

    targets = {}
    for forge in FORGES:
        target = source(values, forge)
        if all(target):
            targets[forge] = (identity(project, values, forge), digest([forge, *target]))
    historical = set()
    if github := targets.get('GITHUB'):
        links = Event.objects.filter(project=project, kind=HISTORICAL_PACKAGE_TARGET,
                                     data__target_key=github[1])
        for link in links.values_list('data', flat=True):
            historical.update((link['historical_signature'], entry['delivery_id'],
                               entry['version'], entry['filename'], entry['sha256'])
                              for entry in link['packages'])
    bound, unbound = set(), set()
    for receipt in verified_package_receipts(project):
        forge, package, version = (receipt[key] for key in ('forge', 'package', 'version'))
        proof = tuple(receipt[key] for key in ('signature', 'delivery_id', 'version', 'filename', 'sha256'))
        target = targets.get(forge)
        if target and (receipt['signature'] == target[0] or (forge == 'GITHUB' and proof in historical)):
            bound.add((target[1], package, version))
        else:
            unbound.add((forge, package, version))
    return bound, unbound, {forge: target for forge, (_, target) in targets.items()}


def _publications(project, values):
    from .forge_artifacts import source
    from .project_artifacts import enabled
    from .project_metadata import FORGES

    previous = project.project_state_facts.get('observations', {}).get('publications', {})
    keys = {kind: {tuple(item) for item in previous.get(kind, {}).get('identities', ())}
            for kind in ('docker', 'debian')}
    snapshots = {row.forge: row for row in ProjectForgeArtifact.objects.filter(project=project)}
    receipts = _verified_receipts(project)
    package_receipts, unbound_receipts, receipt_targets = _package_receipt_identities(project, values)
    result = {}
    for kind in keys:
        active = enabled(values, kind)
        coverage = {}
        available = set()
        visible = False
        for forge in FORGES:
            target = source(values, forge)
            snapshot = snapshots.get(forge)
            if active and any(target):
                coverage[forge] = False
            if snapshot is None or snapshot.source != target:
                continue
            item = snapshot.artifacts.get(kind, {})
            visible |= bool(item.get('items') or item.get('latest'))
            if forge in coverage:
                coverage[forge] = bool(item.get('available') and item.get('publications_complete'))
            target_key = digest([forge, *target])
            keys[kind].update((target_key, *parts) for parts in item.get('publications', ()))
            if item.get('available') is True:
                available.update(tuple(parts) for parts in item.get('publications', ()))
        if kind == 'docker':
            by_digest = {}
            for entry in sorted(keys[kind]):
                target_key, image, _, fingerprint = entry
                by_digest.setdefault((target_key, image, fingerprint), entry)
            keys[kind] = set(by_digest.values())
        else:
            keys[kind].update(package_receipts)
        verified_count = (len({(package, version) for _, package, version in keys[kind]})
                          if kind == 'debian' else len(keys[kind]))
        unmatched = sum((receipt_targets.get(forge), package, version) not in keys[kind]
                        for forge, package, version in unbound_receipts) if kind == 'debian' else 0
        confirmed_receipt = receipts[kind] or (kind == 'debian' and bool(package_receipts or unbound_receipts))
        positive = visible or confirmed_receipt or bool(keys[kind])
        complete = (all(coverage.values()) if coverage else not active) and (not positive or bool(keys[kind])) and not unmatched
        current_complete = all(coverage.values()) if coverage else not active and not positive
        current = len({item[-1] for item in available} if kind == 'docker' else available)
        result[kind] = {'count': verified_count if complete else None, 'identities': sorted(keys[kind]),
                        'current_count': current if current_complete else None,
                        'verified_count': verified_count, 'unbound_receipt_count': unmatched,
                        'verified': True if positive else False if complete else None,
                        'coverage': coverage, 'confirmed_receipt': confirmed_receipt}
    return result


def display_counters(project):
    observed = project.project_state_facts.get('observations', {})
    publications = observed.get('publications', {}) if 'source' not in observed else {}
    return {
        'docker_publication_count': publications.get('docker', {}).get('current_count'),
        'package_publication_count': publications.get('debian', {}).get('current_count'),
        'open_change_count': project.open_change_count,
        'archived_change_count': project.archived_change_count,
    }


def facts(project, values, development):
    from .project_metadata import DEFAULT_SPECIFICATIONS, SPECIFICATIONS

    changes = _change_paths(Path(project.root), values.get(SPECIFICATIONS, DEFAULT_SPECIFICATIONS))
    publications = _publications(project, values)
    return {
        'open_change_count': len(changes[0]) if changes is not None else None,
        'archived_change_count': len(changes[1]) if changes is not None else None,
        'docker_publication_count': publications['docker']['count'],
        'package_publication_count': publications['debian']['count'],
        'changes_revision': digest(changes) if changes is not None else None,
        'implementation': development,
        'publications': publications,
    }


def deterministic_state(observations):
    opened, archived = observations['open_change_count'], observations['archived_change_count']
    if opened is None or archived is None:
        return None
    publications = [item['verified'] for item in observations['publications'].values()]
    if True in publications:
        return 'released' if opened else 'operational'
    if None in publications:
        return None
    if archived or observations['implementation']:
        return 'in_development'
    if opened:
        return 'changes_declared'
    return None


def _save_facts(project, observed, state, evaluated_revision, pending=False):
    from .project_metadata import synchronize

    counters = {key: observed[key] for key in COUNT_FIELDS}
    values = dict(counters)
    record = {'state': state, 'revision': digest(observed), 'observations': observed,
              'evaluated_revision': evaluated_revision, 'pending_manual_baseline': pending}
    # La sérialisation JSON transforme les identités en listes.
    if any(project.project_state_facts.get(key) != record[key]
           for key in ('revision', 'state', 'evaluated_revision', 'pending_manual_baseline')):
        values['project_state_facts'] = {**record, 'observed_at': timezone.now().isoformat()}
    fields = [key for key, value in values.items() if getattr(project, key) != value]
    for key in fields:
        setattr(project, key, values[key])
    if fields:
        project.save(update_fields=fields)
    if display_counters(project) != project.public_metadata.get('project_counters'):
        synchronize(project.pk, include_forges=False, include_git=False, migrate_source=False)


def refresh(project_id):
    from .project_metadata import (
        PROJECT_STATE, PROJECT_STATES, _implementation_evidence, _initialize_project_state,
        _observe_project_state, _project_state_edit, _project_state_projection,
        _read_project_state, _write_project_state, synchronize,
    )

    with transaction.atomic():
        project = Project.objects.select_for_update().get(pk=project_id)
        if project.creation_state != 'READY':
            return
        snapshot = _read_project_state(project)
        previous = project.project_state_facts
        if snapshot['state'] not in ('ready', 'partial'):
            history = previous.get('observations', {}).get('publications', {})
            _save_facts(project, {**dict.fromkeys(COUNT_FIELDS), 'source': snapshot['state'],
                                  'publications': history},
                        previous.get('state'), previous.get('evaluated_revision'),
                        previous.get('pending_manual_baseline', False))
            return
        current = snapshot['values'].get(PROJECT_STATE)
        observation = {}
        if current is None and not snapshot['issues']:
            try:
                observation = _observe_project_state(project, snapshot)
            except Refused as error:
                if error.code != 'project-state-observation-unavailable':
                    raise
        observed = observation.get('observations', {}).get('facts')
        if observed is None:
            observed = facts(project, snapshot['values'], _implementation_evidence(project))
        candidate = deterministic_state(observed)
        signature = digest(observed)
        evaluated_revision = previous.get('evaluated_revision')
        # Une valeur écrite par le développeur devient le point de départ.
        manual_change = bool(previous) and previous.get('state') != current
        wait_for_baseline = previous.get('pending_manual_baseline', False)
        if observation.get('initialization_reason') == 'eligible':
            initial_state = observation['candidates'][0]
            try:
                _initialize_project_state(project, snapshot, initial_state, observation['revision'])
            except Refused:
                # Le passage suivant relira la source et les preuves.
                synchronize(project.pk, include_forges=False, include_git=False, migrate_source=False)
                return
            current = initial_state
        elif (not snapshot['issues'] and current and candidate and not manual_change and not wait_for_baseline
                and evaluated_revision != signature
                and PROJECT_STATES.index(candidate) > PROJECT_STATES.index(current)):
            source_digest = snapshot['source_digest']
            try:
                edited = _project_state_edit(project, source_digest, current, candidate)
                _write_project_state(project, source_digest, edited)
            except Refused:
                synchronize(project.pk, include_forges=False, include_git=False, migrate_source=False)
                return
            _project_state_projection(project, candidate)
            Event.objects.create(project=project, kind='project-state-advanced',
                                 data={'previous_state':current, 'state':candidate, 'facts':signature})
            current = candidate
        elif project.project_state != current:
            synchronize(project.pk, include_forges=False, include_git=False, migrate_source=False)
        if candidate:
            evaluated_revision = signature
        pending = (manual_change or wait_for_baseline) and not candidate
        _save_facts(project, observed, current, evaluated_revision, bool(pending))


def refresh_project_when_ready(project_id: str) -> None:
    transaction.on_commit(lambda: refresh_projects((project_id,)), robust=True)


def refresh_projects(project_ids=None):
    projects = Project.objects.filter(creation_state='READY')
    if project_ids is not None:
        projects = projects.filter(pk__in=project_ids)
    for project_id in projects.values_list('pk',flat=True).iterator():
        try:
            refresh(project_id)
        except (Project.DoesNotExist, Refused, OSError, ValueError) as error:
            log.warning('Progression du projet indisponible', extra={'project_id':project_id,'code':type(error).__name__})
