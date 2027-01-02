"""Entrées et validations explicites, reçus CAB indépendants."""
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .change_stage_metrics import LABELS, keys_for, number_for, finish_iteration, statistics_at_closure
from .core import commands as c
from .core.models import ChangeStageIteration, Event, FinalizationPlan, GitDelivery, Operation, Run

KEY = 'stage_protocol'
VERSION = 'agent-stages-v2'
LEGACY_VERSION = 'agent-stages-v1'
DEADLOCK_SQLSTATE = '40P01'
MAX_DEADLOCK_RETRIES = 3


def enabled(run):
    return run.configuration.get(KEY, {}).get('version') in (LEGACY_VERSION, VERSION)


def require_git_publication_stage(run):
    if run.configuration.get('git_at_publication'):
        passage = run.configuration.get(KEY, {}).get('current') or {}
        c.require(passage.get('stage') == 11 and not passage.get('validated'),
                  'stage-git-publication-required', 409)


def authority(actor, run):
    return actor.pk == (run.mandate.get('orchestrator_id') if run.mode == 'piloted' else run.actor_id)


def _plan(run):
    plan = FinalizationPlan.objects.filter(run=run).first()
    return plan.policy if plan else {}


def _requires_delivery(run):
    return any(rule['kind'] == 'publication' for rule in _plan(run).get('requirements', []))


REVALIDATION_STAGES = (1, 7, 8, 10, 12)


def validate_profile_dispensations(run, numbers, active, sequence, request_id):
    from .stage_substeps import phase

    keys = keys_for(run)
    for offset, number in enumerate(numbers, 1):
        attempt = sequence + offset
        reference = f'revalidation-dispensation-{attempt}'
        receipt = {'reason': 'revalidation-profile', 'source_request': request_id, 'without_effect': True}
        entry = {'stage': number, 'attempt': attempt, 'validated': False,
                 'cab': {'state': 'NOT_REQUIRED', 'dispensation': receipt}}
        phase(run, keys[number - 1], reference, 'RUNNING', receipt)
        c.event(run, 'stage-agent-started', {'request_id': reference + '-open',
                                             'digest': c.digest(entry), 'result': entry})
        validated = {**entry, 'validated': True}
        c.event(run, 'stage-agent-validated', {'request_id': reference + '-validate',
                                               'digest': c.digest(validated), 'result': validated})
        phase(run, keys[number - 1], reference, 'COMPLETED', receipt)
        active[str(number)] = validated


def transition(current, target, *, restart=False, revalidation=False):
    """Un enchaînement vers l’avant exige la validation et ne saute aucun passage."""
    if revalidation:
        c.require(target in REVALIDATION_STAGES,'revalidation-stage-invalid',400)
    if current is None:
        c.require(target == 1, 'stage-initialization-required')
        return False
    previous = current['stage']
    if target == previous:
        c.require(current['validated'] or restart, 'stage-already-started')
    elif target > previous:
        consecutive=(REVALIDATION_STAGES.index(target)==REVALIDATION_STAGES.index(previous)+1
                     if revalidation else target==previous+1)
        c.require(consecutive and current['validated'], 'stage-agent-validation-required')
    return target <= previous


def _save(run, protocol):
    run.configuration = {**run.configuration, KEY:protocol}
    run.save(update_fields=['configuration','updated'])


def _request(actor, data, kind):
    key = c.identifier(data['request_id'])
    run = c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.require(enabled(run),'stage-protocol-not-enabled')
    c.require(authority(actor,run),'stage-agent-authority-required',403)
    fingerprint = c.digest(data)
    previous = Event.objects.filter(run=run,kind=kind,data__request_id=key).first()
    if previous:
        c.require(previous.data['digest']==fingerprint,'stage-request-conflict')
        return run, key, fingerprint, previous.data['result']
    c.require(run.state in ('WORKING','FINALIZATION_PENDING','REVIEW_PENDING','ACCEPTED')
              and not run.suspension,'run-not-active')
    from .core.models import Maintenance
    c.require(not Maintenance.objects.filter(state__in=('PREPARED','INSTALLING')).exists(),'maintenance-in-progress')
    return run, key, fingerprint, None


def _description(data):
    value = data.get('text')
    c.require(isinstance(value,str) and 0 < len(value.strip()) <= 2000,'stage-agent-text-required',400)
    from .logging import redact
    return redact(value.strip())


def _start_checks(run, attempt, *, cleanup_qualification=False):
    from .core.run_evidence import qualified_operations

    ids = []
    reusable = {} if cleanup_qualification else qualified_operations(run)
    for rule in _plan(run).get('checks',[]):
        if rule['id'] in reusable:
            ids.append(reusable[rule['id']])
            continue
        executor = rule['executor']
        packet = {
            'project_id':run.project_id,'run_id':run.run_id,'session_id':run.session_id,
            'generation':run.generation,'request_id':f'STAGE-{run.pk}-{attempt}-{rule["id"]}',
            'kind':executor,'phase':'verification','argv':rule['argv'],
        }
        if executor == 'external':
            packet['adapter_id'] = rule['adapter_id']
        operation,_ = c.start_operation(run.actor,packet,cleanup_qualification=cleanup_qualification)
        ids.append(operation.pk)
    return ids


def _publication_parameters(run, data):
    from .session_delivery import delivery_behavior, delivery_version_selection, mandated_delivery_scope, publication_version
    from .stage_reservations import enabled as reservations_enabled

    mandated_scope, git_only = mandated_delivery_scope(run)
    scope = data.get('scope', mandated_scope or 'change')
    c.require(scope in ('change', 'project'), 'stage-delivery-scope-invalid', 400)
    c.require(not run.configuration.get('archive_retirement_cleanup') or scope == 'project'
              or (git_only and mandated_scope == 'change'),
              'archive-retirement-project-delivery-required')
    policy = _plan(run)
    behavior = delivery_behavior(run, scope, policy)
    version = publication_version(run, data.get('version'), behavior['preserve_version'])
    if not behavior['preserve_version'] and not GitDelivery.objects.filter(run=run, version=version).exists():
        delivery_version_selection(run.actor, run, version)
    target = policy.get('target_version')
    c.require(behavior['preserve_version'] or not target or target == version,
              'stage-delivery-version-divergent')
    return {'version': version, 'scope': scope, **behavior,
            'project_version_after_commit': reservations_enabled(run) and not behavior['preserve_version']}


def publication_passage(run, attempt, state='RUNNING'):
    from .stage_substeps import phase

    return phase(run, 'publication', 'publication-stage-' + str(attempt), state)


def _recovered_changelog(run, plan):
    from .publication_changelog import PATH
    from .run_recovery import APPLIED, RECONCILE_EXPIRED_WRITE

    receipt = Event.objects.filter(run=run, kind=APPLIED,
        data__proof__action=RECONCILE_EXPIRED_WRITE, data__proof__previous_stage=11,
    ).order_by('-pk').first()
    if receipt is None or plan['state'] != 'PENDING':
        return plan
    proof = receipt.data['proof']
    snapshot = proof['snapshots'].get(PATH, {})
    if 'draft_object' not in snapshot:
        return plan
    c.require(proof['head'] == plan.get('history_commit'), 'stage-write-recovery-preview-stale')
    old_change = proof.get('draft_change')
    if old_change and plan['change'] and old_change[1] == plan['change'][1]:
        plan = {**plan, 'change': old_change}
    return {**plan, 'recovery_draft_object': snapshot['draft_object']}


def _verify_recovered_changelog(run, plan):
    if 'recovery_draft_object' not in plan:
        return
    from .git_commit_remove import context
    from .publication_changelog import _source, git_blob
    from .publication_history import _journal_contains
    from .session_delivery import _git

    options, env = context(run.project)
    draft = git_blob(_git, run.project, options, env, plan['recovery_draft_object'], required=True)
    source = _source(run)
    c.require(source is not None and _journal_contains(draft, source),
              'stage-write-recovery-journal-incomplete')


def _reuse_changelog_draft(run, current, previous):
    from . import publication_changelog as journal

    if current.get('reconciliation_sha256'):
        return current
    if previous and current.get('history_commit') and current['history_commit'] != previous.get('history_commit'):
        return current

    if (not previous or current['state'] != 'PENDING' or previous.get('state') != 'PENDING'
            or (current['basis'] == previous.get('basis')
                and current.get('format_version') == previous.get('format_version'))
            or current['basis'][:3] != previous.get('basis', [])[:3]
            or bool(current['change']) != bool(previous.get('change'))
            or bool(current['heading']) != bool(previous.get('heading'))):
        return current
    try:
        journal.validate_source(run, previous)
    except c.Refused as error:
        if error.code not in ('changelog-file-missing', 'changelog-format-invalid',
                              'changelog-version-heading-invalid', 'changelog-change-entry-invalid',
                              'changelog-history-changed', 'changelog-refactoring-history-incomplete'):
            raise
        return current
    heading = previous['heading'][:2] + current['heading'][2:] if current['heading'] else None
    return {**previous, 'basis': current['basis'], 'sources': current['sources'],
            'format_version': current.get('format_version'),
            'source_count': current['source_count'], 'create': False, 'heading': heading,
            'artifact_publication': current.get('artifact_publication', False)}


def _open_publication(run, entry):
    from .publication_boundary import KEY as BOUNDARY, frozen, prepare
    from .stage_substeps import phase

    attempt = entry['attempt']
    cab = entry['cab']
    if 'version' not in cab:
        publication_passage(run, attempt, 'SKIPPED')
        entry['cab'] = {'state': 'NOT_REQUIRED'}
        return None
    if statistics_at_closure(run) and not frozen(run):
        prepare(run, publication=None)
    c.require(frozen(run), 'stage-statistics-not-started')
    reference = 'publication-stage-' + str(attempt)
    run.configuration = {**run.configuration, BOUNDARY: {
        **run.configuration[BOUNDARY], 'publication_ref': reference}}
    run.save(update_fields=['configuration', 'updated'])
    cab.update(state='QUEUED', reference=reference, source_revision=c.revision(run))
    phase_row = publication_passage(run, attempt)
    from .requested_effects import editable_delivery
    recovery = editable_delivery(run)
    if recovery is not None:
        cab.update(state='ADMITTED', delivery_id=recovery)
        return phase_row
    prior = GitDelivery.objects.filter(run=run, version=cab['version'], state='COMPLETED').first()
    if prior:
        same = _compatible_delivery(prior, cab)
        phase(run, 'publication', reference, 'COMPLETED' if same else 'FAILED',
              {'delivery_id': prior.pk, 'reused': same})
        cab['state'] = 'ADMITTED' if same else 'FAILED'
        if not same:
            cab['error'] = 'stage-publication-previous-receipt-stale'
    return phase_row


def complete_changelog(run, entry, note, parent):
    from . import publication_changelog as journal
    from .stage_actions import track_changelog

    plan = entry.get('changelog', {})
    c.require(journal.enabled(run) and entry['stage'] == 11 and plan.get('state') == 'PENDING',
              'changelog-action-not-pending')
    c.require(not plan['migration_required'] or isinstance(note, str) and note.strip(),
              'changelog-migration-evidence-required')
    journal.require_access(run, [journal.PATH])
    _verify_recovered_changelog(run, plan)
    proof = {**plan, 'state': 'COMPLETED', 'sha256': journal.validate_index(run, plan)}
    if plan['migration_required']:
        proof['migration_evidence'] = note
    entry = {**entry, 'changelog': proof, 'cab': dict(entry['cab'])}
    track_changelog(run, entry, parent)
    _open_publication(run, entry)
    protocol = run.configuration[KEY]
    _save(run, {**protocol, 'current': entry, 'active': {**protocol['active'], '11': entry}})
    return proof


def begin(actor, data):
    c.require({'project_id','run_id','request_id','stage','text'} <= set(data)
              <= {'project_id','run_id','request_id','stage','text','version','scope','restart','reservations'},'stage-begin-fields-invalid',400)
    from .preexisting_git import git_guard
    with git_guard(), transaction.atomic():
        return _begin(actor,data)


def _begin(actor, data):
    from . import ted_recipe

    run, key, fingerprint, prior = _request(actor,data,'stage-agent-started')
    if prior:
        return prior
    stage, description = data['stage'], _description(data)
    keys = keys_for(run)
    c.require(type(stage) is int and 1 <= stage <= len(keys),'run-stage-invalid',400)
    name = keys[stage-1]
    recipe = ted_recipe.enabled(run)
    if name == 'verification':
        from .ted_concurrent import private
        from .ted_host import state

        candidate = private(state(run))
        c.require(candidate if recipe else not candidate, 'ted-candidate-activation-required')
    if name == 'closure':
        from .git_workspaces import source_projection_issue

        issue = source_projection_issue(run, closing=True)
        c.require(issue is None, issue)
    from . import stage_reservations
    reservation_plan = stage_reservations.manifest(run, data)
    if recipe:
        c.require(reservation_plan is not None and not any(reservation_plan.values())
                  and not ({'version', 'scope'} & data.keys()), 'ted-recipe-stage-protected', 403)
        c.require(stage > 8 or not ted_recipe.sealed(run), 'ted-recipe-sealed', 409)
    if reservation_plan is not None:
        c.require(name not in ('publication', 'closure') or not reservation_plan['write_paths'],
                  'stage-sources-frozen', 403)
    if name in ('archival','statistics','cleanup','publication','closure'):
        from .ted_host import require_report
        require_report(run)
    c.require(name=='publication' or not ({'version','scope'} & set(data)),'stage-delivery-fields-invalid',400)
    protocol = run.configuration[KEY]
    waiting = protocol.get('waiting_reservations', {})
    if waiting.get('request_id') == key:
        c.require(waiting['digest'] == fingerprint, 'stage-request-conflict')
    previous = protocol.get('current')
    restart=data.get('restart',False)
    c.require(type(restart) is bool and (not restart or previous and previous['stage']==stage),'stage-restart-invalid',400)
    from .core import recovery_replay
    replay = run.configuration.get(recovery_replay.KEY)
    recovered_sources = None
    if replay:
        c.require(stage >= replay['admission']['stage'], 'recovery-replay-earlier-stage-protected', 409)
        c.require(reservation_plan is not None and not reservation_plan['write_paths'],
                  'recovery-replay-source-write-forbidden', 409)
        if stage == replay['admission']['stage']:
            recovered_sources = recovery_replay.implementation(run)
    revalidation=run.configuration.get('archive_revalidation') is True
    again = transition(previous,stage,restart=restart,revalidation=revalidation)
    if name == 'publication' and previous and previous['stage'] == 10 and keys[9] == 'cleanup':
        from .run_cleanup import inventory
        approved = previous.get('cab', {}).get('inventory', {})
        c.require(approved.get('digest') == inventory(run)['digest'], 'cleanup-inventory-changed')
    if not (revalidation or recipe) and name in ('implementation','verification','review','archival','statistics','vacant','cleanup','publication','closure'):
        from .version_skill import require_acknowledged
        require_acknowledged(run, closing=name == 'closure')
    active = dict(protocol.get('active', {}))
    if again:
        from .publication_boundary import frozen, reopen_for_remediation
        # Les requêtes anciennes restent consultables via leurs événements mais
        # ne valident plus les étapes à partir du point de reprise.
        c.require(not any(step['cab'].get('state')=='DISPATCHING' for step in active.values()),'stage-cab-dispatch-in-flight')
        publication=active.get('11',{}).get('cab',{})
        recovery = publication.get('before_effect_reconciliation')
        if recovery:
            c.require(stage <= recovery['resume_stage'], 'unstarted-delivery-requalification-required',
                      details={'stage': recovery['resume_stage'], 'delivery_id': recovery['delivery_id']})
        c.require(stage>11 or publication.get('state')!='UNKNOWN','stage-return-effects-protected')
        if stage <= 11 and (publication.get('state') in ('QUEUED', 'CHANGELOG_WAITING')
                            or publication.get('reused_delivery') and not active['11'].get('validated')):
            from .stage_substeps import cancel_publication_attempt
            cancel_publication_attempt(run, active['11']['attempt'])
        kept = {index:value for index,value in active.items() if int(index) < stage}
        if frozen(run) and stage <= (11 if statistics_at_closure(run) else number_for(run,'statistics')):
            from .phase_statistics import result_for
            c.require(result_for(run)['state'] not in ('PENDING','RUNNING','UNKNOWN')
                      and not GitDelivery.objects.filter(run=run,state__in=('PENDING','RUNNING','UNKNOWN')).exists(),
                      'stage-return-effects-protected')
            reopen_for_remediation(run,target=name)
            run.refresh_from_db()
        active = kept
    if restart:
        report=next((item for item in reports(run) if item['attempt']==previous['attempt']),None)
        c.require(not report or report['state'] not in ('RUNNING','PENDING','DISPATCHING','UNKNOWN'),
                  'stage-restart-effects-protected')
    from . import publication_changelog as journal
    changelog = None
    publication = None
    if name == 'publication' and not replay and _requires_delivery(run):
        publication = _publication_parameters(run, data)
        from .requested_effects import editable_delivery
        if publication['project_version_after_commit'] and editable_delivery(run) is None:
            resources = set(reservation_plan['resources'])
            resources.add(stage_reservations.project_version_resource(run))
            reservation_plan = {**reservation_plan, 'resources': sorted(resources)}
    if name == 'publication' and journal.enabled(run) and not (replay or recipe):
        from .session_delivery import planned_artifact_publication, version_policy
        has_delivery = _requires_delivery(run)
        current_version = version_policy(run)['current_version'] if has_delivery else ''
        publication = publication or {}
        previous_action = Event.objects.filter(run=run, kind='stage-agent-started',
                                                data__result__stage=11).order_by('-pk').first()
        previous_changelog = previous_action.data['result'].get('changelog') if previous_action else None
        changelog = journal.plan(run, publication.get('scope', 'change'),
                                 publication.get('version'), current_version,
                                 previous=previous_changelog,
                                 artifact_publication=planned_artifact_publication(run, publication))
        changelog = _recovered_changelog(run, changelog)
        if restart and previous and previous.get('stage') == 11:
            from .unborn_index_recovery import reuse_changelog
            from .undispatched_delivery_recovery import reuse_reconciled_changelog

            changelog = reuse_reconciled_changelog(run, previous, changelog)
            if changelog['state'] == 'PENDING':
                changelog = reuse_changelog(run, previous, changelog)
        changelog = _reuse_changelog_draft(run, changelog, previous_changelog)
        if changelog['state'] == 'PENDING':
            reservation_plan = {**reservation_plan, 'write_paths': [journal.PATH]}
    retry = stage_reservations.check_retry(run, previous, stage, restart, reservation_plan,
                                           recovered=recovered_sources)
    retry_files = retry if recovered_sources is None else None
    if recovered_sources is not None and retry:
        recovered_sources = {**recovered_sources, 'covered_expirations': retry}
    sequence = protocol.get('sequence', 0)
    dispensations = range(previous['stage'] + 1, stage) if revalidation and previous else range(0)
    attempt = sequence + len(dispensations) + 1
    if reservation_plan is not None:
        if not retry_files:
            stage_reservations.release(run, previous)
        try:
            with transaction.atomic():
                if retry_files:
                    stage_reservations.release(run, previous, retry_files=retry_files)
                reservation_plan = stage_reservations.acquire(
                    run, attempt, reservation_plan, key, changelog=changelog is not None,
                    retry_files=retry_files,
                )
        except c.Refused as error:
            if error.code not in stage_reservations.CONTENTION:
                raise
            waiting = {'state':'WAITING', 'stage':stage, 'attempt':attempt, 'reason':error.code}
            restored = run.configuration[KEY]
            _save(run, {**restored, 'waiting_reservations':{
                'request_id':key, 'digest':fingerprint, 'result':waiting}})
            return waiting
        if retry_files:
            c.event(run, 'stage-write-reservations-reacquired', {
                'stage': stage, 'attempt': attempt, 'previous_attempt': previous['attempt'],
                'reacquired': [path for path, observed in retry_files.items() if observed is not None],
                'withdrawn': [path for path, observed in retry_files.items() if observed is None],
                'write_paths': reservation_plan['write_paths'],
            })
    if dispensations:
        validate_profile_dispensations(run, dispensations, active, sequence, key)
    if previous and (previous['stage'] != stage or again):
        old = ChangeStageIteration.objects.filter(run=run,stage__key=keys[previous['stage']-1],
            parent__isnull=True,asynchronous=False,ended_at__isnull=True).first()
        if old:
            finish_iteration(old,timezone.now(),'stage-returned' if again else 'stage-transition',
                             state='CANCELLED' if again else 'COMPLETED')
    # Clôture reste ouverte jusqu’au sceau CAB pour mesurer son exécution.
    run.stage=stage
    run.phase=name.replace('-','_').upper()
    if run.state == 'ACCEPTED' or run.state == 'REVIEW_PENDING' and stage < 12:
        run.state='WORKING'
    run.save(update_fields=['stage','phase','state','updated'])
    entry={'stage':stage,'attempt':attempt,'validated':False,'cab':{'state':'NOT_REQUIRED'}}
    if reservation_plan is not None:
        entry['reservations'] = reservation_plan
    active[str(stage)] = entry
    updated={**protocol,'sequence':attempt,'active':active,'current':entry}
    updated.pop('waiting_reservations', None)
    _save(run,updated)
    c.event(run,'run-progress',{'stage':stage,'phase':run.phase})
    phase_row = None
    if recovered_sources is not None and name != 'publication':
        entry['cab'] = {'state':'COMPLETED','recovered_sources':recovered_sources}
    if name == 'version-skill':
        from .version_skill import preserve, rule
        if rule(run)['mode'] == 'preserve':
            entry['cab'] = {'state': 'COMPLETED', 'retained_version': preserve(run)}
    elif name == 'verification':
        from .git_workspaces import refresh_baseline
        refresh_baseline(run)
        ids = _start_checks(run,attempt)
        if ids:
            entry['cab']={'state':'ADMITTED','operations':ids}
    elif name == 'archival' and not recipe and _plan(run).get('checks'):
        entry['cab']={'state':'ARCHIVE_WAITING'}
        from .core.models import GitSessionIndex
        if _requires_delivery(run) or GitSessionIndex.objects.filter(
                change_id=run.change_record_id, session_id=run.coding_session_id,
                state__in=('OPEN', 'PENDING')).exists():
            from .archive_publication import inspect_source
            previous_archive = protocol.get('active', {}).get('9', {})
            entry['archive_source'] = inspect_source(run) or previous_archive.get('archive_source', {})
    elif name == 'cleanup':
        entry['cab'] = _cleanup(run, attempt)
    elif name == 'statistics':
        from .publication_boundary import prepare
        marker=prepare(run,commit_reports=_requires_delivery(run),publication=None)
        entry['cab']={'state':'ADMITTED','statistics_job':marker['statistics_job']}
    elif name == 'publication':
        from .session_delivery import git_only_scope
        if not _requires_delivery(run):
            c.require(not git_only_scope(run), 'session-delivery-not-authorized', 403)
        if replay:
            delivered = replay['admission']['delivery']
            c.require(not ({'version','scope'} & set(data)), 'recovery-replay-publication-already-selected', 400)
            entry['cab'] = recovery_replay.attach_publication(run, attempt)
            phase_row = publication_passage(run, attempt)
            c.event(run,'stage-recovery-publication-attested',
                    {'attempt':attempt,'delivery_id':delivered['delivery_id'],'recovery_run':delivered['recovery_run']})
        elif changelog is not None:
            from .stage_actions import track_changelog
            journal.record_refactoring_baseline(run, changelog)
            entry['changelog'] = changelog
            phase_row = publication_passage(run, attempt)
            track_changelog(run, entry, phase_row)
        if not replay:
            entry['cab'] = publication if publication is not None else (
                _publication_parameters(run, data) if _requires_delivery(run) else {})
            if changelog and changelog['state'] == 'PENDING':
                entry['cab']['state'] = journal.WAITING
                if changelog['create']:
                    journal.initialize(run)
            else:
                phase_row = _open_publication(run, entry)
    from .stage_telemetry import confirmation_roles, open_tracking
    row=phase_row or ChangeStageIteration.objects.filter(run=run,stage__key=name,parent__isnull=True,
        asynchronous=False,started_at__isnull=False,ended_at__isnull=True).first()
    telemetry = {}
    if row:
        if name != 'closure' and not row.asynchronous:
            row.description=description
            row.description_source='agent'
            row.save(update_fields=['description','description_source'])
        telemetry = open_tracking(run, row, attempt, key)
        if telemetry:
            entry['token_tracking_passage'] = row.pk
    _save(run,updated)
    result={'text':f'{"Retour" if again else "Début"} à l’étape {stage}/{len(keys)} — {LABELS[name]}. {description}',
            'stage':stage,'attempt':attempt,'cab':dict(entry['cab']),'reports':reports(run)}
    if reservation_plan is not None:
        result['reservations'] = {field: reservation_plan[field] for field in ('write_paths', 'resources')}
    if changelog is not None:
        result['changelog'] = changelog
    roles = confirmation_roles(run)
    if roles:
        result['telemetry_required'] = list(roles)
    if telemetry:
        result['telemetry'] = telemetry
    c.event(run,'stage-agent-started',{'request_id':key,'digest':fingerprint,'actor':actor.pk,'result':result})
    return result


def reports(run):
    result=[]
    protocol=run.configuration.get(KEY,{})
    for step in protocol.get('active',{}).values():
        cab=step.get('cab',{})
        admission=cab.get('state')
        state=admission
        details={}
        if 'cleanup' in cab:
            details = {k: cab[k] for k in ('reason', 'banks', 'workshop', 'inventory') if k in cab}
        elif 'operations' in cab:
            ops=list(Operation.objects.filter(run=run,pk__in=cab['operations']).order_by('pk'))
            fresh=[op for op in ops if op.state=='COMPLETED' and op.receipt.get('exit_code')==0]
            state=('COMPLETED' if len(fresh)==len(cab['operations']) else 'UNKNOWN' if any(op.state=='UNKNOWN' for op in ops)
                   else 'FAILED' if len(ops)!=len(cab['operations']) or any(op.state in c.TERMINAL and op not in fresh for op in ops)
                   else 'RUNNING')
            details={'operations':[{'request_id':op.request_id,'state':op.state,'exit_code':op.receipt.get('exit_code'),
                                    'receipt_digest':op.receipt_digest or None} for op in ops]}
        elif 'statistics_job' in cab:
            from .phase_statistics import result_for
            observed=result_for(run)
            state=observed['state']
            if state=='COMPLETED' and not observed.get('verified'):
                state='FAILED'
            details={'statistics_job':cab['statistics_job'],'receipt_digest':observed.get('receipt_digest')}
        elif 'retained_version' in cab:
            details = {'retained_version': cab['retained_version']}
        elif 'reused_delivery' in cab:
            details = {key:cab[key] for key in ('delivery_id','version','reused_delivery')}
        elif 'recovered_sources' in cab:
            details = {'recovered_sources':cab['recovered_sources']}
        elif admission != 'CHANGELOG_WAITING' and 'version' in cab:
            row=GitDelivery.objects.filter(run=run,version=cab['version']).first()
            if row and not _compatible_delivery(row, cab):
                state='UNKNOWN' if admission=='UNKNOWN' else 'FAILED'
                details={'error':'stage-publication-source-changed','version':row.version}
            elif row:
                state=row.state
                details={'delivery_id':row.pk,'version':row.version,
                         'steps':list(row.steps.order_by('pk').values('key','state'))}
            else:
                details={k:cab[k] for k in ('version','error','recovery_state','recovery_reason') if k in cab}
        if 'changelog' in step:
            details['changelog'] = step['changelog']['state']
        if admission != 'NOT_REQUIRED':
            result.append({'stage':step['stage'],'attempt':step['attempt'],'state':state,**details})
    return result


def close_missing(run):
    if not enabled(run):
        return []
    protocol=run.configuration[KEY]
    current=protocol.get('current',{})
    required=REVALIDATION_STAGES[:-1] if run.configuration.get('archive_revalidation') else range(1,12)
    missing=[f'stage:{number}:agent-validation-required' for number in required
             if not protocol.get('active',{}).get(str(number),{}).get('validated')]
    if current.get('stage') != 12 or not current.get('validated'):
        missing.append('stage:12:agent-validation-required')
    if current.get('stage') == 12:
        from .git_workspaces import source_projection_issue

        issue = source_projection_issue(run, closing=True)
        if issue:
            missing.append(issue)
    missing.extend(f'stage:{item["stage"]}:cab-return:{str(item["state"]).lower()}' for item in reports(run)
                   if item['state']!='COMPLETED')
    return missing


def requalify_retirement(run, attempt):
    from .run_cleanup import require_retirement_qualification
    from .resource_reservations import resource_guard

    resource_guard()
    require_retirement_qualification(run)
    prepared = Event.objects.filter(
        run=run, kind='stage-action-declared', data__result__attempt=attempt,
        data__result__action='preparer-requalification',
    ).order_by('-pk').first()
    c.require(prepared and prepared.data['result']['source_revision'] == c.revision(run),
              'cleanup-retirement-qualification-preparation-required')
    return _start_checks(run, attempt, cleanup_qualification=True)


def _cleanup(run, attempt):
    from .run_cleanup import execute
    try:
        result = execute(run, attempt)
    except c.Refused as error:
        result = {'state': 'PENDING', 'reason': error.code}
    except OSError:
        result = {'state': 'PENDING', 'reason': 'cleanup-workshop-unavailable'}
    return {'cleanup': True, **result}


def validate(actor, data):
    from .preexisting_git import git_guard
    with git_guard(), transaction.atomic():
        return _validate(actor, data)


def _validate(actor, data):
    from . import ted_recipe

    c.require(set(data)=={'project_id','run_id','request_id','attempt','text'},'stage-validation-fields-invalid',400)
    run,key,fingerprint,prior=_request(actor,data,'stage-agent-validated')
    if prior:
        return prior
    description=_description(data)
    protocol=run.configuration[KEY]
    current=protocol.get('current')
    c.require(current and type(data['attempt']) is int and current['attempt']==data['attempt']
              and not current['validated'],'stage-attempt-not-current')
    from . import stage_reservations
    paths = current.get('reservations', {}).get('write_paths', [])
    if stage_reservations.enabled(run) and paths:
        from .resource_reservations import resource_guard, return_idle_files
        resource_guard()
        return_idle_files(timezone.now(), run.project, paths)
        recovery = stage_reservations.recovery_status(run, current)
        if recovery:
            return {'validated':False,'stage':current['stage'],'attempt':current['attempt'],
                    'missing':['stage-write-retry-required' if recovery['state']=='RETRY_REQUIRED'
                               else 'stage-write-recovery-protected'],
                    'write_recovery':recovery,'reports':reports(run)}
    name=keys_for(run)[current['stage']-1]
    from .stage_telemetry import confirmation_roles, confirmed_roles, tracking_view
    roles = confirmation_roles(run)
    if roles:
        confirmed = confirmed_roles(run, current['attempt'])
        missing = [f'stage:{current["stage"]}:telemetry-required:{role}' for role in roles if role not in confirmed]
        if missing:
            return {'validated':False,'stage':current['stage'],'attempt':current['attempt'],
                    'missing':missing,'reports':reports(run)}
    if name=='initialization' and protocol.get('mandate_confirmation'):
        from .stage_actions import mandates_validated
        if not mandates_validated(run,current['attempt']):
            return {'validated':False,'stage':1,'attempt':current['attempt'],
                    'missing':['stage:1:mandate-confirmation-required'],'reports':reports(run)}
    if name == 'initialization' and run.configuration.get('refactoring'):
        from .core.change_refactoring import EVENT
        if not Event.objects.filter(pk=run.configuration.get('refactoring_reset'), run=run,
                                    kind=EVENT, data__state='COMPLETED').exists():
            return {'validated':False, 'stage':1, 'attempt':current['attempt'],
                    'missing':['stage:1:refactoring-reset-required'], 'reports':reports(run)}
    if name=='initialization':
        from .git_workspaces import view, worktree_required
        from .ted_host import require_preflight
        require_preflight(run)
        if worktree_required(run) and view(run)['state'] != 'PREPARED':
            return {'validated':False,'stage':1,'attempt':current['attempt'],
                    'missing':['stage:1:git-worktree-required'],'reports':reports(run)}
    if name=='review':
        from .ted_host import require_report

        if ted_recipe.enabled(run):
            ted_recipe.seal(run)
        else:
            require_report(run)
    if name=='version-skill':
        from .version_skill import require_acknowledged
        require_acknowledged(run)
    if name=='archival' and not ted_recipe.enabled(run):
        from .core.run_lifecycle import archive_state
        archive_state(run)
        if current['cab']['state']=='ARCHIVE_WAITING':
            _archive_checks(run)
            run.refresh_from_db()
            protocol=run.configuration[KEY];current=protocol['current']
    if name == 'cleanup':
        from .run_cleanup import reviewed
        cab = _cleanup(run, current['attempt'])
        current = {**current, 'cab': cab}
        protocol = {**protocol, 'current': current, 'active': {**protocol['active'], '10': current}}
        _save(run, protocol)
        if cab['state'] == 'COMPLETED' and not run.configuration.get('archive_revalidation'):
            inventory = cab['inventory']
            if not inventory['available'] or not reviewed(run, current['attempt'], inventory['digest']):
                return {'validated': False, 'stage': 10, 'attempt': current['attempt'],
                        'missing': ['stage:10:inventory-review-required'], 'reports': reports(run)}
    report=next((item for item in reports(run) if item['attempt']==current['attempt']),None)
    if report and report['state']!='COMPLETED':
        return {'validated':False,'stage':current['stage'],'attempt':current['attempt'],
                'missing':[f'stage:{current["stage"]}:cab-return:{report["state"].lower()}'],'reports':reports(run)}
    if name == 'publication':
        from .git_workspaces import source_projection_issue

        issue = source_projection_issue(run)
        if issue:
            return {'validated':False,'stage':current['stage'],'attempt':current['attempt'],
                    'missing':[issue],'reports':reports(run)}
    if current['cab'].get('operations'):
        revision=c.revision(run)
        from .core.run_evidence import qualified_operations
        stale = set(Operation.objects.filter(run=run, pk__in=current['cab']['operations'])
                    .exclude(source_revision=revision).values_list('pk', flat=True))
        c.require(not stale or stale <= set(qualified_operations(run, revision).values()),
                  'stage-verification-source-changed')
    if name=='closure':
        from .core.archive_retirement import scoped_projection_pending
        if scoped_projection_pending(run):
            return {'validated':False,'stage':12,'missing':['archive-retirement-sgs-reconciliation-required'],
                    'reports':reports(run)}
        from .core.run_finalization import dossier
        plan=FinalizationPlan.objects.get(run=run)
        missing=[item for item in dossier(run,plan)['missing'] if item!='stage:12:agent-validation-required']
        if missing:
            return {'validated':False,'stage':12,'missing':missing,'reports':reports(run)}
    if name == 'closure':
        from .closure_requalification import clean
        clean(run, current)
    old=ChangeStageIteration.objects.filter(run=run,stage__key=name,parent__isnull=True,
            asynchronous=False,ended_at__isnull=True).first()
    if old and name=='implementation' and run.actor.agent in ('codex','codex-cli','opencode'):
        from .stage_telemetry import require_implementation_tokens
        if not require_implementation_tokens(run,old,timezone.now()):
            return {'validated':False,'stage':current['stage'],'attempt':current['attempt'],
                    'missing':['stage:implementation:native-tokens-required'],'reports':reports(run)}
    if old and name!='closure':
        if name == 'vacant':
            old.receipt = {**old.receipt, 'without_effect': True, 'reason': 'vacant-stage'}
            old.save(update_fields=['receipt'])
        finish_iteration(old, timezone.now(), 'agent-validated')
    if name == 'publication' and current['cab'].get('reused_delivery'):
        publication_passage(run, current['attempt'], 'COMPLETED')
    current={**current,'validated':True}
    active={**protocol['active'],str(current['stage']):current}
    _save(run,{**protocol,'active':active,'current':current})
    result={'validated':True,'stage':current['stage'],'attempt':current['attempt'],
            'text':f'Étape {current["stage"]} validée par l’agent. {description}','reports':reports(run)}
    if current.get('token_tracking_passage'):
        tracking = ChangeStageIteration.objects.get(run=run, pk=current['token_tracking_passage'])
        result['telemetry'] = tracking_view(tracking, tracking.time_projection)
    if name=='closure' and statistics_at_closure(run):
        result['native_end_required']=True
        result['text']+=' Terminer le tour de codage pour que CAB collecte la télémétrie et clôture le RUN.'
    c.event(run,'stage-agent-validated',{'request_id':key,'digest':fingerprint,'actor':actor.pk,'result':result})
    return result


def status(actor,data):
    run=c.run_scope(actor,data['run_id'],data['project_id'],owner=False)
    result = view(run)
    entry = (result or {}).get('current') or {}
    plan = entry.get('changelog', {})
    if plan.get('state') == 'PENDING':
        from .publication_changelog import review_source
        result['changelog_review'] = review_source(run, plan)
    return result


def view(run):
    if not enabled(run):
        return None
    protocol=run.configuration[KEY]
    current = protocol.get('current')
    result = {'current':current,'reports':reports(run)}
    from .stage_reservations import recovery_status
    recovery = recovery_status(run, current)
    if recovery:
        result['write_recovery'] = recovery
    if run.configuration.get('git_at_publication') and current and current['stage'] == 11:
        from .session_git import pending_publication_paths
        result['publication_index_paths'] = pending_publication_paths(run)
    if protocol.get('waiting_reservations'):
        result['waiting_reservations'] = protocol['waiting_reservations']['result']
    from .stage_telemetry import confirmation_roles, confirmed_roles, tracking_view
    roles = confirmation_roles(run)
    if current and roles:
        confirmed = confirmed_roles(run, current['attempt'])
        result['telemetry'] = {role:'CONFIRMED' if role in confirmed else 'PENDING' for role in roles}
    if current and current.get('token_tracking_passage'):
        row = ChangeStageIteration.objects.filter(run=run, pk=current['token_tracking_passage']).first()
        if row:
            result['telemetry'] = tracking_view(row, row.time_projection)
    return result


def _set_publication(run, attempt, state, **details):
    protocol=run.configuration[KEY]
    step=protocol['active'].get('11')
    if not step or step['attempt']!=attempt:
        return
    step={**step,'cab':{**step['cab'],'state':state,**details}}
    active={**protocol['active'],'11':step}
    current=step if protocol.get('current',{}).get('attempt')==attempt else protocol['current']
    _save(run,{**protocol,'active':active,'current':current})
    if state in ('FAILED','UNKNOWN'):
        from .stage_substeps import phase
        phase(run,'publication',step['cab']['reference'],state,details)
    c.event(run,'stage-cab-publication-'+state.lower(),{'attempt':attempt,'reference':step['cab']['reference'],**details})


def _publication_snapshot(run, cab, *, legacy_reports=False, historical_index_digest=None):
    from .core.models import GitSessionIndex
    from .session_delivery import (delivery_preflight, delivery_release_policy, preflight_commit,
                                   publication_report_options, publishes_artifacts)

    revision=c.revision(run)
    c.require(revision==cab['source_revision'],'stage-publication-source-changed')
    index=GitSessionIndex.objects.filter(change_id=run.change_record_id,session_id=run.coding_session_id,state='OPEN').first()
    c.require(index is not None,'session-delivery-index-invalid')
    from .session_git import delivery_files
    reservations=delivery_files(index)
    c.require(reservations,'session-git-reservation-required')
    report_options = {'include_reports': True} if legacy_reports else publication_report_options(run)
    git=preflight_commit(run.project,index,cab['version'],reservations,
                         complete=cab['scope']=='project',without_tag=cab.get('preserve_version',False),
                         **report_options)
    from .publication_changelog import require_artifact_publication, require_publication
    entry = run.configuration[KEY]['active'].get('11')
    require_publication(run, entry, git['paths'])
    release_policy = delivery_release_policy(run, cab['version'])
    plan=delivery_preflight(run.project,cab['version'],git_only=cab.get('git_only',False),
                            defer_releases=bool(release_policy and release_policy.data.get('defer_releases') is True),
                            preserve_version=cab.get('preserve_version',False),
                            allow_current_version=cab.get('project_version_after_commit',False))
    require_artifact_publication(entry, publishes_artifacts(plan))
    if historical_index_digest is not None:
        # Reconstituer la projection attestée sans modifier le fichier d’index.
        git = {**git, 'index_digest': historical_index_digest}
    return {'revision':revision,'head':git['head'],'index':index.pk,'index_sha256':git['index_digest'],
            'git_sha256':c.digest(git),'reservations_sha256':c.digest(reservations),
            'delivery_sha256':c.digest(plan),'remote_heads':{forge['name']:forge['remote'] for forge in plan['forges']}}


def _compatible_delivery(row, cab):
    return (row.plan.get('source_revision') == cab['source_revision'] and row.plan.get('scope') == cab['scope']
            and all(row.plan.get(key, False) == cab.get(key, False) for key in ('git_only', 'preserve_version')))


def _publication_effects_absent(run, cab, dispatch):
    from .core.models import GitSessionEffect, Lease, ProjectArtifactBuild, ProjectForgeArtifactPublication, TerminalGitCommit

    project=run.project_id
    active=('PENDING','RUNNING','UNKNOWN','PARTIAL')
    version = Q() if cab.get('preserve_version') else Q(version=cab['version'])
    release_version = Q() if cab.get('preserve_version') else Q(plan__version=cab['version'])|Q(receipt__version=cab['version'])
    return (c.no_pending(run)
            and not Lease.objects.filter(run__project_id=project,state='HELD').exists()
            and not GitDelivery.objects.filter(project_id=project).filter(
                Q(run=run)|version|Q(state__in=active)|Q(created__gte=dispatch.created)).exists()
            and not GitSessionEffect.objects.filter(run__project_id=project).filter(
                Q(state__in=('INTENT','RUNNING','UNKNOWN'))|Q(created__gte=dispatch.created)).exists()
            and not TerminalGitCommit.objects.filter(run=run).exists()
            and not ProjectArtifactBuild.objects.filter(project_id=project).filter(
                version|Q(state__in=active)|Q(created__gte=dispatch.created)).exists()
            and not ProjectForgeArtifactPublication.objects.filter(project_id=project).filter(
                release_version|Q(state__in=active)|Q(created__gte=dispatch.created)).exists())


def _recover_publication(run_id):
    from .connector_process import alive
    from .core.models import Maintenance
    from .preexisting_git import git_guard
    from .publication_boundary import KEY as BOUNDARY
    from .stage_substeps import phase

    with git_guard(),transaction.atomic():
        run=Run.objects.select_for_update().get(pk=run_id)
        step=run.configuration[KEY].get('current',{})
        cab=step.get('cab',{})
        if step.get('stage')!=11 or cab.get('state') not in ('DISPATCHING','UNKNOWN'):
            return
        if cab['state']=='DISPATCHING' and alive(cab.get('executor') or {}):
            return
        attempt=step['attempt']
        row=GitDelivery.objects.filter(run=run,version=cab['version']).first()
        if row and _compatible_delivery(row,cab):
            _set_publication(run,attempt,'ADMITTED',delivery_id=row.pk)
            return
        if cab['state']=='DISPATCHING':
            _set_publication(run,attempt,'UNKNOWN',error='stage-publication-dispatcher-stopped',execution_finished=True)
            cab=run.configuration[KEY]['current']['cab']
        retry_count=cab.get('retry_count',int(cab.get('recovery_state')=='RETRIED'))
        deadlock=cab.get('sqlstate')==DEADLOCK_SQLSTATE
        limit=MAX_DEADLOCK_RETRIES if deadlock else 1
        if (row or not statistics_at_closure(run) or not cab.get('execution_finished')
                or not cab.get('admission_snapshot') or cab.get('recovery_state')=='PROTECTED' or retry_count>=limit
                or run.state not in ('WORKING','FINALIZATION_PENDING') or run.suspension
                or Maintenance.objects.filter(state__in=('PREPARED','INSTALLING')).exists()):
            return
        events=Event.objects.filter(run=run,data__attempt=attempt,data__reference=cab['reference'])
        dispatch=events.filter(kind='stage-cab-publication-dispatching').last()
        unknown=events.filter(kind='stage-cab-publication-unknown').last()
        reason='stage-publication-evidence-incomplete'
        if (dispatch and unknown and dispatch.pk<unknown.pk
                and dispatch.data.get('admission_snapshot')==cab['admission_snapshot']
                and unknown.data.get('execution_finished') is True):
            reason='stage-publication-effect-protected'
            if _publication_effects_absent(run,cab,dispatch):
                try:
                    with transaction.atomic():
                        snapshot=_publication_snapshot(run,cab)
                except Exception as error:
                    # Le prévol peut inclure le système de fichiers et des forges indisponibles.
                    reason=error.code if isinstance(error,c.Refused) else type(error).__name__
                else:
                    reason=None if snapshot==cab['admission_snapshot'] else 'stage-publication-proof-divergent'
        if reason:
            _set_publication(run,attempt,'UNKNOWN',error=cab['error'],recovery_state='PROTECTED',recovery_reason=reason)
            return
        retry_count+=1
        reference=f'publication-stage-{attempt}-retry-{retry_count}'
        retry_after=timezone.now().timestamp()+(2**retry_count if deadlock else 0)
        proof={'attempt':attempt,'version':cab['version'],'scope':cab['scope'],'state':'FAILED_NO_EFFECTS',
               'original_event_id':unknown.pk,'original_receipt_digest':c.digest(unknown.data),
               'dispatch_event_id':dispatch.pk,'snapshot':snapshot,'reference':reference,'retry_after':retry_after}
        c.event(run,'stage-cab-publication-reconciled-no-effects',proof)
        original=phase(run,'publication',cab['reference'],'UNKNOWN')
        if original:
            finish_iteration(original,timezone.now(),'admission-reconciled-no-effects',state='UNKNOWN')
        run.configuration={**run.configuration,BOUNDARY:{**run.configuration[BOUNDARY],'publication_ref':reference}}
        _set_publication(run,attempt,'QUEUED',reference=reference,admission_snapshot=None,execution_finished=False,
                         executor=None,error=None,sqlstate=None,recovery_state='RETRIED',recovery_snapshot=snapshot,
                         retry_count=retry_count,retry_after=retry_after,
                         original_receipt_digest=proof['original_receipt_digest'])
        phase(run,'publication',reference,'RUNNING')


def _archive_checks(run):
    from .core.run_lifecycle import archive_state
    protocol=run.configuration[KEY];current=protocol.get('current')
    if not current or current['stage']!=9 or current['cab'].get('state')!='ARCHIVE_WAITING':
        return
    try:
        archive, _ = archive_state(run)
    except c.Refused:
        return
    if current.get('archive_source'):
        from .archive_publication import record_moves
        record_moves(run, current['archive_source'], archive)
    old='openspec/changes/'+run.change
    paths = set(run.mandate['paths'])
    old_paths = {path for path in paths if path == old or path.startswith(old+'/')}
    if old_paths:
        relocated = next((record['paths'] for record in run.mandate.get('archive_reconciliations', [])
                          if record['archive_path'] == archive), {})
        if any(relocated.get(path) != archive+path[len(old):] or relocated[path] not in paths
               for path in old_paths):
            return
    ids = _start_checks(run, current['attempt'])
    current={**current,'cab':{'state':'ADMITTED','operations':ids}}
    _save(run,{**protocol,'current':current,'active':{**protocol['active'],'9':current}})
    c.event(run,'stage-archive-checks-admitted',{'attempt':current['attempt'],'operations':ids})


def start_queued_publication(run_id):
    from .connector_process import identity
    from .core.connectors import publication_connectors
    from .core.models import Maintenance
    from .preexisting_git import git_guard
    from .session_delivery import start_delivery, publication_retry

    with git_guard(),transaction.atomic():
        run=Run.objects.select_for_update().get(pk=run_id)
        if run.state not in ('WORKING','FINALIZATION_PENDING') or run.suspension or Maintenance.objects.filter(state__in=('PREPARED','INSTALLING')).exists():
            return
        step=run.configuration[KEY].get('active',{}).get('11')
        if not step or step['cab'].get('state')!='QUEUED' or not c.no_pending(run):
            return
        if run.configuration.get('git_at_publication'):
            from .session_git import pending_publication_paths
            if pending_publication_paths(run):
                return
        cab=step['cab']
        if cab.get('retry_after',0)>timezone.now().timestamp():
            return
        prior=GitDelivery.objects.filter(run=run,version=cab['version']).first()
        if prior and not (publication_retry(prior) and prior.plan['publication_ref'] != cab['reference']):
            if _compatible_delivery(prior,cab):
                _set_publication(run,step['attempt'],'ADMITTED',delivery_id=prior.pk)
            else:
                _set_publication(run,step['attempt'],'UNKNOWN',error='stage-publication-source-changed')
            return
        revision=c.revision(run)
        if revision != cab['source_revision']:
            _set_publication(run,step['attempt'],'FAILED',error='stage-publication-source-changed')
            return
        if not Operation.objects.filter(run=run,state='COMPLETED',source_revision=revision,receipt__exit_code=0).exists():
            from .core.run_evidence import all_checks_qualified
            if not all_checks_qualified(run, revision):
                return
        usable = publication_connectors(run)
        if len(usable)!=1:
            return
        if run.actor.agent in ('codex','codex-cli'):
            try:
                source=c.resolve_native(run.actor,run.project,run.session_id,{'codex_home':run.mandate.get('native_source_home','')},run=run)
            except c.Refused as error:
                _set_publication(run,step['attempt'],'FAILED',error=error.code)
                return
            if source!=run.mandate.get('native_source'):
                _set_publication(run,step['attempt'],'FAILED',error='native-source-resume-required')
                return
        # Intent durable avant les appels natifs ; aucune réémission sur un arrêt.
        import threading
        executor=identity(threading.get_native_id())
        if executor is None:
            return
        snapshot=None
        if statistics_at_closure(run):
            try:
                with transaction.atomic():
                    snapshot=_publication_snapshot(run,cab)
            except Exception as error:
                c.event(run,'stage-cab-publication-snapshot-unavailable',{
                    'attempt':step['attempt'],'reference':cab['reference'],
                    'reason':error.code if isinstance(error,c.Refused) else type(error).__name__})
        if cab.get('recovery_state')=='RETRIED' and snapshot!=cab['recovery_snapshot']:
            _set_publication(run,step['attempt'],'UNKNOWN',error='stage-publication-proof-divergent',recovery_state='PROTECTED')
            return
        _set_publication(run,step['attempt'],'DISPATCHING',executor=executor,admission_snapshot=snapshot)
    try:
        start_delivery(run.actor,run,cab['version'],next(iter(usable)),complete=cab['scope']=='project',stage_authorized=True)
    except c.Refused as error:
        state,details=('UNKNOWN' if any(word in error.code for word in ('unknown','uncertain','unconfirmed')) else 'FAILED'),{'error':error.code}
        from .run_recovery import CANDIDATE_REFUSALS
        if cab['scope'] == 'project' and error.code in CANDIDATE_REFUSALS:
            details['candidate_refusal'] = error.details or {}
    except Exception as error:
        cause=error.__cause__
        sqlstate=getattr(cause,'sqlstate',None) or getattr(cause,'pgcode',None)
        state,details='UNKNOWN',{'error':'stage-publication-outcome-unconfirmed','failure_type':type(error).__name__}
        if sqlstate==DEADLOCK_SQLSTATE:details['sqlstate']=sqlstate
    else:
        state,details='ADMITTED',{}
    with transaction.atomic():
        current=Run.objects.select_for_update().get(pk=run.pk)
        _set_publication(current,step['attempt'],state,execution_finished=True,**details)


def dispatch():
    from .session_delivery import dispatch_waiting

    dispatch_waiting()
    pending=Run.objects.filter(state__in=('WORKING','FINALIZATION_PENDING'),
        configuration__stage_protocol__current__cab__state__in=('DISPATCHING','UNKNOWN'))
    for pk in pending.values_list('pk',flat=True):
        _recover_publication(pk)
    for pk in Run.objects.filter(state__in=('WORKING','FINALIZATION_PENDING'),suspension='',
            configuration__stage_protocol__current__cab__state='ARCHIVE_WAITING').values_list('pk',flat=True)[:10]:
        with transaction.atomic():
            _archive_checks(Run.objects.select_for_update().get(pk=pk))
    for pk in Run.objects.filter(state__in=('WORKING','FINALIZATION_PENDING'),
            configuration__stage_protocol__current__cab__state='QUEUED').values_list('pk',flat=True)[:10]:
        start_queued_publication(pk)
