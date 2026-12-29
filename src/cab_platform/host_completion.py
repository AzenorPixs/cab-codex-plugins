"""Décisions administratives traçables pour le travail hôte sans livraison."""
from copy import deepcopy
from hashlib import sha256
from django.db import transaction
from .core import commands as c
from .core.models import Event,FinalizationPlan,GitDelivery,GitSessionEffect,GitSessionIndex,GitFileReservation,TerminalGitCommit
from .finalization_contract import validate,ContractError


def revised_policy(policy,old_criteria,new_criteria,mode):
    c.require(isinstance(new_criteria,list) and len(new_criteria)==len(old_criteria) and len(set(new_criteria))==len(new_criteria) and all(isinstance(item,str) and 0<len(item)<=4000 for item in new_criteria),'finalization-reframe-criteria-invalid',400)
    mapping=dict(zip(old_criteria,new_criteria));value=deepcopy(policy)
    for rule in value['checks']+value.get('requirements',[]):rule['criteria']=[mapping[item] for item in rule['criteria']]
    try:return validate(value,new_criteria,mode)
    except ContractError as error:raise c.Refused(str(error),400) from None


def require_prequalification(run):
    c.require(not run.operation_set.exists() and not run.finalization_evidence.exists(),'finalization-reframe-after-proof',409)
    c.require(not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),'finalization-reframe-protected',409)


def require_host_policy(run,plan,index):
    c.require(run.mode=='direct' and plan.policy.get('nature')=='development' and not plan.policy.get('review_required'),'host-completion-policy-required',409)
    c.require(not any(rule.get('kind') in ('publication','installation') for rule in plan.policy.get('requirements',[])),'host-completion-delivery-required',409)
    c.require(index is not None and index.state=='RELEASED','host-completion-index-not-released',409)


def admission(actor,data,kind,extra):
    c.require(actor.active and actor.role=='admin','administrator-required',403)
    c.require(set(data)=={'project_id','run_id','request_id','expected_policy_digest','expected_framing_digest','authorization'}|extra,'host-completion-fields-invalid',400)
    c.require(isinstance(data['authorization'],str) and 20<=len(data['authorization'])<=4000,'host-completion-authorization-required',400)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    key=c.identifier(data['request_id']);fingerprint=c.digest(data)
    previous=Event.objects.filter(run=run,kind=kind,data__request_id=key).first()
    if previous:
        c.require(previous.data['fingerprint']==fingerprint,'host-completion-request-conflict',409)
        return run,None,key,fingerprint,previous.data['receipt']
    c.working(run)
    c.require(c.no_pending(run) and not run.suspension and not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),'host-completion-protected',409)
    plan=FinalizationPlan.objects.select_for_update().get(run=run)
    c.require(not plan.receipt and plan.digest==c.digest(plan.policy) and plan.digest==data['expected_policy_digest'] and run.mandate.get('framing_digest')==data['expected_framing_digest'],'finalization-revision-stale',409)
    return run,plan,key,fingerprint,None


@transaction.atomic
def reframe_prequalification(actor,data):
    run,plan,key,fingerprint,previous=admission(actor,data,'finalization-prequalification-reframed',{'criteria'}|({'nature'} if 'nature' in data else set()))
    if previous:return previous
    require_prequalification(run)
    from .core.run_lifecycle import guard
    guard(run,allow_measurement=True)
    c.require(not GitDelivery.objects.filter(run=run).exists() and not GitSessionEffect.objects.filter(run=run).exists() and not TerminalGitCommit.objects.filter(run=run).exists(),'finalization-reframe-protected',409)
    old_policy=deepcopy(plan.policy);old_criteria=list(run.mandate['criteria']);old_digest=plan.digest;old_framing=run.mandate['framing_digest']
    policy=revised_policy(plan.policy,old_criteria,data['criteria'],run.mode)
    if 'nature' in data:
        c.require(plan.policy['nature']=='development' and data['nature']=='delivery' and data['criteria']==old_criteria and any(rule.get('kind')=='publication' for rule in policy['requirements']),'finalization-prequalification-nature-refused',409)
        policy={**policy,'nature':'delivery'}
        try:policy=validate(policy,old_criteria,run.mode)
        except ContractError as error:raise c.Refused(str(error),400) from None
    run.mandate={**run.mandate,'criteria':data['criteria'],'finalization':policy,'decisions':run.mandate.get('decisions',[])+[data['authorization']]}
    run.mandate['framing_digest']=c.digest({k:v for k,v in run.mandate.items() if k not in ('framing_digest','native_source','native_frozen_at','native_source_home','native_source_history')})
    run.save(update_fields=['mandate','updated'])
    plan.policy=policy;plan.digest=c.digest(policy);plan.phase='WAITING';plan.missing=['evidence-required-after-reframe'];plan.save(update_fields=['policy','digest','phase','missing','updated'])
    receipt={'reframed':True,'policy_digest':plan.digest,'framing_digest':run.mandate['framing_digest'],'new_proofs_required':True}
    c.event(run,'finalization-prequalification-reframed',{'request_id':key,'fingerprint':fingerprint,'authority':actor.pk,'authorization':data['authorization'],'previous_criteria':old_criteria,'previous_policy':old_policy,'previous_policy_digest':old_digest,'previous_framing_digest':old_framing,'receipt':receipt})
    return receipt


def reported_ted_git_policy(run, policy, scope):
    from .core.run_evidence import TED_REPORT_SOURCE, reported_ted_events
    from .git_workspaces import source_root
    from .session_delivery import delivery_behavior
    from .ted_host import selected, state

    c.require(policy.get('nature') == 'delivery' and scope and selected(run),
              'delivery-contract-recovery-not-applicable')
    candidates = [
        rule for rule in policy['requirements']
        if rule['producer'] == TED_REPORT_SOURCE and rule['kind'] == 'availability'
        and not rule.get('artifact_group')
    ]
    c.require(len(candidates) == 1, 'ted-git-contract-rule-ambiguous')
    rule_id = candidates[0]['id']
    c.require(not run.finalization_evidence.filter(payload__rule_id=rule_id).exists(),
              'ted-git-contract-rule-already-attested')

    corrected = deepcopy(policy)
    rule = next(rule for rule in corrected['requirements'] if rule['id'] == rule_id)
    rule.update(kind='verification', producer='ted-host')
    try:
        corrected = validate(corrected, run.mandate['criteria'], run.mode)
    except ContractError as error:
        raise c.Refused(str(error), 400) from None
    delivery_behavior(run, scope, corrected)

    record = state(run)
    witness = reported_ted_events(run, record)
    source = source_root(run)
    for name, item in record['files'].items():
        c.require(name in run.mandate['paths'], 'ted-git-contract-source-divergent', details={'path': name})
        fingerprint = item['current']
        path = c.safe_path(source, name, exists=fingerprint is not None)
        actual = sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        c.require(actual == fingerprint,
                  'ted-git-contract-source-divergent', details={'path': name})
    return corrected, rule_id, witness


def recover_reported_ted_git_contract(run, plan, step, data, actor, key, fingerprint, kind):
    from .core.run_evidence import qualified_operations
    from .core.run_lifecycle import archive_state
    from .publication_boundary import frozen
    from .session_delivery import git_only_scope

    c.require(run.mode == 'direct' and run.stage == 10 and step.get('stage') == 10
              and step.get('validated') and type(data['attempt']) is int
              and step.get('attempt') == data['attempt'] and not frozen(run),
              'delivery-contract-recovery-not-applicable')
    c.require(not GitDelivery.objects.filter(run=run).exists()
              and not GitSessionEffect.objects.filter(run=run).exists()
              and not TerminalGitCommit.objects.filter(run=run).exists(),
              'delivery-contract-recovery-effects-protected')
    archive, _ = archive_state(run)
    revision = c.revision(run)
    qualified = qualified_operations(run, revision)
    c.require(all(check['id'] in qualified for check in plan.policy['checks']),
              'ted-git-contract-qualification-stale')
    old_policy = plan.policy
    policy, rule_id, witness = reported_ted_git_policy(run, old_policy, git_only_scope(run))
    c.require(c.revision(run) == revision, 'delivery-contract-recovery-source-changed')

    plan.policy = policy
    plan.digest = c.digest(policy)
    plan.save(update_fields=['policy', 'digest', 'updated'])
    run.mandate = {**run.mandate, 'finalization': policy}
    run.mandate['framing_digest'] = c.digest({
        name: value for name, value in run.mandate.items()
        if name not in ('framing_digest', 'native_source', 'native_frozen_at', 'native_source_history')
    })
    run.save(update_fields=['mandate', 'updated'])
    receipt = {'reframed': True, 'rule_id': rule_id, 'policy_digest': plan.digest,
               'framing_digest': run.mandate['framing_digest'], 'attempt': step['attempt'],
               'source_revision': revision, 'archive_path': archive, 'ted_witness': witness,
               'publication_started': False, 'effects_issued': False}
    c.event(run, kind, {'request_id': key, 'fingerprint': fingerprint, 'authority': actor.pk,
                        'authorization': data['authorization'], 'previous_policy': old_policy,
                        'previous_framing_digest': data['expected_framing_digest'], 'receipt': receipt})
    return receipt


def recover_delivery_contract(actor, data):
    """Corrige le contrat après un refus certain, sans relancer la livraison."""
    from .core.run_lifecycle import archive_state, guard
    from .preexisting_git import git_guard
    from .publication_boundary import KEY as BOUNDARY, frozen
    from .session_delivery import git_only_scope, _index_digest
    from .session_git import _index_path, context, run as git
    from .stage_protocol import KEY as STAGES

    kind = 'finalization-delivery-contract-recovered'
    c.require(actor.pk == 'system-admin' and actor.uid == 0,
              'root-administration-required', 403)
    with git_guard(), transaction.atomic():
        run, plan, key, fingerprint, previous = admission(actor, data, kind, {'attempt'})
        if previous:
            return previous
        guard(run, allow_measurement=True)
        step = run.configuration.get(STAGES, {}).get('current') or {}
        if step.get('stage') == 10:
            return recover_reported_ted_git_contract(run, plan, step, data, actor, key, fingerprint, kind)
        cab = step.get('cab', {})
        scope = git_only_scope(run)
        c.require(run.mode == 'direct' and scope == cab.get('scope') and cab.get('git_only') is True
                  and scope and plan.policy.get('nature') == 'development'
                  and type(data['attempt']) is int and step.get('attempt') == data['attempt']
                  and step.get('stage') == 11 and not step.get('validated')
                  and cab.get('state') == 'FAILED' and cab.get('execution_finished') is True
                  and cab.get('error') == 'session-delivery-not-authorized',
                  'delivery-contract-recovery-not-applicable')
        events = Event.objects.filter(run=run, data__attempt=step['attempt'],
                                     data__reference=cab['reference'])
        dispatch = events.filter(kind='stage-cab-publication-dispatching').last()
        refusal = events.filter(kind='stage-cab-publication-failed',
                                data__error=cab['error'], data__execution_finished=True).last()
        c.require(dispatch is not None and refusal is not None and dispatch.pk < refusal.pk,
                  'delivery-contract-recovery-receipt-missing')
        revision = c.revision(run)
        archive, _ = archive_state(run)
        c.require(frozen(run) and revision == cab.get('source_revision')
                  == run.configuration[BOUNDARY].get('source_revision'),
                  'delivery-contract-recovery-source-changed')

        index = GitSessionIndex.objects.select_for_update().filter(
            change_id=run.change_record_id, session_id=run.coding_session_id, state='OPEN',
        ).first()
        c.require(index is not None and index.keep_ref and index.keep_oid
                  and not GitDelivery.objects.filter(run=run).exists()
                  and not GitDelivery.objects.filter(git_index=index).exists()
                  and not TerminalGitCommit.objects.filter(run=run).exists()
                  and not index.effects.filter(state__in=('INTENT', 'RUNNING', 'UNKNOWN')).exists(),
                  'delivery-contract-recovery-effects-protected')
        project = run.project
        options, env = context(project)
        c.require(index.index_path == _index_path(project, index, options, env),
                  'session-git-index-unavailable')
        index_digest = _index_digest(index.index_path, project.owner_uid)
        kept = git(project, options, env, 'rev-parse', '--verify', index.keep_ref)
        matching = git(project, options, {**env, 'GIT_INDEX_FILE': index.index_path},
                       'diff', '--cached', '--quiet', '--no-ext-diff', index.keep_oid, '--')
        c.require(kept.returncode == 0 and kept.stdout.decode('ascii').strip() == index.keep_oid
                  and matching.returncode == 0
                  and index_digest == _index_digest(index.index_path, project.owner_uid),
                  'delivery-contract-recovery-index-changed')
        try:
            policy = validate({**plan.policy, 'nature': 'delivery'}, run.mandate['criteria'], run.mode)
        except ContractError as error:
            raise c.Refused(str(error), 400) from None
        from .session_delivery import delivery_behavior
        delivery_behavior(run, scope, policy)

        old_policy = plan.policy
        plan.policy = policy
        plan.digest = c.digest(policy)
        run.mandate = {**run.mandate, 'finalization': policy}
        run.mandate['framing_digest'] = c.digest({
            name: value for name, value in run.mandate.items()
            if name not in ('framing_digest', 'native_source', 'native_frozen_at',
                            'native_source_home', 'native_source_history')
        })
        plan.save(update_fields=['policy', 'digest', 'updated'])
        run.save(update_fields=['mandate', 'updated'])
        receipt = {'reframed': True, 'policy_digest': plan.digest,
                   'framing_digest': run.mandate['framing_digest'], 'attempt': step['attempt'],
                   'refusal_event_id': refusal.pk, 'source_revision': revision,
                   'archive_path': archive, 'index_sha256': index_digest, 'publication_started': False}
        c.event(run, kind, {'request_id': key, 'fingerprint': fingerprint, 'authority': actor.pk,
                            'authorization': data['authorization'], 'previous_policy': old_policy,
                            'previous_framing_digest': data['expected_framing_digest'],
                            'dispatch_event_id': dispatch.pk, 'receipt': receipt})
        return receipt


@transaction.atomic
def declare_host_completion(actor,data):
    if 'prepare_local_release' in data:
        return prepare_local_release(actor,data)
    withdrawal = 'withdraw_delivery' in data
    run,plan,key,fingerprint,previous=admission(
        actor,data,'host-completion-authorized',{'withdraw_delivery'} if withdrawal else set(),
    )
    if previous:return previous
    index=GitSessionIndex.objects.select_for_update().filter(change_id=run.change_record_id,session_id=run.coding_session_id).first()
    previous_policy = None
    if withdrawal:
        c.require(
            data['withdraw_delivery'] is True and run.mode == 'direct'
            and plan.policy.get('nature') == 'delivery' and not plan.policy.get('review_required'),
            'host-completion-withdrawal-invalid', 409,
        )
        c.require(
            not GitDelivery.objects.filter(run=run).exists()
            and not TerminalGitCommit.objects.filter(run=run).exists()
            and not run.finalization_evidence.filter(payload__kind__in=['publication', 'installation']).exists(),
            'host-completion-delivery-protected', 409,
        )
        previous_policy = {'policy': plan.policy, 'digest': plan.digest,
                           'criteria': run.mandate['criteria'], 'framing_digest': run.mandate['framing_digest']}
        requirements = [rule for rule in plan.policy['requirements'] if rule['kind'] != 'publication']
        covered = {criterion for rule in plan.policy['checks'] + requirements for criterion in rule['criteria']}
        criteria = [criterion for criterion in run.mandate['criteria'] if criterion in covered]
        candidate = {**plan.policy, 'nature': 'development', 'requirements': requirements}
        try:
            plan.policy = validate(candidate, criteria, run.mode)
        except ContractError as error:
            raise c.Refused(str(error), 400) from error
        plan.digest = c.digest(plan.policy)
        run.mandate = {**run.mandate, 'criteria': criteria, 'finalization': plan.policy}
        run.mandate['framing_digest'] = c.digest({
            k: v for k, v in run.mandate.items()
            if k not in ('framing_digest', 'native_source', 'native_frozen_at', 'native_source_home', 'native_source_history')
        })
        plan.save(update_fields=['policy', 'digest', 'updated'])
        run.save(update_fields=['mandate', 'updated'])
    require_host_policy(run,plan,index)
    c.require(not GitFileReservation.objects.filter(git_index=index,active=True).exists() and not GitDelivery.objects.filter(run=run).exists() and not TerminalGitCommit.objects.filter(run=run).exists(),'host-completion-delivery-protected',409)
    marker={'mode':'host-validated-without-delivery','authority':actor.pk,'authorization':data['authorization'],'request_id':key,'delivered':False}
    previous_terminal=run.configuration.get('terminal_git',{})
    run.configuration={**run.configuration,'terminal_git':{'required':False},'host_completion':marker};run.save(update_fields=['configuration','updated'])
    receipt={'configured':True,'delivery_required':False,'proofs_and_archive_required':True,'index_preserved':True}
    detail = {}
    if previous_policy is not None:
        receipt = {**receipt, 'delivery_withdrawn': True, 'policy_digest': plan.digest,
                   'framing_digest': run.mandate['framing_digest']}
        detail = {'previous_delivery_policy': previous_policy}
    c.event(run,'host-completion-authorized',{'request_id':key,'fingerprint':fingerprint,'previous_terminal_git':previous_terminal,'authority':actor.pk,'authorization':data['authorization'],'receipt':receipt,**detail})
    return receipt


def prepare_local_release(actor,data):
    """Reprend une clôture locale interrompue avant le moindre effet de clôture Git."""
    from django.db import connection
    from .core.models import Lease, StatisticsJob

    fields = {'project_id','run_id','request_id','expected_policy_digest','expected_framing_digest',
              'authorization','prepare_local_release'}
    c.require(actor.active and actor.role == 'admin','administrator-required',403)
    c.require(set(data) == fields and data['prepare_local_release'] is True
              and isinstance(data['authorization'],str) and 20 <= len(data['authorization']) <= 4000,
              'host-completion-fields-invalid',400)
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(%s,%s)',[7348501,7348502])
    run = c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    key = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    previous = Event.objects.filter(run=run,kind='host-completion-prepared',data__request_id=key).first()
    if previous:
        c.require(previous.data['fingerprint'] == fingerprint,'host-completion-request-conflict',409)
        return previous.data['receipt']
    plan = FinalizationPlan.objects.select_for_update().get(run=run)
    c.require(plan.digest == data['expected_policy_digest'] == c.digest(plan.policy)
              and run.mandate.get('framing_digest') == data['expected_framing_digest'],
              'finalization-revision-stale',409)
    c.require(run.mode == 'direct' and run.state == 'FINALIZING' and run.suspension == 'PAUSE'
              and plan.phase == 'FINALIZING' and plan.missing == ['statistics-project-busy']
              and plan.policy.get('nature') == 'development' and not plan.policy.get('review_required')
              and not plan.receipt and not run.review and not run.mandate.get('native_frozen_at'),
              'host-completion-prepare-protected',409)
    c.require(c.no_pending(run) and not GitDelivery.objects.filter(run=run).exists()
              and not TerminalGitCommit.objects.filter(run=run).exists()
              and not Lease.objects.filter(run=run,state='HELD').exists()
              and not StatisticsJob.objects.filter(project=run.project,
                  request_id__startswith=f'AUTO-FINALIZE-{run.pk}-').exists()
              and not any(rule.get('kind') in ('publication','installation') for rule in plan.policy['requirements']),
              'host-completion-delivery-protected',409)
    old = {'state':run.state,'suspension':run.suspension,'configuration':run.configuration,
           'phase':plan.phase,'missing':plan.missing}
    marker = {'mode':'host-validated-without-delivery','authority':actor.pk,
              'authorization':data['authorization'],'request_id':key,'delivered':False}
    run.configuration = {**run.configuration,'terminal_git':{'required':False},'host_completion':marker}
    run.state = 'FINALIZATION_PENDING'
    run.save(update_fields=['configuration','state','updated'])
    plan.phase = 'WAITING'
    plan.missing = ['session-git-reservations-active']
    plan.save(update_fields=['phase','missing','updated'])
    receipt = {'prepared':True,'state':run.state,'suspension':run.suspension,'delivered':False}
    c.event(run,'host-completion-prepared',{'request_id':key,'fingerprint':fingerprint,
            'previous':old,'authorization':data['authorization'],'authority':actor.pk,'receipt':receipt})
    return receipt


def verify_unpublished_stage(project,index,receipt):
    from pathlib import Path
    from .git_commit_remove import context,run as git_run
    from .session_delivery import _index_digest
    c.require(receipt.get('phase')=='prepared','stage-cancel-snapshot-present',409)
    c.require(receipt.get('index_path')==index.index_path and receipt.get('base_oid')==index.base_head and not Path(index.index_path+'.lock').exists(),'stage-cancel-index-changed',409)
    digest=_index_digest(index.index_path,project.owner_uid);options,env=context(project)
    previous=receipt.get('previous_keep_oid')
    if previous:
        c.require(index.keep_oid==previous and index.keep_ref==receipt.get('keep_ref'),
                  'stage-cancel-snapshot-changed',409)
        for field,expected in (('keep_ref',previous),('base_ref',index.base_head)):
            result=git_run(project,options,env,'rev-parse','--verify','--quiet',receipt[field])
            c.require(result.returncode==0 and result.stdout.decode().strip()==expected,
                      'stage-cancel-reference-changed',409)
        own={**env,'GIT_INDEX_FILE':index.index_path}
        same=git_run(project,options,own,'diff','--cached','--quiet','--no-ext-diff',previous,'--')
        c.require(same.returncode==0,'stage-cancel-index-changed',409)
        c.require(_index_digest(index.index_path,project.owner_uid)==digest,'stage-cancel-index-changed',409)
        return {'index_sha256':digest,'base_oid':index.base_head,'retained_snapshot':previous,
                'index_preserved':True,'no_new_snapshot':True}
    c.require(not index.keep_ref and not index.keep_oid,'stage-cancel-snapshot-present',409)
    for field in ('keep_ref','base_ref'):
        result=git_run(project,options,env,'rev-parse','--verify','--quiet',receipt[field])
        c.require(result.returncode==1,'stage-cancel-reference-present',409)
    own={**env,'GIT_INDEX_FILE':index.index_path}
    result=git_run(project,options,own,'diff','--cached','--quiet','--no-ext-diff',index.base_head,'--')
    c.require(result.returncode==0,'stage-cancel-snapshot-present',409)
    c.require(_index_digest(index.index_path,project.owner_uid)==digest,'stage-cancel-index-changed',409)
    return {'index_sha256':digest,'base_oid':index.base_head,'no_snapshot':True,'no_references':True}


def cancel_unpublished_stage(actor,data):
    import os
    from pathlib import Path
    from django.db import connection
    from .core.models import Lease,Operation
    from .session_git import _index_path
    from .git_commit_remove import context
    c.require(actor.active and actor.role=='admin','administrator-required',403)
    c.require(set(data)=={'project_id','run_id','effect_id','request_id','expected_receipt_digest','authorization'} and isinstance(data['authorization'],str) and len(data['authorization'])>=20,'stage-cancel-fields-invalid',400)
    with connection.cursor() as cursor:cursor.execute('SELECT pg_advisory_lock(%s,%s)',[7348501,7348502])
    try:
        with transaction.atomic():
            run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
            key=c.identifier(data['request_id']);fingerprint=c.digest(data)
            previous=Event.objects.filter(run=run,kind='git-stage-aborted-on-proof',data__request_id=key).first()
            if previous:
                c.require(previous.data['fingerprint']==fingerprint,'stage-cancel-request-conflict',409)
                return previous.data['receipt']
            c.working(run)
            c.require(run.mode=='direct' and not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),'stage-cancel-protected',409)
            effect=GitSessionEffect.objects.select_for_update().get(pk=data['effect_id'],run=run)
            index=GitSessionIndex.objects.select_for_update().get(pk=effect.git_index_id)
            c.require(effect.state=='UNKNOWN' and index.state=='UNKNOWN' and c.digest(effect.receipt)==data['expected_receipt_digest'],'stage-cancel-state-changed',409)
            c.require(not GitSessionEffect.objects.filter(run=run,state__in=['INTENT','RUNNING','UNKNOWN']).exclude(pk=effect.pk).exists() and not Operation.objects.filter(run=run).exclude(state__in=c.TERMINAL).exists() and not Lease.objects.filter(run=run,state='HELD').exists() and not GitDelivery.objects.filter(run=run).exists() and not TerminalGitCommit.objects.filter(run=run).exists(),'stage-cancel-effects-protected',409)
            options,env=context(run.project)
            c.require(index.index_path==_index_path(run.project,index,options,env),'stage-cancel-index-changed',409)
            proof=verify_unpublished_stage(run.project,index,effect.receipt)
            backup=None
            if not proof.get('retained_snapshot'):
                backup=index.index_path+'.aborted-'+str(effect.pk)
                c.require(not os.path.lexists(backup),'stage-cancel-backup-exists',409)
                os.rename(index.index_path,backup)
            effect.state='CANCELLED';effect.save(update_fields=['state','updated'])
            index.state='OPEN' if proof.get('retained_snapshot') else 'PENDING'
            index.save(update_fields=['state','updated'])
            receipt={'cancelled':True,'effect_id':effect.pk,'original_receipt_preserved':True,'index_backup':backup,**proof}
            c.event(run,'git-stage-aborted-on-proof',{'request_id':key,'fingerprint':fingerprint,'authority':actor.pk,'authorization':data['authorization'],'original_receipt_digest':data['expected_receipt_digest'],'receipt':receipt})
            return receipt
    finally:
        with connection.cursor() as cursor:cursor.execute('SELECT pg_advisory_unlock(%s,%s)',[7348501,7348502])
