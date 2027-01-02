"""Évaluation commune aux commandes, à l'interface et au worker ; aucun rejeu."""
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from django.db import transaction
from . import commands as c,historical,monitor
from .models import Change,Event,GitSessionIndex,Lease,Maintenance,MeasurementPeriod,Run,SessionArchive
from cab_platform.preexisting_git import git_guard
from cab_platform.statistics_documents import read_source


ARCHIVE_INDEX_OPEN = 'session-archive-index-open'
ARCHIVE_WORKTREE_PENDING = 'session-worktree-retirement-pending'


def active_change(run):
    c.identifier(run.change)
    from cab_platform.git_workspaces import source_root
    return c.safe_path(source_root(run),'openspec/changes/'+run.change,exists=False)


def require_closed_change(run):
    if run.mode != 'service':
        c.require(not active_change(run).exists(),'change-still-open')


def archive_state(run):
    from cab_platform.git_workspaces import source_project
    project = source_project(run)
    root=Path(project.root);active=active_change(run)
    c.require(not active.exists(),'change-still-open')
    candidates=list((root/'openspec/changes/archive').glob('????-??-??-'+run.change))
    c.require(len(candidates)==1,'archive-missing-or-ambiguous')
    path=c.safe_path(root,str(candidates[0].relative_to(root)))
    try:date.fromisoformat(path.name[:10])
    except ValueError:raise c.Refused('archive-date-invalid') from None
    proposal,_=read_source(root,path/'proposal.md',1024*1024)
    c.require(proposal.strip(),'archive-proposal-missing')
    observed=monitor.observe_tasks(SimpleNamespace(project=project,identifier=run.change,source_path=str(path.relative_to(root))+'/tasks.md'))
    if run.configuration.get('archive_revalidation'):
        tasks=c.safe_path(root,str(path.relative_to(root))+'/tasks.md')
        c.require(tasks.is_file(),'archive-tasks-missing')
    else:
        c.require(observed.get('source_state')=='archived' and observed.get('tasks_total',0)>0
                  and observed['tasks_done']==observed['tasks_total'],'archive-tasks-incomplete')
    return str(path.relative_to(root)),observed


def closed_change_issue(run):
    """Contrôler les archives présentes, y compris celles des RUN importés."""
    if run.mode=='service' or not run.change:return None
    try:
        require_closed_change(run)
        parent=Path(run.project.root)/'openspec/changes/archive'
        if any(parent.glob('????-??-??-'+run.change)):
            archive_state(run)
    except (c.Refused,OSError,ValueError) as error:
        return getattr(error,'code','finalization-archive-unavailable')
    return None


def guard(run, *, allow_measurement=False, allow_terminal_git=False,
          allow_stage_release=False, allow_held_resources=False):
    c.require(not Maintenance.objects.filter(state__in=['PREPARED','INSTALLING']).exists(),'maintenance-in-progress')
    leases = Lease.objects.filter(run=run, state='HELD')
    if allow_held_resources:
        leases = leases.filter(evidence__uncertain=True)
    elif allow_stage_release:
        from cab_platform import stage_reservations
        entry = stage_reservations.current(run)
        if stage_reservations.enabled(run) and entry.get('stage') == 12:
            leases = leases.exclude(stage_attempt=entry['attempt'], operation__isnull=True)
            stage_reservations.check_resource_release(run, entry['attempt'])
    c.require(c.no_pending(run,terminal_git=allow_terminal_git) and not leases.exists(),'closure-effects-protected')
    c.require(allow_measurement or not MeasurementPeriod.objects.filter(run=run,ended__isnull=True).exists(),'closure-measurement-open')
    requested={e.data.get('id') for e in Event.objects.filter(run=run,kind='exception-requested')}
    decided={e.data.get('id') for e in Event.objects.filter(run=run,kind='exception-decided')}
    c.require(not requested-decided,'closure-exception-unresolved')


def normal_valid(run):
    guard(run);c.require(not run.suspension,'run-suspended')
    c.require(run.state=='ACCEPTED' and run.review.get('decision',{}).get('decision')=='accept','final-acceptance-required')
    submission=run.review.get('submission',{});tests=submission.get('tests',[])
    c.require(tests and all(t.get('outcome')=='passed' for t in tests),'accepted-tests-missing')
    c.require({t.get('criterion') for t in tests}==set(run.mandate.get('criteria',[])),'criteria-not-covered')
    archive,_=archive_state(run)
    current=c.revision(run);expected=submission.get('source_revision')
    if current!=expected:
        current=c.revision(run,{'openspec/changes/'+run.change:archive})
    c.require(current==expected,'accepted-source-stale')
    for test in tests:
        op=run.operation_set.filter(request_id=test.get('request_id')).first()
        c.require(op and op.state=='COMPLETED' and op.receipt.get('exit_code')==0 and op.receipt_digest==test.get('receipt_digest') and op.source_revision==expected,'accepted-receipt-stale')
    return archive


def terminal_proof(run):
    guard(run)
    issue=closed_change_issue(run)
    c.require(issue is None,issue)
    if run.mandate.get('legacy_snapshot_id'):
        if run.review.get('closure',{}).get('kind') in ('legacy-service-retirement','legacy-technical-retirement'):
            c.require(run.suspension=='IMPORT_PROTECTED','legacy-protection-divergent')
            from .session_cleanup import retirement_proof
            return retirement_proof(run)
        from cab_platform.legacy_closure import proof
        c.require(run.suspension=='IMPORT_PROTECTED','legacy-protection-divergent')
        return {'kind':'legacy','proof':proof(run)}
    c.require(not run.suspension,'run-suspended')
    closure=run.review.get('closure')
    c.require(isinstance(closure,dict) and closure.get('branch') in ('TERMINÉ','HISTORIQUE'),'terminal-receipt-missing')
    c.require(Event.objects.filter(run=run,kind='run-closed',data=closure).exists(),'terminal-audit-missing')
    from .run_closure import TED_PROBE_RECEIPT, verify_ted_probe_closure
    if closure.get('kind') == TED_PROBE_RECEIPT:
        verify_ted_probe_closure(run, closure)
        return {'kind': TED_PROBE_RECEIPT, 'receipt': closure}
    return {'kind':'historical' if closure.get('kind')=='historical' else 'normal','receipt':closure}


def archive_index(run, *, lock=False):
    if run.change_record_id is None or run.coding_session_id is None:
        return None
    indexes = GitSessionIndex.objects.filter(change_id=run.change_record_id,
                                             session_id=run.coding_session_id)
    if lock:
        indexes = indexes.select_for_update()
    indexes = indexes.values('id', 'state')
    index = indexes.first()
    if lock and index is None:
        # La réservation Git verrouille aussi le change avant de créer son index.
        Change.objects.select_for_update().only('pk').get(pk=run.change_record_id)
        index = indexes.first()
    return index


def blocked_archive_proof(run):
    """Observe the sealed closure and its documents without retiring any source."""
    from hashlib import sha256
    from django.utils import timezone
    from cab_platform.git_workspaces import source_root, view as worktree_view
    from .models import GitFileReservation, ResourceReservation

    receipt = run.review.get('closure', {})
    c.require(run.mode in ('direct', 'piloted') and not run.suspension
              and receipt.get('branch') == 'BLOQUÉ' and receipt.get('receipt_id')
              and Event.objects.filter(run=run, kind='run-closed', data=receipt).exists(),
              'terminal-audit-missing')
    c.require(not GitFileReservation.objects.filter(active=True, stage_run=run).exists()
              and not GitFileReservation.objects.filter(active=True, git_index__initial_run=run).exists()
              and not ResourceReservation.objects.filter(run=run, expires__gt=timezone.now()).exists(),
              'session-reservation-protected')
    root = source_root(run)
    workspace = worktree_view(run)
    if workspace['state'] == 'PREPARED':
        c.require(receipt.get('source') == {'root': workspace['root'], 'identity': workspace['identity']},
                  'blocked-archive-source-divergent')
    else:
        c.require(not receipt.get('source'), 'blocked-archive-source-divergent')
    directory = active_change(run)
    for name, path, digest in (
        ('STATISTICS.md', receipt.get('report'), receipt.get('sha256')),
        ('BLOCKERS.md', receipt.get('blockers', {}).get('path'), receipt.get('blockers', {}).get('sha256')),
    ):
        expected = directory / name
        c.require(path == expected.relative_to(root).as_posix() and digest,
                  'blocked-archive-documents-divergent')
        raw, _ = read_source(root, c.safe_path(root, path), 8 * 1024 * 1024)
        c.require(raw.strip() and sha256(raw).hexdigest() == digest,
                  'blocked-archive-documents-divergent', details={'path': path})
    return {'kind': 'blocked', 'receipt': receipt}


def retained_worktree_evidence(run, worktree, index, installation_id):
    """Autorise l'archivage explicite d'une session dont la copie doit rester sur place."""
    from .models import GitDelivery, SystemUpdate
    from .recovery_replay import reuse_installation_receipt
    from cab_platform.git_workspaces import sealed_publication_matches, view

    reason = 'session-archive-retained-worktree-unproven'
    c.require(run.state == 'CLOSED' and run.mode in ('direct', 'piloted')
              and index is not None and index['state'] == 'RETIRED'
              and all(worktree.get(key) is True for key in ('on_disk', 'registered', 'private_ref')), reason)
    plan = run.finalization_plan
    receipt = terminal_proof(run)['receipt']
    c.require(plan.phase == 'CLOSED' and plan.receipt == receipt and plan.digest == c.digest(plan.policy)
              and receipt.get('delivered') is True, reason)
    deliveries = [item for item in GitDelivery.objects.filter(run=run, state='COMPLETED')
                  if item.commit_oid and sealed_publication_matches(item, receipt)]
    c.require(len(deliveries) == 1, reason)
    delivery = deliveries[0]
    intent = delivery.plan.get('worktree_retirement', {})
    deferral = intent.get('deferral', {})
    current = view(run)
    c.require(intent.get('state') == 'RETAINED' and intent.get('reason') == 'git-alignment-worktree-local-content'
              and current.get('state') == 'PREPARED' and intent.get('identity') == current.get('identity')
              and deferral.get('worktree') == worktree['root'] == current.get('root')
              and deferral.get('branch') == worktree['branch'] == current.get('branch')
              and deferral.get('commit') == delivery.commit_oid and intent.get('target') == current.get('target')
              and Event.objects.filter(run=run, kind='git-worktree-retirement-reconciled',
                  data__delivery_id=delivery.pk, data__state='RETAINED', data__reason=intent['reason']).exists(), reason)

    evidence = {**worktree, 'state': 'RETAINED', 'identity': current['identity'],
                'delivery_id': delivery.pk, 'commit': delivery.commit_oid, 'retirement': intent['reason']}
    if plan.policy.get('post_close_cabu'):
        if installation_id is not None:
            c.identifier(installation_id)
        update = SystemUpdate.objects.get(pk=reuse_installation_receipt(
            run, delivery, receipt, requested=installation_id))
        digest = receipt['artifact_groups']['package']
        evidence['installation'] = {'state': 'REUSED', 'request_id': update.pk, 'version': delivery.version,
                                    'delivery_id': delivery.pk, 'closure_receipt': receipt['receipt_id'],
                                    'package_sha256': digest, 'receipt_digest': c.digest(update.result)}
    else:
        c.require(installation_id is None, 'session-archive-existing-installation-unexpected')
    return evidence


def retained_archive_arguments(data):
    keep = data.get('retain_worktree', False)
    update = data.get('existing_update_request_id')
    c.require(type(keep) is bool and (keep or update is None), 'session-archive-retention-fields-invalid', 400)
    return keep, update


def evaluate(run, *, lock_archive_index=False, retain_worktree=False, existing_update_request_id=None):
    result={'project_id':run.project_id,'run_id':run.run_id,'state':run.state,'suspension':run.suspension,'action':'blocked','reasons':[],'archive_allowed':False,'historical':False}
    from .models import FinalizationPlan
    from .run_replacement import CANCELLED, closed_recovery
    if run.state == 'BLOCKED':
        result['closed_recovery'] = closed_recovery(run)
    if run.state==CANCELLED:
        result.update(action='cancelled',replacement=run.configuration.get('replacement'))
        return {**result,'evaluation_digest':c.digest(result)}
    if run.state == 'CLOSURE_INVALID':
        result['reasons']=[closed_change_issue(run) or 'archive-missing-or-ambiguous']
        result['evaluation_digest']=c.digest(result)
        return result
    plan=FinalizationPlan.objects.filter(run=run).first()
    if plan is None and run.state=='WORKING' and not run.suspension and not run.operation_set.exists() and not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'):
        from cab_platform.finalization_contract import next_actions
        result.update(action='configure',reasons=['finalization-contract-required'],next_actions=next_actions(['finalization-contract-required'],{}))
        result['evaluation_digest']=c.digest(result);return result
    if plan and run.state not in ('CLOSED', 'BLOCKED'):
        from .run_finalization import view
        status=view(run,plan)
        return {**result,'action':'finalize' if status['phase']=='READY' else 'waiting','reasons':status['missing'],'finalization':status}
    try:
        guard(run)
        if run.state == 'CLOSED':
            issue=closed_change_issue(run)
            c.require(issue is None,issue)
        if SessionArchive.objects.filter(run=run).exists():result['action']='archived';return result
        from .run_closure import TED_PROBE_RECEIPT
        if run.state == 'CLOSED' and run.review.get('closure', {}).get('kind') == TED_PROBE_RECEIPT:
            from cab_platform.probe_task_archive import archive_proof

            proof = terminal_proof(run)
            result.update(action='closed', terminal=proof, tasks_applicable=False)
            try:
                dossier = archive_proof(run, proof['receipt'])
            except (c.Refused, OSError, ValueError) as error:
                result['reasons'] = [getattr(error, 'code', 'ted-probe-task-archive-divergent')]
            else:
                result.update(archive_allowed=True, archive_path=dossier['archive'],
                              probe_archive=dossier['receipt_id'], tasks_applicable=True)
            return {**result, 'evaluation_digest': c.digest(result)}
        if run.state in ('CLOSED', 'BLOCKED'):
            from cab_platform.session_stage_progress import require_complete_archive
            require_complete_archive(run)
            index = archive_index(run, lock=lock_archive_index)
            if index is not None:
                result['archive_index'] = index
                if index['state'] == 'OPEN':
                    blocked = Event.objects.filter(run=run, kind='post-closure-index-blocked').order_by('-pk').first()
                    result['post_close_index'] = blocked.data if blocked else {'reason': ARCHIVE_INDEX_OPEN}
                c.require(index['state'] != 'OPEN', ARCHIVE_INDEX_OPEN, details={'index': index})
            from cab_platform.branch_alignment import archive_retirement_status
            worktree = archive_retirement_status(run)
            if worktree is not None:
                result['archive_worktree'] = worktree
                if worktree['state'] == 'PENDING' and retain_worktree:
                    result['archive_worktree'] = retained_worktree_evidence(
                        run, worktree, index, existing_update_request_id)
                else:
                    c.require(worktree['state'] != 'PENDING', ARCHIVE_WORKTREE_PENDING, details=worktree)
        if run.state == 'BLOCKED':
            proof = blocked_archive_proof(run)
            result.update(action='closed', terminal=proof, archive_allowed=True)
            return {**result, 'evaluation_digest': c.digest(result)}
        if run.mode=='service':
            result['tasks_applicable']=False
            try:
                proof=terminal_proof(run)
                result.update(action='normalize' if run.state!='CLOSED' or run.stage!=run.cycle_steps else 'closed',terminal=proof,archive_allowed=run.state=='CLOSED')
            except c.Refused as error:
                result.update(action='service',reasons=['service-terminal-proof-required',error.code])
                if error.code=='legacy-terminal-proof-missing':
                    try:
                        from .session_cleanup import retirement_facts
                        facts=retirement_facts(run);result.update(action='retire-service',reasons=[],retirement=facts)
                    except (c.Refused,OSError,ValueError) as refused:result['reasons'].append(getattr(refused,'code','legacy-service-observation-unavailable'))
            result['evaluation_digest']=c.digest(result);return result
        if run.state=='CLOSED':
            proof=terminal_proof(run)
            result.update(action='normalize' if run.stage!=run.cycle_steps else 'closed',terminal=proof)
            if proof['kind']=='legacy-technical-retirement':
                result['archive_allowed']=True;result['evaluation_digest']=c.digest(result);return result
            from cab_platform import ted_recipe
            if ted_recipe.enabled(run):
                ted_recipe.verify_archive(run, proof['receipt'])
                result['archive_allowed']=True;result['evaluation_digest']=c.digest(result);return result
            if plan and plan.receipt and plan.policy['nature']!='development':
                result['archive_allowed']=True;result['evaluation_digest']=c.digest(result);return result
            try:
                archive,tasks=archive_state(run);result.update(archive_allowed=True,archive_path=archive,tasks_sha256=tasks['tasks_sha256'])
            except c.Refused as error:result['reasons'].append(error.code)
        elif run.suspension=='IMPORT_PROTECTED':
            proof=terminal_proof(run);archive,_=archive_state(run)
            result.update(action='normalize',terminal=proof,archive_path=archive)
        elif run.state=='ACCEPTED':
            result.update(action='close',archive_path=normal_valid(run))
        elif run.state=='WORKING':
            c.require(not run.suspension,'run-suspended')
            archive,_=archive_state(run);preview=historical.inspect_run(run,archive)
            result.update(action='historical',historical=True,archive_path=archive,evidence_digest=preview['evidence_digest'],reasons=['explicit-historical-confirmation-required'])
        else:result['reasons'].append('terminal-proof-required')
    except (OSError,ValueError) as error:result['reasons']=['closure-source-unavailable']
    except c.Refused as error:result['reasons']=[error.code]
    result['evaluation_digest']=c.digest({k:v for k,v in result.items() if k!='evaluation_digest'})
    return result


def scoped(actor,data,*,lock=False):
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=lock,owner=False)
    c.require(actor.role=='admin' or actor.pk==run.actor_id or actor.pk==run.mandate.get('orchestrator_id'),'closure-authority-required',403)
    return run


def recheck(actor,data,*,automatic=False):
    run=Run.objects.get(project_id=data['project_id'],run_id=data['run_id']) if automatic else scoped(actor,data)
    keep, update = retained_archive_arguments(data)
    if keep:
        c.require(not automatic and run.state == 'CLOSED', 'session-archive-retained-worktree-unproven')
        return evaluate(run, retain_worktree=True, existing_update_request_id=update)
    evaluation=evaluate(run)
    if evaluation['action']=='retire-service':
        from .session_cleanup import retire
        retire(run,'cab-policy' if automatic else actor.pk);run.refresh_from_db();return evaluate(run)
    if evaluation['action'] in ('waiting','finalize'):
        from .run_finalization import process
        process(run.pk);run.refresh_from_db();return evaluate(run)
    if evaluation['action']=='close':
        from .run_closure import close_normal
        # La preuve de revue est l'autorité métier ; aucune identité de pair simulée.
        receipt=close_normal(run.actor,{'project_id':run.project_id,'run_id':run.run_id,'branch':'TERMINÉ','receipt_id':'AUTO-CLOSE-'+str(run.pk)},automatic=True)
        run.refresh_from_db();return {**evaluate(run),'closure':receipt}
    if evaluation['action']=='normalize':
        with transaction.atomic():
            run=Run.objects.select_for_update().get(pk=run.pk) if automatic else scoped(actor,data,lock=True)
            current=evaluate(run)
            c.require(current['action']=='normalize','closure-evaluation-changed')
            require_closed_change(run)
            run.state='CLOSED';run.stage=run.cycle_steps;run.save(update_fields=['state','stage','updated'])
            c.event(run,'run-terminal-reconciled',{'proof':current['terminal'],'protection_retained':run.suspension,'automatic':automatic})
        return evaluate(run)
    return evaluation


@git_guard()
@transaction.atomic
def archive_session(actor,data):
    run=scoped(actor,data,lock=True);request=c.identifier(data['request_id'])
    existing=SessionArchive.objects.filter(run=run).first()
    if existing:
        c.require(existing.request_id==request and existing.evidence.get('evaluation', {}).get('evaluation_digest') == data.get('evaluation_digest'),'session-archive-receipt-conflict')
        return {'archived':True,'request_id':request,'run_id':run.run_id,'at':existing.created.isoformat()}
    keep, update = retained_archive_arguments(data)
    evaluation=evaluate(run, lock_archive_index=True, retain_worktree=keep,
                        existing_update_request_id=update)
    if ARCHIVE_INDEX_OPEN in evaluation['reasons']:
        raise c.Refused(ARCHIVE_INDEX_OPEN, details={'index': evaluation['archive_index']})
    if ARCHIVE_WORKTREE_PENDING in evaluation['reasons']:
        raise c.Refused(ARCHIVE_WORKTREE_PENDING, details=evaluation['archive_worktree'])
    from cab_platform.session_stage_progress import require_complete_archive
    if run.state in ('CLOSED', 'BLOCKED') and not evaluation.get('probe_archive'):
        require_complete_archive(run)
    c.require(run.state in ('CLOSED', 'BLOCKED') and evaluation['archive_allowed'],'session-not-archivable')
    c.require(data.get('evaluation_digest')==evaluation['evaluation_digest'],'closure-evaluation-stale')
    if keep:
        retained = evaluation.get('archive_worktree', {})
        c.require(retained.get('state') == 'RETAINED', 'session-archive-retained-worktree-unproven')
        installation = retained.get('installation')
        if installation:
            # L'archive et le rattachement sont atomiques : le worker ne peut pas redemander CABU.
            run.configuration = {**run.configuration, 'post_close_update': installation}
            run.save(update_fields=['configuration'])
            c.event(run, 'post-close-cabu-existing-receipt-linked', installation)
    row=SessionArchive.objects.create(run=run,actor=actor,request_id=request,evidence={'identity':{'project_id':run.project_id,'run_id':run.run_id,'session_id':run.session_id,'generation':run.generation},'evaluation':evaluation})
    c.event(run,'session-archived',{'request_id':request,'archive_id':row.pk})
    from cab_platform.session_stage_progress import incomplete
    from .models import SessionProjection
    if incomplete(SessionProjection.objects.get(binding=run).stage_progress):
        from cab_platform.session_pins import record_pin
        record_pin(run, run.actor_id, True)
    return {'archived':True,'request_id':request,'run_id':run.run_id,'at':row.created.isoformat()}


_cursors={None:0,False:0,True:0}


@transaction.atomic
def reconcile_closed_change(run):
    """Corriger un état affiché sans réécrire ni rejouer son reçu historique."""
    current=Run.objects.select_for_update().select_related('project').get(pk=run.pk)
    if current.mode=='service' or current.state not in ('CLOSED','CLOSURE_INVALID'):return current
    issue=closed_change_issue(current)
    if current.state=='CLOSED' and issue:
        current.state='CLOSURE_INVALID'
        current.save(update_fields=['state','updated'])
        c.event(current,'run-closure-inconsistent',{'reason':issue,'receipt_id':current.review.get('closure',{}).get('receipt_id')})
    elif current.state=='CLOSURE_INVALID':
        try:archive,_=archive_state(current)
        except (c.Refused,OSError,ValueError):return current
        current.state='CLOSED'
        current.save(update_fields=['state','updated'])
        c.event(current,'run-closure-archive-reconciled',{'archive_path':archive,'replayed':False})
    return current


def advance_closed_session(run):
    from datetime import timedelta
    from django.utils import timezone
    from cab_platform.closed_index_recovery import checked_snapshot, release
    from cab_platform.preexisting_git import git_guard
    from cab_platform.resource_reservations import resource_guard
    from .models import FinalizationPlan

    if run.mode not in ('direct', 'piloted') or not run.actor.active or run.suspension:
        return
    plan = FinalizationPlan.objects.filter(run=run, phase='CLOSED').first()
    if plan is None or not plan.receipt or SessionArchive.objects.filter(run=run).exists():
        return
    index = archive_index(run)
    if index and index['state'] == 'OPEN':
        previous = Event.objects.filter(run=run, kind='post-closure-index-blocked').order_by('-pk').first()
        if previous and previous.created > timezone.now() - timedelta(minutes=2):
            return
        with git_guard(), transaction.atomic():
            current = Run.objects.select_for_update().get(pk=run.pk)
            resource_guard()
            index = archive_index(current, lock=True)
            if index and index['state'] == 'OPEN':
                try:
                    proof = checked_snapshot(current)
                    c.require(proof == checked_snapshot(current), 'closed-index-snapshot-changed')
                except c.Refused as error:
                    diagnosis = {'reason': error.code, 'path': (error.details or {}).get('path'),
                                 'index': index['id']}
                    if not previous or previous.data != diagnosis:
                        c.event(current, 'post-closure-index-blocked', diagnosis)
                    return
                release(current, proof, f'AUTO-RELEASE-INDEX-{current.pk}')
    if plan.policy.get('archive_on_close') and not plan.policy.get('post_close_cabu'):
        with git_guard(), transaction.atomic():
            current = Run.objects.select_for_update().get(pk=run.pk)
            evaluation = evaluate(current)
            if evaluation['archive_allowed']:
                archive_session(current.actor, {
                    'project_id': current.project_id, 'run_id': current.run_id,
                    'request_id': f'AUTO-ARCHIVE-{current.pk}',
                    'evaluation_digest': evaluation['evaluation_digest'],
                })


def sweep(*, historical=None):
    if Maintenance.objects.filter(state__in=['PREPARED','INSTALLING']).exists():return
    closed_states=('CLOSED','CLOSURE_INVALID')
    candidates=Run.objects.filter(pk__gt=_cursors[historical])
    if historical is True:
        candidates=candidates.filter(state__in=closed_states)
    elif historical is False:
        candidates=candidates.exclude(state__in=closed_states+('CANCELLED_BEFORE_START',))
    rows=list(candidates.select_related('project').order_by('pk')[:100])
    if not rows:_cursors[historical]=0;return
    try:
        for run in rows:
            from .models import FinalizationPlan
            if run.state in ('CLOSED','CLOSURE_INVALID'):
                try:
                    run = reconcile_closed_change(run)
                    if run.state == 'CLOSED':
                        advance_closed_session(run)
                        from .run_replacement import retire_replaced_preflight
                        retire_replaced_preflight(run)
                except (c.Refused,OSError,ValueError):continue
            if run.state not in ('CLOSED','CLOSURE_INVALID','BLOCKED','BLOCKING','CANCELLED_BEFORE_START') and FinalizationPlan.objects.filter(run=run).exists():
                from .run_finalization import process
                try:process(run.pk)
                except (c.Refused,OSError,ValueError):continue
                run.refresh_from_db()
            evaluation=evaluate(run)
            if evaluation['action'] in ('close','normalize','retire-service'):
                try:recheck(None,{'project_id':run.project_id,'run_id':run.run_id},automatic=True)
                except (c.Refused,OSError,ValueError):continue
            # La projection corrige aussi les anciens états masqués, sans levée de protection.
            run.refresh_from_db();c.projection(run)
    finally:_cursors[historical]=rows[-1].pk
