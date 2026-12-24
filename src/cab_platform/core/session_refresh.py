'''Contrôles manuels et réconciliation sur preuve d’une session CAB.'''

import hashlib
from pathlib import Path

from django.db import transaction
from django.utils import timezone

from . import commands as c
from . import monitor
from .models import GitDelivery, GitFileReservation, GitSessionIndex, SessionProjection
from .run_lifecycle import archive_state, recheck, scoped, terminal_proof


def result(status, summary, detail, **data):
    return {'status': status, 'summary': summary, 'detail': detail,
            'observed_at': timezone.now().isoformat(), **data}


def binding(run):
    from cab_platform.native_sources import NativeSourceError, inspect

    source = run.mandate.get('native_source')
    if run.actor.agent not in ('codex', 'codex-cli') or not isinstance(source, dict) or not source.get('source_file'):
        return result('warning', 'Liaison non attestée', 'Aucun journal Codex vérifiable ne figure dans le rattachement de ce RUN.')
    try:
        observed = inspect(run.actor.uid, run.session_id, run.project.root, source['source_file'])
    except NativeSourceError as error:
        return result('warning', 'Journal indisponible', f'CAB constate {error}. Le dernier rattachement connu est conservé.')
    c.require(all(source.get(key) == value for key, value in observed.items()), 'native-source-identity-divergent')
    return result('success', 'Identité vérifiée', f'Le journal vérifié appartient à la session native {run.session_id} de ce projet.')


def stages(run):
    c.projection(run, refresh_stage_progress=True)
    progress = SessionProjection.objects.get(binding=run).stage_progress
    completed = progress.get('completed')
    total = progress.get('total')
    waived = progress.get('validated_without_action', [])
    if completed is None:
        return result('warning', 'Étapes non mesurées', 'Les preuves conservées ne permettent pas de calculer le nombre d’étapes validées.')
    return result('success' if completed == total else 'warning',
                  'Étapes vérifiées' if completed == total else 'Étapes en attente',
                  f'{completed}/{total} étapes validées. Dernière étape observée : {progress.get("last_stage") or "inconnue"}.'
                  + (f' Dispenses attestées : {", ".join(map(str, waived))}.' if waived else ''))


def measurements(run):
    from cab_platform.time_projection import refresh

    changed = refresh(run.pk)
    current = type(run).objects.only('updated').get(pk=run.pk)
    if not changed and current.updated != run.updated:
        return result('warning', 'Session mise à jour',
                      'Une observation concurrente a modifié la session. Les derniers totaux visibles sont conservés.')
    totals = SessionProjection.objects.get(binding=run).cycle_totals
    seconds, cost = totals.get('duration_seconds'), totals.get('total_cost')
    complete = seconds is not None and totals.get('duration_complete') and cost is not None
    return result('success' if complete else 'warning', 'Mesures vérifiées' if complete else 'Mesures partielles',
                  f'Durée : {seconds if seconds is not None else "non observée"}'
                  + (' s' if seconds is not None else '')
                  + ('. Toutes les bornes sont attestées.' if totals.get('duration_complete') else '. Certaines bornes restent non observées.')
                  + f' Coût : {cost if cost is not None else "non calculable"} selon les mesures et tarifs observés par CAB.')


def tasks(run):
    from cab_platform.git_workspaces import KEY

    if not run.change_record_id:
        return result('warning', 'Aucun change rattaché', 'Le RUN ne possède pas de change OpenSpec rattaché.')
    if KEY in run.configuration:
        observed = monitor.refresh_worktree_task(run, force=True)
    else:
        observed = monitor.observe_tasks(run.change_record)
        monitor.store_task_observation(run.change_record, observed)
    if 'tasks_done' not in observed:
        return result('warning', 'Source non vérifiée',
                      f'Le fichier de tâches est {observed.get("source_state", "indisponible")}. Le dernier décompte connu est conservé.')
    detail = f'{observed["tasks_done"]}/{observed["tasks_total"]} tâches dans {observed["source_path"]}.'
    if observed.get('source_delivery_id') is not None:
        detail += f' Archive publiée par le RUN {observed["source_run_id"]}, livraison {observed["source_delivery_id"]}.'
    return result('success', 'Tâches vérifiées', detail)


def _entries(raw, change):
    from cab_platform.publication_changelog import parse

    return [entry for _, entries in parse(raw) for entry in entries if entry[1] == change]


def changelog_matches(staged, published, change, *, base=None):
    from cab_platform.publication_changelog import parse

    try:
        entries = _entries(staged, change)
        if base is not None:
            history = parse(staged)
            pending = history[0][1]
            additions = [entry for entry in pending if entry[1] == change and entry not in _entries(base, change)]
            if len(additions) != 1:
                return False
            pending.remove(additions[0])
            if history != parse(base):
                return False
            entries = additions
        return len(entries) == 1 and entries[0] in _entries(published, change)
    except (ValueError, UnicodeError):
        return False


def blob(git, reference, path):
    key = f'{reference}:{path}'
    size = git('cat-file', '-s', key)
    if size.returncode:
        # Seule une absence attestée par ls-tree vaut un objet absent.
        listing = git('ls-files', '--stage', '-z', '--', path) if reference == '' else git('ls-tree', '-z', reference, '--', path)
        c.require(listing.returncode == 0 and not listing.stdout, 'session-refresh-git-object-unavailable',
                  details={'path': path})
        return None
    c.require(size.stdout.strip().isdigit() and int(size.stdout) <= 64 * 1024 * 1024,
              'session-refresh-git-object-invalid', details={'path': path})
    data = git('cat-file', 'blob', key)
    c.require(data.returncode == 0 and len(data.stdout) == int(size.stdout), 'session-refresh-git-object-unavailable',
              details={'path': path})
    return data.stdout


def _published_write(git, commit, path, archive, active, fingerprint):
    target = archive + path[len(active):] if path.startswith(active + '/') and fingerprint else path
    raw = blob(git, commit, target)
    if fingerprint is None:
        return raw is None
    return (raw is not None and len(raw) == fingerprint.get('size')
            and hashlib.sha256(raw).hexdigest() == fingerprint.get('sha256'))


def publication_proof(run, index, git, indexed, head):
    from cab_platform.session_delivery import _changed_paths
    from cab_platform.git_commit_remove import context

    archive, _ = archive_state(run)
    active = 'openspec/changes/' + run.change
    pending = index.origin.get('finished_writes', {})
    options, env = context(run.project)
    staged = _changed_paths(run.project, options, {**env, 'GIT_INDEX_FILE': index.index_path}, index.base_head)
    c.require(set(staged) <= set(index.origin.get('staged_sources', [])), 'session-refresh-untracked-index-delta')
    c.require(staged or pending, 'session-refresh-index-proof-missing')
    for path in set(staged) | pending.keys():
        c.safe_path(Path(run.project.root), path, exists=False)
    staged_content = {path: blob(indexed, '', path) for path in staged if path not in pending}
    base_changelog = blob(git, index.base_head, 'CHANGELOG.md') if 'CHANGELOG.md' in staged_content else None
    candidates = GitDelivery.objects.filter(project=run.project, state='COMPLETED', created__gte=run.created).exclude(commit_oid='').prefetch_related('steps').order_by('pk')
    unresolved = set(staged) | pending.keys()
    for delivery in candidates.iterator(chunk_size=16):
        commit = delivery.commit_oid
        forges = {forge['name'] for forge in delivery.plan.get('forges', ())}
        verified = {step.key.removeprefix('verify:') for step in delivery.steps.all()
                    if step.key.startswith('verify:') and step.state == 'COMPLETED'
                    and step.receipt.get('commit') == commit and step.receipt.get('verified') is True}
        if not forges or not forges <= verified or git('merge-base', '--is-ancestor', commit, head).returncode:
            continue
        missing = {path for path, fingerprint in pending.items()
                   if not _published_write(git, commit, path, archive, active, fingerprint)}
        for path, before in staged_content.items():
            published = blob(git, commit, path)
            if before == published:
                continue
            if (path == 'CHANGELOG.md' and before is not None and published is not None
                    and base_changelog is not None
                    and changelog_matches(before, published, run.change, base=base_changelog)):
                continue
            missing.add(path)
        if not missing:
            return {'delivery_id': delivery.pk, 'commit': commit, 'paths': sorted(set(staged) | pending.keys())}
        if len(missing) < len(unresolved):
            unresolved = missing
    raise c.Refused('session-refresh-publication-proof-missing', details={'paths': sorted(unresolved)})


def reconcile(actor, data):
    from cab_platform.git_commit_remove import context
    from cab_platform.preexisting_git import git_guard
    from cab_platform.session_delivery import _git, _head, _index_digest
    from cab_platform.session_git import _index_path

    with git_guard(), transaction.atomic():
        run = scoped(actor, data, lock=True)
        index = GitSessionIndex.objects.select_for_update().filter(
            change_id=run.change_record_id, session_id=run.coding_session_id,
        ).first()
        if index is None or index.state in ('RELEASED', 'RETIRED', 'COMMITTED'):
            proof = index.origin.get('refresh_release') if index else None
            if proof:
                return result('success', 'Index réconcilié',
                              f'Index {index.pk} libéré sur la livraison {proof["delivery_id"]}. Instantané conservé.')
            return result('success', 'Aucun index bloquant', 'CAB ne trouve aucun index ouvert à réconcilier.')
        if run.state != 'CLOSED':
            return result('warning', 'Session non clôturée', 'La réconciliation Git sur preuve est réservée aux RUN clôturés.')
        c.require(index.state == 'OPEN' and index.initial_run_id == run.pk, 'session-refresh-index-protected')
        terminal_proof(run)
        c.require(not GitDelivery.objects.filter(git_index=index).exists()
                  and not GitFileReservation.objects.filter(git_index=index, active=True).exists()
                  and not index.effects.exclude(state__in=('COMPLETED', 'FAILED')).exists(),
                  'session-refresh-index-effects-protected')
        project = run.project
        options, env = context(project)
        def git(*args):
            return _git(project, options, env, *args)
        def indexed(*args):
            return _git(project, options, {**env, 'GIT_INDEX_FILE': index.index_path}, *args)

        c.require(index.index_path == _index_path(project, index, options, env)
                  and index.keep_ref and index.keep_oid and index.base_head,
                  'session-refresh-index-unavailable')
        keep = git('rev-parse', '--verify', index.keep_ref)
        c.require(keep.returncode == 0 and keep.stdout.decode('ascii').strip() == index.keep_oid,
                  'session-refresh-index-snapshot-divergent')
        digest = _index_digest(index.index_path, project.owner_uid)
        _, head = _head(project, options, env)
        try:
            proof = publication_proof(run, index, git, indexed, head)
        except c.Refused as error:
            if error.code != 'session-refresh-publication-proof-missing':
                raise
            from cab_platform.closed_index_recovery import checked_snapshot, release

            snapshot = checked_snapshot(run)
            c.require(snapshot['index_id'] == index.pk and snapshot['index_sha256'] == digest
                      and snapshot['head'] == head and snapshot == checked_snapshot(run),
                      'session-refresh-index-snapshot-divergent')
            request = f'SESSION-REFRESH-RELEASE-{run.pk}-{digest[:16]}'
            release(run, snapshot, request)
            return result('success', 'Index réconcilié',
                          f'Index {index.pk} libéré sur {len(snapshot["files"])} preuves vérifiées. '
                          'Instantané conservé.')
        c.require(_head(project, options, env)[1] == head
                  and _index_digest(index.index_path, project.owner_uid) == digest,
                  'session-refresh-index-snapshot-divergent')
        receipt = {**proof, 'index_id': index.pk, 'index_sha256': digest,
                   'snapshot_preserved': True, 'state': 'RELEASED'}
        index.state = 'RELEASED'
        index.origin = {**index.origin, 'refresh_release': receipt}
        index.save(update_fields=['state', 'origin', 'updated'])
        c.event(run, 'session-index-reconciled', {'actor': actor.pk, 'receipt': receipt})
        return result('success', 'Index réconcilié',
                      f'Index {index.pk} libéré sur la livraison {proof["delivery_id"]} ({proof["commit"]}). '
                      f'{len(proof["paths"])} chemins vérifiés. Instantané conservé.')


def _check(actor, scope, run, section):
    checks = {'binding': binding, 'stages': stages, 'measurements': measurements, 'tasks': tasks}
    try:
        if section == 'reconcile':
            return reconcile(actor, scope)
        if section == 'lifecycle':
            evaluation = recheck(actor, scope)
            available = evaluation.get('archive_allowed') or evaluation.get('action') == 'archived'
            return result('success' if available else 'warning',
                          'Archivage disponible' if evaluation.get('archive_allowed') else
                          'Session archivée' if available else 'Archivage en attente',
                          f'État du RUN : {evaluation["state"]}.', evaluation=evaluation)
        c.require(section in checks, 'session-refresh-section-invalid', 400)
        return checks[section](run)
    except c.Refused as error:
        paths = (error.details or {}).get('paths', [])
        explanations = {
            'native-source-identity-divergent': 'Le journal trouvé ne correspond pas à l’identité native enregistrée pour ce RUN.',
            'session-refresh-index-protected': 'L’index ne peut pas être attribué au seul RUN ciblé ou son état exige une autre procédure.',
            'session-refresh-index-effects-protected': 'Une réservation, une livraison associée ou un effet Git inachevé protège cet index.',
            'session-refresh-index-unavailable': 'CAB ne peut pas relire la référence ou l’emplacement attesté de cet index.',
            'session-refresh-index-snapshot-divergent': 'La référence de conservation, l’index ou le commit courant a changé pendant le contrôle.',
            'session-refresh-index-proof-missing': 'Les reçus du RUN ne contiennent ni chemin indexé ni écriture permettant le rapprochement.',
            'session-refresh-untracked-index-delta': 'L’index contient un changement absent des chemins enregistrés par CAB.',
            'session-refresh-publication-proof-missing': 'Aucune livraison vérifiée ne couvre l’ensemble des écritures de cet index.',
            'closed-index-local-divergence': 'Le fichier local diverge et les reçus CAB ne prouvent pas la conservation de la version indexée.',
            'closure-effects-protected': 'Une opération ou une ressource encore protégée empêche la réconciliation.',
        }
        detail = explanations.get(error.code, f'CAB a refusé le contrôle ({error.code}).')
        if paths:
            detail += ' Chemins sans preuve concordante : ' + ', '.join(paths) + '.'
        return result('error', 'Contrôle refusé', detail)


def dispatch(actor, data):
    c.require(set(data) == {'project_id', 'run_id', 'section'}, 'session-refresh-fields-invalid', 400)
    scope = {key: data[key] for key in ('project_id', 'run_id')}
    run = scoped(actor, scope)
    section = data['section']
    c.require(isinstance(section, str), 'session-refresh-section-invalid', 400)
    report = _check(actor, scope, run, section)
    identity = {'change': run.change, 'session_id': run.session_id}
    observation = {'project_id': run.project_id, 'run_id': run.run_id, 'section': section,
                   'status': report['status'], 'detail': report['detail'],
                   'observed_at': report['observed_at'], **identity}
    return {**report, 'identity': identity, 'evidence': {
        'reference': f'cab:run:{run.run_id}:refresh:{section}',
        'sha256': c.digest(observation), **observation,
    }}
