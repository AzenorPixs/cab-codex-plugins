"""Automate déterministe ; validation par politique, jamais une revue LLM simulée."""
from pathlib import Path
import logging
from django.db import connection,transaction
from django.utils import timezone
from . import commands as c,run_evidence as evidence
from .models import Event,EvidenceProducer,FinalizationPlan,Operation,Run,GitFileReservation
from cab_platform.finalization_contract import next_actions
from cab_platform.change_stage_metrics import statistics_at_closure

log = logging.getLogger(__name__)

def dossier(run,plan,*,allow_terminal_git=False):
    from cab_platform import ted_recipe
    from .run_lifecycle import archive_state,guard,require_closed_change
    missing=[];selected=[];archive=None;boundary=False
    if not plan.policy:return {'missing':['finalization-contract-required'],'proofs':[],'boundary':False}
    c.require(c.digest(plan.policy)==plan.digest,'finalization-policy-divergent')
    try:
        guard(run,allow_measurement=True,allow_terminal_git=allow_terminal_git,allow_stage_release=True)
        c.require(not run.suspension,'run-suspended')
        c.require(run.actor.active,'finalization-owner-inactive')
    except c.Refused as error:missing.append(error.code)
    nature=plan.policy['nature']
    try:
        require_closed_change(run)
        has_source=run.change_record_id and run.change_record.local_sources.exists()
        root=Path(run.project.root)
        has_archive=any((root/'openspec/changes/archive').glob('????-??-??-'+run.change))
        if ted_recipe.enabled(run):
            from cab_platform.canonical_statistics import eligible

            c.require(eligible(run), 'ted-recipe-source-change-present')
            ted_recipe.verified_seal(run)
            if run.stage == 12:
                cleanup = run.configuration['stage_protocol']['active'].get('10', {})
                c.require(cleanup.get('validated') and cleanup.get('cab', {}).get('workshop') == 'REMOVED',
                          'ted-recipe-workshop-not-released')
        elif nature=='development' or run.mode!='service' and (has_source or has_archive):
            archive,_=archive_state(run)
        elif nature=='delivery':
            from cab_platform.canonical_statistics import eligible
            c.require(eligible(run),'archive-missing-or-ambiguous')
        boundary=True
    except (c.Refused,OSError,ValueError) as error:
        missing.append(getattr(error,'code','finalization-archive-unavailable'))
        boundary=False
    if run.configuration.get('host_completion') and GitFileReservation.objects.filter(git_index__change_id=run.change_record_id,git_index__session_id=run.coding_session_id,active=True).exists():missing.append('session-git-reservations-active')
    groups={}
    from .recovery_replay import KEY as REPLAY, SOURCE as REUSED_DELIVERY
    recovered = run.configuration.get(REPLAY, {}).get('admission', {}).get('delivery')
    publication = run.configuration.get('stage_protocol', {}).get('active', {}).get('11', {}).get('cab', {})
    historical_revision = (recovered.get('qualification_revision') if recovered
                           and publication.get('reused_delivery') == recovered else None)
    if historical_revision:
        current = historical_revision
        revisions = {current}
    else:
        current = c.revision(run)
        revisions = {current}
        frozen_boundary = run.configuration.get('publication_boundary', {})
        if frozen_boundary.get('state') == 'FROZEN':
            revisions.add(frozen_boundary['source_revision'])
        if archive:
            revisions.add(c.revision(run, {'openspec/changes/' + run.change: archive}))
    for rule in plan.policy['checks']+plan.policy['requirements']:
        source='cab-operation' if 'argv' in rule else 'cab-update' if rule['producer']=='cab-update' else 'producer:'+rule['producer']
        if 'argv' not in rule and rule['kind']=='publication' and recovered:
            source = REUSED_DELIVERY
        available = run.finalization_evidence.filter(payload__rule_id=rule['id']).exclude(
            pk__in=evidence.contested_evidence_ids(run),
        ).order_by('-pk')
        row = available.filter(source=source).first()
        if row is None and evidence.ted_report_rule(rule):
            source = evidence.TED_REPORT_SOURCE
            row = available.filter(source=source).first()
        reason=None
        if row is None:reason='missing'
        elif row.digest!=c.digest(row.payload):reason='integrity'
        elif row.payload.get('scope')!=evidence.identity(run):reason='scope'
        elif source=='cab-operation' and row.payload.get('check_revision',1)!=plan.check_revisions.get(rule['id'],1):reason='check-revised'
        elif historical_revision and source=='cab-operation' and not any(
                row.payload.get('operation_id') == item['id'] and row.payload.get('receipt_digest') == item['receipt_digest']
                for item in recovered['qualifications']):reason='recovery-qualification-divergent'
        elif row.payload.get('result')!='passed':reason='not-passed'
        elif row.payload.get('source_revision') not in revisions and not (
                source == 'cab-operation' and not historical_revision
                and evidence.same_check_inputs(run, rule, row.payload)):
            reason='source-stale'
        elif source==REUSED_DELIVERY:
            if (publication.get('state') != 'COMPLETED' or publication.get('reused_delivery') != recovered
                    or row.payload.get('delivery_id') != recovered['delivery_id']
                    or row.payload.get('recovery_receipt') != recovered['closure_receipt']
                    or row.payload.get('artifact_source_revision') != recovered['artifact_source_revision']
                    or row.payload.get('artifact_sha256') != recovered['artifacts'].get(rule['id'])):
                reason='recovery-delivery-divergent'
        elif source=='cab-operation':
            op=Operation.objects.filter(pk=row.payload.get('operation_id'),run=run).first()
            if not op or op.request.get('argv')!=rule['argv'] or op.state!='COMPLETED' or op.receipt.get('exit_code')!=0 or op.receipt_digest!=row.payload.get('receipt_digest') or row.payload.get('source_after')!=op.source_revision:reason='receipt-stale'
        elif source==evidence.TED_REPORT_SOURCE:
            if not evidence.ted_report_rule(rule) or not evidence.recorded_ted_proof_current(run, row.payload):
                reason='ted-report-divergent'
        elif source.startswith('producer:'):
            producer=EvidenceProducer.objects.filter(pk=rule['producer'],project=run.project,active=True,actor__active=True,actor__role='collector').first()
            if not producer or rule['kind'] not in producer.kinds:reason='producer-inactive'
        if reason:missing.append('evidence:'+rule['id']+':'+reason);continue
        if row.payload.get('artifact_sha256'):
            group=rule.get('artifact_group','release');value=row.payload['artifact_sha256']
            if group in groups and groups[group]!=value:missing.append('artifact:'+group+':divergent')
            groups[group]=value
        selected.append({'id':row.pk,'digest':row.digest,'rule_id':rule['id']})
    if run.configuration.get('cycle_profile')=='publication-12-v1' and not statistics_at_closure(run):
        from cab_platform.phase_statistics import result_for
        status=result_for(run)
        if status.get('state')!='COMPLETED' or not status.get('verified'):missing.append('statistics:not-validated')
        elif status['source_revision'] not in revisions:missing.append('statistics:source-stale')
    if plan.policy['review_required']:
        submission=run.review.get('submission',{});decision=run.review.get('decision',{})
        authority=run.mandate.get('orchestrator_id') if run.mode=='piloted' else run.actor_id
        if decision.get('decision')!='accept' or decision.get('actor')!=authority or submission.get('source_revision') not in revisions or submission.get('policy_digest')!=plan.digest or submission.get('proofs')!=selected:missing.append('reserved-review-required')
    from cab_platform.stage_protocol import close_missing
    missing.extend(close_missing(run))
    return {'missing':sorted(set(missing)),'proofs':selected,'boundary':boundary,'archive_path':archive,'source_revision':current,'artifact_groups':groups}

def view(run,plan=None):
    plan=plan or FinalizationPlan.objects.get(run=run)
    from .run_lifecycle import closed_change_issue
    if run.state=='CANCELLED_BEFORE_START':
        return {'phase':run.state,'missing':[],'next_actions':[],'policy_digest':plan.digest,'replacement':run.configuration.get('replacement')}
    if run.state in ('CLOSED','CLOSURE_INVALID') and plan.receipt:
        try:
            issue=closed_change_issue(run)
            c.require(issue is None,issue)
            c.require(run.state!='CLOSURE_INVALID','archive-missing-or-ambiguous')
        except (c.Refused,OSError,ValueError) as error:
            missing=[getattr(error,'code','finalization-archive-unavailable')]
            return {'phase':'WAITING','missing':missing,'next_actions':next_actions(missing,plan.policy),'policy_digest':plan.digest,'previous_receipt':plan.receipt}
    if run.state=='CLOSED' and plan.receipt:return {'phase':'CLOSED','missing':[],'next_actions':[],'policy_digest':plan.digest,'receipt':plan.receipt}
    if run.state=='BLOCKED' and run.review.get('closure'):
        return {'phase':'BLOCKED','missing':['dependency-unsatisfied'],'next_actions':[],'policy_digest':plan.digest,'receipt':run.review['closure']}
    if run.state=='BLOCKING':
        return {'phase':'BLOCKING','missing':['blockers-finalization-pending'],'next_actions':[],'policy_digest':plan.digest}
    try:result=dossier(run,plan)
    except (c.Refused,OSError,ValueError) as error:result={'missing':[getattr(error,'code','finalization-source-unavailable')],'proofs':[],'boundary':False}
    finalizing=run.state=='FINALIZING' and plan.phase=='FINALIZING'
    if finalizing:result['missing']=sorted(set(result['missing'])|set(plan.missing))
    pending=list(run.operation_set.exclude(state__in=c.TERMINAL).values('request_id','state'))
    from cab_platform.closure_git import view as terminal_view
    actions = next_actions(result['missing'], plan.policy)
    if run.stage == 12 and run.configuration.get('cleanup_at_stage_10'):
        local_rules = {rule['id'] for rule in plan.policy['checks'] if rule.get('inputs') and rule['executor'] == 'local'}
        for action in actions:
            if action.get('rule_id') in local_rules and action.get('command') == 'operation.start':
                action.update(command='run.stage.action', preparation='preparer-cloture',
                              action='requalifier-cloture',
                              requires=['livraison et commit vérifiés', 'entrées conformes au commit'])
                action.pop('alternative', None)
    return {**result,'terminal_git':terminal_view(run),'next_actions':actions,'pending_operations':pending,'check_revisions':plan.check_revisions,'phase':'FINALIZING' if finalizing else 'REVIEW' if result['missing']==['reserved-review-required'] and run.state=='REVIEW_PENDING' else 'WAITING' if result['missing'] else 'READY','policy_digest':plan.digest,'nature':plan.policy.get('nature')}

def prepare_review(run,plan,result):
    tests=[]
    for item in result['proofs']:
        row=run.finalization_evidence.get(pk=item['id'])
        if row.source!='cab-operation':continue
        check=next(check for check in plan.policy['checks'] if check['id']==row.payload['rule_id'])
        tests.extend({'criterion':criterion,'request_id':row.payload['request_id'],'outcome':'passed','receipt_digest':row.payload['receipt_digest']} for criterion in check['criteria'])
    submission={'id':'CAB-FINALIZATION-'+str(run.pk),'policy_digest':plan.digest,'source_revision':result['source_revision'],'proofs':result['proofs'],'tests':tests,'limits':[],'summary':'Dossier assemblé automatiquement par CAB à partir des preuves authentifiées.'}
    submission['digest']=c.digest(submission)
    previous=run.review.get('submission',{})
    if previous.get('digest')==submission['digest'] and run.state=='REVIEW_PENDING':return
    from cab_platform.change_stage_metrics import number_for
    from cab_platform.stage_protocol import enabled
    run.review={'submission':submission};run.state='REVIEW_PENDING'
    if not enabled(run):run.stage=number_for(run,'review')
    run.save(update_fields=['review','state','stage','updated'])
    c.event(run,'review-requested',{'submission_digest':submission['digest'],'assembled_by':'cab-policy'})

def process(run_id):
    # Keep manual and background processing of the same receipt serialized
    # across the transactions that write statistics and seal the RUN.
    key = f'cab:run-finalization:{run_id}'
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_try_advisory_lock(hashtextextended(%s, 0))', [key])
        acquired, = cursor.fetchone()
    if not acquired:
        return None
    try:
        return _process(run_id)
    finally:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_unlock(hashtextextended(%s, 0))', [key])


def _process(run_id):
    run=Run.objects.select_related('actor','project').get(pk=run_id);plan=FinalizationPlan.objects.get(run=run)
    if run.state == 'CLOSED':
        return plan.receipt or None
    if run.suspension in ('STOP','PAUSE') or run.state in ('CLOSURE_INVALID','BLOCKED','BLOCKING','CANCELLED_BEFORE_START') or plan.receipt:return
    if not plan.policy:
        path=Path(run.project.root)/'openspec/changes/archive'
        if any(path.glob('????-??-??-'+run.change)) and run.state=='WORKING':
            with transaction.atomic():
                run=Run.objects.select_for_update().get(pk=run_id)
                if run.state=='WORKING' and not run.suspension:run.state='FINALIZATION_PENDING';run.save(update_fields=['state','updated']);c.event(run,'finalization-waiting',{'missing':['finalization-contract-required']})
        return
    evidence.capture_update(plan)
    evidence.capture_reported_ted(plan)
    from cab_platform.stage_protocol import enabled as staged_protocol
    if run.configuration.get('cycle_profile')=='publication-12-v1' and not staged_protocol(run):
        from cab_platform.publication_boundary import frozen,prepare
        if not frozen(run) and not any(rule['kind']=='publication' for rule in plan.policy['requirements']):
            pending=dossier(run,plan)['missing']
            if pending==['statistics:not-validated']:
                prepare(run,publication=False)
                return
    with transaction.atomic():
        run=Run.objects.select_for_update().select_related('actor','project').get(pk=run_id)
        plan=FinalizationPlan.objects.select_for_update().get(run=run)
        if run.suspension in ('PAUSE','STOP') or run.state in ('CLOSED','CLOSURE_INVALID','BLOCKED','BLOCKING','CANCELLED_BEFORE_START') or plan.receipt:return
        result=dossier(run,plan,allow_terminal_git=run.state=='FINALIZING')
        if result['missing']:
            changed=plan.missing!=result['missing'] or plan.phase!='WAITING'
            plan.phase='WAITING';plan.missing=result['missing']
            if changed:plan.save()
            if set(result['missing'])-{'statistics:not-validated','stage:12:agent-validation-required'}=={'reserved-review-required'}:
                prepare_review(run,plan,result);return
            if result['boundary'] and run.state!='FINALIZATION_PENDING':
                run.state='FINALIZATION_PENDING';run.save(update_fields=['state','updated']);c.event(run,'finalization-waiting',{'missing':plan.missing})
            return
        from cab_platform.session_stage_progress import require_complete_archive
        require_complete_archive(run)
        if run.state!='FINALIZING':
            run.state='FINALIZING';run.stage=run.cycle_steps if run.configuration.get('cycle_profile')=='publication-12-v1' else run.cycle_steps-1;run.save(update_fields=['state','stage','updated'])
            plan.phase='FINALIZING';plan.missing=[];plan.save()
            c.event(run,'finalization-started',{'policy_digest':plan.digest,'proofs':result['proofs']})
    # État durable FINALIZING : aucune nouvelle exécution n'est admise.
    from .measurements import end_if_open, native_closure
    from . import statistics_service
    deferred=statistics_at_closure(run)
    from cab_platform.closure_git import complete,enabled
    report=None;report_sha=None
    try:
        if deferred:
            attested=Event.objects.filter(run=run,kind='native-coding-ended').first()
            if attested is None:
                validation=Event.objects.filter(run=run,kind='stage-agent-validated',data__result__stage=12).latest('pk')
                coded=native_closure(run,validation.created)
                c.require(coded is not None,'closure-native-coding-end-pending')
        else:
            end_if_open(run.actor,run)
        from cab_platform.ted_host import close_version
        close_version(run, delivered=any(rule['kind']=='publication' for rule in plan.policy['requirements']))
        statistics_service.discover(run.project)
        from .run_lifecycle import require_closed_change
        require_closed_change(run)
        source=run.change_record.local_sources.filter(present=True,path=result['archive_path']).first()
        if result['archive_path']:c.require(source is not None,'closure-archive-required')
        canonical=None
        from cab_platform import ted_recipe
        if source is None and (enabled(run) or ted_recipe.enabled(run)):
            from cab_platform.canonical_statistics import eligible,directory
            c.require(eligible(run),'closure-canonical-source-required')
            canonical=run
        descriptor=directory(run) if canonical else None
        if run.configuration.get('cycle_profile')=='publication-12-v1' and not deferred:
            from cab_platform.phase_statistics import result_for
            statistics=result_for(run)
            c.require(statistics.get('state')=='COMPLETED' and statistics.get('verified'),'statistics-not-validated')
            report=(source.path if source else descriptor)+'/STATISTICS.md' if source or descriptor else None
            report_sha=statistics['result']['reports'].get(report) if report else None
            if report:c.require(report_sha is not None,'closure-report-required')
        else:
            job='AUTO-FINALIZE-'+str(run.pk)+'-'+c.digest({'proofs':result['proofs'],'canonical':descriptor})[:16] if canonical else 'AUTO-FINALIZE-'+str(run.pk)+'-'+c.digest(result['proofs'])[:16]
            kwargs={'canonical_run':run,'canonical_proofs':result['proofs']} if canonical else {}
            if deferred:
                from cab_platform.phase_statistics import report_observer
                kwargs['observe_report']=report_observer(run,job,phase=None)
            staging=statistics_service.STAGE_DOCUMENTS.set(not deferred)
            try:
                publication=statistics_service.sync(run.project,job,generate=run.change if source else None,**kwargs)
            finally:
                statistics_service.STAGE_DOCUMENTS.reset(staging)
            if canonical or deferred:c.require(publication['state']=='COMPLETED','closure-statistics-job-unconfirmed')
            if source or canonical:
                report=(source.path if source else descriptor)+'/STATISTICS.md'
                from cab_platform.statistics_documents import read_source,sha
                raw,_=read_source(Path(run.project.root),Path(run.project.root)/report);report_sha=sha(raw)
                if canonical:c.require(publication['result'].get('canonical_report',{}).get('sha256')==report_sha,'closure-report-changed')
    except c.Refused as error:
        FinalizationPlan.objects.filter(run=run).update(phase='FINALIZING',missing=[error.code]);raise
    except (OSError,ValueError):
        FinalizationPlan.objects.filter(run=run).update(phase='FINALIZING',missing=['closure-report-unavailable']);raise
    try:terminal=complete(run,'TERMINÉ',source.path if source else descriptor) if not deferred and (source or canonical) else None
    except c.Refused as error:
        FinalizationPlan.objects.filter(run=run).update(phase='FINALIZING',missing=[error.code]);return
    if terminal and report:report_sha=terminal['documents'][report]['sha256']
    from cab_platform.preexisting_git import git_guard
    with git_guard(), transaction.atomic():
        run=Run.objects.select_for_update().select_related('actor','project').get(pk=run_id)
        plan=FinalizationPlan.objects.select_for_update().get(run=run)
        if plan.receipt:return plan.receipt
        current=dossier(run,plan,allow_terminal_git=True)
        c.require(not current['missing'] and current['proofs']==result['proofs'] and current['source_revision']==result['source_revision'],'finalization-proof-changed')
        from cab_platform.session_stage_progress import require_complete_archive
        require_complete_archive(run)
        receipt={'receipt_id':'POLICY-FINALIZE-'+str(run.pk),'kind':'policy','branch':'TERMINÉ','policy_digest':plan.digest,'nature':plan.policy['nature'],'proofs':current['proofs'],'source_revision':current['source_revision'],'artifact_groups':current['artifact_groups'],'report':report,'sha256':report_sha,'at':timezone.now().isoformat(),'authority':'cab-policy','llm_submission_required':False,'terminal_git':terminal}
        if deferred:
            from .models import GitDelivery
            receipt['delivered']=GitDelivery.objects.filter(run=run,state='COMPLETED').exists()
            receipt['statistics']={'job_id':publication['job_id'],'change_sha256':report_sha,
                                   'global_sha256':publication['result']['global_sha256']}
        if terminal is not None:receipt['delivered']=terminal.get('delivered',True)
        from .recovery_replay import KEY as REPLAY
        recovered = run.configuration.get(REPLAY, {}).get('admission', {}).get('delivery')
        if recovered:
            receipt.update(delivered=True, reused_delivery=recovered)
        if terminal is None and run.configuration.get('host_completion'):
            receipt['host_completion']=run.configuration['host_completion']
            receipt['delivered']=False
        if ted_recipe.enabled(run):
            receipt.update(delivered=False, private_ted_recipe=ted_recipe.verified_seal(run))
        from cab_platform import stage_reservations
        stage_reservations.release(run, stage_reservations.current(run), closing=True)
        plan.receipt=receipt;plan.phase='CLOSED';plan.missing=[];plan.save()
        run.review={**run.review,'closure':receipt};run.state='CLOSED';run.stage=run.cycle_steps;run.phase='CLOSED';run.save(update_fields=['review','state','stage','phase','updated'])
        c.event(run,'run-closed',receipt)
        if run.configuration.get('git_worktree'):
            from cab_platform.git_workspaces import retire_closed
            transaction.on_commit(lambda: retire_closed(run_id), robust=True)
        from .run_replacement import link_recovery_on_close
        try:
            link_recovery_on_close(run)
        except (c.Refused, OSError, ValueError) as error:
            log.warning('Association automatique du RUN bloqué indisponible',
                        extra={'run_id':run.run_id, 'code':getattr(error,'code',type(error).__name__)})
    if deferred and receipt['nature'] == 'development' and receipt['delivered'] is False:
        from .run_lifecycle import advance_closed_session
        transaction.on_commit(lambda: advance_closed_session(run), robust=True)
    return receipt
