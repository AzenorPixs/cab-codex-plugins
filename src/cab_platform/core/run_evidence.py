"""Registre immutable ; seules les autorités déclarées attestent des faits."""
import re
import copy
from django.db import transaction
from cab_platform.finalization_contract import validate,replace_check_argv,ContractError,KINDS,TED_RECIPE
from . import commands as c
from .models import Actor,Event,EvidenceProducer,FinalizationPlan,Operation,Run,RunEvidence,SystemUpdate

def validate_policy(run,policy):
    from cab_platform.ted_recipe import enabled as private_recipe

    if isinstance(policy, dict):
        c.require((policy.get('nature') == TED_RECIPE) == private_recipe(run),
                  'ted-recipe-policy-immutable', 403)
    if run.configuration.get('refactoring') and isinstance(policy, dict):
        c.require(not policy.get('target_version') and not policy.get('post_close_cabu')
                  and policy.get('nature','development') in ('development','delivery'),
                  'refactoring-profile-invalid', 400)
    try:return validate(policy,run.mandate['criteria'],run.mode)
    except ContractError as error:raise c.Refused(str(error),400) from error

def require_change_policy(run,value):
    from cab_platform.finalization_contract import require_change_policy as check
    from cab_platform.session_delivery import git_only_scope
    try:check(value,run.mode)
    except ContractError as error:raise c.Refused(str(error),400) from error
    if git_only_scope(run):
        c.require(value.get('nature') == 'delivery', 'session-delivery-contract-required', 400)

def initialize(run,policy=None):
    value=validate_policy(run,policy) if policy is not None else {}
    require_change_policy(run,value)
    return FinalizationPlan.objects.create(run=run,policy=value,digest=c.digest(value) if value else '',missing=[] if value else ['finalization-contract-required'])

@transaction.atomic
def host_check(actor,data):
    c.require(actor.active and actor.role=='admin','administrator-required',403)
    c.require(set(data)=={'project_id','run_id','request_id','check_id','expected_policy_digest','reason'},'host-check-fields-invalid',400)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.working(run)
    c.require(run.mode=='direct' and not run.suspension and not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),'host-check-protected')
    plan=FinalizationPlan.objects.select_for_update().get(run=run)
    c.require(not plan.receipt and plan.digest==data['expected_policy_digest'] and plan.digest==c.digest(plan.policy),'finalization-revision-stale')
    reason=data['reason'];c.require(isinstance(reason,str) and 10<=len(reason.strip())<=4000,'host-check-reason-required',400)
    check=next((item for item in plan.policy['checks'] if item['id']==data['check_id']),None)
    c.require(check and check['executor']=='local','host-check-invalid',400)
    from cab_platform.docker_test_bank import requested
    from .run_lifecycle import guard
    guard(run,allow_measurement=True,allow_held_resources=requested(check['argv']))
    key=c.identifier(data['request_id'])
    payload={'project_id':run.project_id,'run_id':run.run_id,'session_id':run.session_id,'generation':run.generation,'request_id':key,'kind':'local','argv':check['argv'],'timeout_ms':120000,'host_authorization':{'check_id':check['id'],'policy_digest':plan.digest,'check_revision':plan.check_revisions.get(check['id'],1),'administrator':actor.pk,'reason':reason}}
    op,created=c.start_operation(run.actor,payload,host_authorized=True)
    if created:c.event(run,'host-check-authorized',{'request_id':key,'administrator':actor.pk,'check_id':check['id'],'policy_digest':plan.digest,'input_digest':op.input_digest,'reason':reason})
    return op,created

@transaction.atomic
def configure(actor,data):
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.require(run.actor_id==actor.pk if run.mode=='direct' else run.mandate.get('orchestrator_id')==actor.pk,'finalization-authority-required',403)
    value=validate_policy(run,data['policy'])
    plan=FinalizationPlan.objects.filter(run=run).first()
    if plan and plan.policy==value:return {'policy':plan.policy,'digest':plan.digest}
    require_change_policy(run,value)
    c.working(run)
    from .run_lifecycle import guard
    guard(run,allow_measurement=True)
    c.require(not run.operation_set.exists() and not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id') and not run.finalization_evidence.exists(),'finalization-adoption-not-safe')
    c.require(not plan or not plan.receipt,'finalization-adoption-not-safe')
    old_policy=copy.deepcopy(plan.policy) if plan else {};old_digest=plan.digest if plan else ''
    if old_policy:
        c.require(run.source_revision==c.revision(run),'finalization-preflight-source-changed')
        c.require(value['nature']==old_policy['nature'] and (not old_policy['review_required'] or value['review_required']),'finalization-reserved-policy-changed')
    if plan is None:plan=initialize(run,value)
    else:plan.policy=value;plan.digest=c.digest(value);plan.missing=[];plan.save()
    previous_framing=run.mandate.get('framing_digest')
    run.mandate={**run.mandate,'finalization':value}
    run.mandate['framing_digest']=c.digest({key:item for key,item in run.mandate.items() if key not in ('framing_digest','native_source','native_frozen_at','native_source_home','native_source_history')})
    run.save(update_fields=['mandate','updated'])
    c.event(run,'finalization-configured',{'policy_digest':plan.digest,'authorizer':actor.pk,'old_policy':old_policy,'old_digest':old_digest,'policy':value,'previous_framing_digest':previous_framing,'framing_digest':run.mandate['framing_digest'],'preflight_correction':bool(old_policy)})
    return {'policy':plan.policy,'digest':plan.digest}

def contested_evidence_ids(run):
    """Les exclusions sont des événements ; les preuves originales restent intactes."""
    return set(Event.objects.filter(run=run,kind='finalization-check-contested').values_list('data__evidence_id',flat=True))


@transaction.atomic
def contest_check(actor,data):
    c.require(actor.active and actor.role=='admin','administrator-required',403)
    fields={'project_id','run_id','request_id','expected_policy_digest','check_id','operation_id','evidence_id','expected_evidence_digest','expected_receipt_digest','argv','reason','authorization'}
    c.require(set(data)==fields,'finalization-contest-fields-invalid',400)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    key=c.identifier(data['request_id']);fingerprint=c.digest(data)
    previous=Event.objects.filter(run=run,kind='finalization-check-contested',data__request_id=key).first()
    if previous:
        c.require(previous.data['input_digest']==fingerprint,'finalization-contest-request-conflict')
        return previous.data['receipt']
    c.working(run)
    from .run_lifecycle import guard
    guard(run,allow_measurement=True)
    c.require(not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),'finalization-contest-protected')
    plan=FinalizationPlan.objects.select_for_update().filter(run=run).first()
    c.require(plan and plan.policy and not plan.receipt,'finalization-contract-required')
    c.require(plan.digest==data['expected_policy_digest'] and plan.digest==c.digest(plan.policy),'finalization-contest-stale')
    for field in ('reason','authorization'):
        value=data[field]
        c.require(isinstance(value,str) and 10<=len(value.strip())<=4000,'finalization-contest-'+field+'-required',400)
    c.require(type(data['operation_id']) is int and type(data['evidence_id']) is int,'finalization-contest-identity-invalid',400)
    check=next((item for item in plan.policy['checks'] if item['id']==data['check_id']),None)
    c.require(check is not None,'finalization-check-unknown',400)
    version=plan.check_revisions.get(check['id'],1)
    proof=RunEvidence.objects.select_for_update().filter(run=run,pk=data['evidence_id'],source='cab-operation').first()
    operation=Operation.objects.select_for_update().filter(run=run,pk=data['operation_id']).first()
    c.require(proof is not None and operation is not None,'finalization-contest-proof-not-found')
    c.require(proof.pk not in contested_evidence_ids(run),'finalization-evidence-already-contested')
    current=run.finalization_evidence.filter(source='cab-operation',payload__rule_id=check['id']).exclude(pk__in=contested_evidence_ids(run)).order_by('-pk').first()
    c.require(current is not None and current.pk==proof.pk,'finalization-contest-proof-not-current')
    c.require(proof.digest==data['expected_evidence_digest']==c.digest(proof.payload),'finalization-contest-proof-stale')
    payload=proof.payload
    c.require(payload.get('scope')==identity(run) and payload.get('rule_id')==check['id'] and payload.get('check_revision',1)==version and payload.get('operation_id')==operation.pk,'finalization-contest-proof-divergent')
    c.require(payload.get('source_revision')==c.revision(run),'finalization-contest-source-stale')
    c.require(operation.state=='COMPLETED' and operation.receipt.get('exit_code')==0 and payload.get('result')=='passed','finalization-contest-success-required')
    c.require(operation.receipt_digest==data['expected_receipt_digest']==payload.get('receipt_digest')==c.digest(operation.receipt),'finalization-contest-receipt-stale')
    c.require(operation.request.get('argv')==check['argv'] and payload.get('source_revision')==operation.source_revision and payload.get('source_after')==operation.source_revision,'finalization-contest-operation-divergent')
    try:value=replace_check_argv(plan.policy,check['id'],data['argv'])
    except ContractError as error:raise c.Refused(str(error),400) from error
    value=validate_policy(run,value);old_policy=copy.deepcopy(plan.policy);old_digest=plan.digest
    plan.policy=value;plan.digest=c.digest(value);plan.check_revisions={**plan.check_revisions,check['id']:version+1}
    plan.phase='WAITING';plan.missing=['evidence:'+check['id']+':contested'];plan.save()
    receipt={'request_id':key,'check_id':check['id'],'operation_id':operation.pk,'evidence_id':proof.pk,'evidence_digest':proof.digest,'receipt_digest':operation.receipt_digest,'previous_policy_digest':old_digest,'policy_digest':plan.digest,'check_revision':version+1,'new_execution_required':True,'effects_issued':False}
    c.event(run,'finalization-check-contested',{'request_id':key,'input_digest':fingerprint,'actor':actor.pk,'reason':data['reason'],'authorization':data['authorization'],'evidence_id':proof.pk,'evidence_digest':proof.digest,'old_policy':old_policy,'new_policy':value,'receipt':receipt})
    return receipt


@transaction.atomic
def revise_check(actor,data):
    c.require(set(data)=={'project_id','run_id','request_id','expected_policy_digest','check_id','argv','reason'},'finalization-revision-fields-invalid',400)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True)
    key=c.identifier(data['request_id']);fingerprint=c.digest(data)
    previous=Event.objects.filter(run=run,kind='finalization-check-revised',data__request_id=key).first()
    if previous:
        c.require(previous.data['input_digest']==fingerprint,'finalization-revision-request-conflict')
        return previous.data['receipt']
    c.working(run)
    from .run_lifecycle import guard
    guard(run, allow_measurement=True, allow_held_resources=True)
    c.require(not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),'finalization-revision-protected')
    plan=FinalizationPlan.objects.select_for_update().filter(run=run).first()
    c.require(plan and plan.policy and not plan.receipt,'finalization-contract-required')
    c.require(plan.digest==data['expected_policy_digest'] and plan.digest==c.digest(plan.policy),'finalization-revision-stale')
    reason=data['reason'];c.require(isinstance(reason,str) and 10<=len(reason.strip())<=4000,'finalization-revision-reason-required',400)
    try:value=replace_check_argv(plan.policy,data['check_id'],data['argv'])
    except ContractError as error:raise c.Refused(str(error),400) from error
    value=validate_policy(run,value)
    check=next(item for item in plan.policy['checks'] if item['id']==data['check_id'])
    version=plan.check_revisions.get(check['id'],1)
    latest=run.finalization_evidence.filter(source='cab-operation',payload__rule_id=check['id']).exclude(pk__in=contested_evidence_ids(run)).order_by('-pk').first()
    current=c.revision(run)
    c.require(not (latest and latest.payload.get('check_revision',1)==version and latest.payload.get('result')=='passed' and latest.payload.get('source_revision')==current),'finalization-check-already-passed')
    old_policy=plan.policy;old_digest=plan.digest
    plan.policy=value;plan.digest=c.digest(value);plan.check_revisions={**plan.check_revisions,check['id']:version+1}
    plan.phase='WAITING';plan.missing=['evidence:'+check['id']+':check-revised'];plan.save()
    receipt={'request_id':key,'check_id':check['id'],'check_revision':version+1,'previous_policy_digest':old_digest,'policy_digest':plan.digest,'new_execution_required':True,'effects_issued':False}
    c.event(run,'finalization-check-revised',{'request_id':key,'input_digest':fingerprint,'actor':actor.pk,'reason':reason,'source_revision':current,'old_policy':old_policy,'new_policy':value,'receipt':receipt})
    return receipt

@transaction.atomic
def retarget_release(actor,data):
    """Corriger uniquement la cible de patch après un échec CABU avéré."""
    c.require(set(data)=={'project_id','run_id','request_id','expected_policy_digest','target_version','update_request_id','reason'},'finalization-retarget-fields-invalid',400)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.require(actor.role=='admin' or (run.actor_id==actor.pk if run.mode=='direct' else run.mandate.get('orchestrator_id')==actor.pk),'finalization-authority-required',403)
    key=c.identifier(data['request_id']);fingerprint=c.digest(data)
    previous=Event.objects.filter(run=run,kind='finalization-release-retargeted',data__request_id=key).first()
    if previous:
        c.require(previous.data['input_digest']==fingerprint,'finalization-retarget-request-conflict')
        return previous.data['receipt']
    c.working(run)
    from .run_lifecycle import guard
    guard(run,allow_measurement=True)
    c.require(not run.review and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id'),'finalization-revision-protected')
    plan=FinalizationPlan.objects.select_for_update().get(run=run)
    c.require(not plan.receipt and plan.digest==data['expected_policy_digest'] and plan.digest==c.digest(plan.policy),'finalization-revision-stale')
    old=plan.policy.get('target_version','');new=data['target_version']
    from cab_platform.versioning import VersionError, numeric_parts
    try:before,after=numeric_parts(old),numeric_parts(new)
    except VersionError:raise c.Refused('finalization-patch-required',400) from None
    c.require(len(after)==len(before) and after[:-1]==before[:-1] and after[-1]==before[-1]+1,
              'finalization-patch-required',400)
    failed=SystemUpdate.objects.select_for_update().filter(pk=plan.policy.get('update_request_id'),state='FAILED',target_version=old).first()
    c.require(failed is not None and (failed.actor_id==run.actor_id or actor.role=='admin'),'finalization-failed-update-required')
    c.require(not run.finalization_evidence.filter(source='cab-update',payload__result='passed').exists(),'finalization-release-already-proven')
    update_key=c.identifier(data['update_request_id'])
    c.require(update_key!=failed.pk and not SystemUpdate.objects.filter(pk=update_key).exists(),'finalization-new-update-required')
    reason=data['reason'];c.require(isinstance(reason,str) and 10<=len(reason.strip())<=4000,'finalization-revision-reason-required',400)
    old_policy=copy.deepcopy(plan.policy);old_mandate=copy.deepcopy(run.mandate)
    # Seule la version littérale change dans les critères, jamais leur contenu métier.
    replace=lambda value:re.sub(r'(?<![0-9.])'+re.escape(old)+r'(?![0-9.])',new,value)
    run.mandate={**run.mandate,'criteria':[replace(value) for value in run.mandate['criteria']]}
    value=copy.deepcopy(plan.policy);value['target_version']=new;value['update_request_id']=update_key
    for rule in value['checks']+value['requirements']:rule['criteria']=[replace(item) for item in rule['criteria']]
    value=validate_policy(run,value);plan.policy=value;plan.digest=c.digest(value);plan.phase='WAITING';plan.missing=['evidence:new-corrective-release-required'];plan.save()
    run.mandate['finalization']=value
    run.mandate['framing_digest']=c.digest({key:value for key,value in run.mandate.items() if key not in ('framing_digest','native_source','native_frozen_at','native_source_home','native_source_history')})
    run.save(update_fields=['mandate','updated'])
    receipt={'request_id':key,'previous_version':old,'target_version':new,'previous_update_request_id':failed.pk,'update_request_id':update_key,'policy_digest':plan.digest,'effects_issued':False}
    c.event(run,'finalization-release-retargeted',{'request_id':key,'input_digest':fingerprint,'actor':actor.pk,'reason':reason,'old_policy':old_policy,'old_mandate':old_mandate,'failed_update':{'id':failed.pk,'state':failed.state,'result':failed.result},'new_policy':value,'receipt':receipt})
    return receipt

@transaction.atomic
def store(run,source,key,payload):
    c.identifier(key);fingerprint=c.digest(payload)
    current=Run.objects.select_for_update().get(pk=run.pk)
    previous=RunEvidence.objects.filter(run=run,source=source,evidence_id=key).first()
    if previous:
        c.require(previous.digest==fingerprint,'evidence-identity-conflict');return previous
    c.require(current.state!='CLOSED','evidence-run-closed')
    row,created=RunEvidence.objects.get_or_create(run=run,source=source,evidence_id=key,defaults={'payload':payload,'digest':fingerprint})
    c.require(row.digest==fingerprint,'evidence-identity-conflict')
    if created:c.event(run,'finalization-evidence-recorded',{'evidence_id':row.pk,'source':source,'digest':fingerprint})
    return row

def check_input_revision(run, check):
    """Empreinte explicite, à défaut la preuve reste liée à la révision complète."""
    from hashlib import sha256
    from cab_platform import __version__
    from cab_platform.git_workspaces import source_root

    inputs = check.get('inputs')
    if not inputs:
        return None
    root = source_root(run)
    allowed = run.mandate['paths']
    entries = []
    active = 'openspec/changes/' + run.change
    try:
        for name in sorted(inputs):
            actual = name
            if name.startswith(active + '/') and not (root / active).is_dir():
                archives = list((root / 'openspec/changes/archive').glob('????-??-??-' + run.change))
                if len(archives) != 1:
                    return None
                actual = str(archives[0].relative_to(root)) + name[len(active):]
            if not any(path == item or path.startswith(item + '/') for path in (name, actual) for item in allowed):
                return None
            file = c.safe_path(root, actual)
            if not file.is_file() or file.stat().st_size > 64 * 1024 * 1024:
                return None
            mode = file.stat().st_mode & 0o777
            if check.get('input_mode') == 'readable-content':
                import os
                from cab_platform.os_access import accessible

                if not accessible(file, run.project.owner_uid, os.R_OK):
                    return None
                mode &= 0o111
            entries.append([name, mode, sha256(file.read_bytes()).hexdigest()])
    except (OSError, ValueError, c.Refused):
        return None
    return c.digest([__version__, entries])


def same_check_inputs(run, check, payload):
    expected = payload.get('input_revision')
    return bool(expected and expected == check_input_revision(run, check))


def qualified_operations(run, revision=None):
    """Retrouve uniquement des opérations passées et des preuves authentifiées."""
    from .models import Operation

    revision = c.revision(run) if revision is None else revision
    plan = FinalizationPlan.objects.filter(run=run).first()
    if not plan:
        return {}
    result = {}
    contested = contested_evidence_ids(run)
    for check in plan.policy.get('checks', []):
        key = check['id']
        evidence = run.finalization_evidence.filter(source='cab-operation', payload__rule_id=key
                                                    ).exclude(pk__in=contested).order_by('-pk').first()
        if evidence is None:
            continue
        payload = evidence.payload
        if (evidence.digest != c.digest(payload) or payload.get('scope') != identity(run)
                or payload.get('result') != 'passed'
                or payload.get('check_revision', 1) != plan.check_revisions.get(key, 1)
                or payload.get('source_revision') != revision and not same_check_inputs(run, check, payload)):
            continue
        op = Operation.objects.filter(run=run, pk=payload.get('operation_id'), state='COMPLETED',
                                      receipt__exit_code=0).first()
        if (op and op.request.get('argv') == check['argv'] and op.receipt_digest == payload.get('receipt_digest')
                and payload.get('source_after') == op.source_revision):
            result[key] = op.pk
    return result


def all_checks_qualified(run, revision=None):
    plan = FinalizationPlan.objects.filter(run=run).first()
    checks = plan.policy.get('checks', []) if plan else []
    return bool(checks) and len(qualified_operations(run, revision)) == len(checks)


def operation_completed(op):
    plan=FinalizationPlan.objects.filter(run=op.run).first()
    if not plan or not plan.policy:return
    matches=[check for check in plan.policy['checks'] if check['argv']==op.request.get('argv') and check['executor']==op.request.get('kind') and (check['executor']!='external' or check['adapter_id']==op.request.get('adapter_id'))]
    if not matches:return
    try:after=c.revision(op.run)
    except (c.Refused,OSError,ValueError):after=None
    for check in matches:
        payload={'rule_id':check['id'],'check_revision':plan.check_revisions.get(check['id'],1),'kind':'verification','result':'passed' if op.state=='COMPLETED' and op.receipt.get('exit_code')==0 and op.source_revision==after else 'unavailable' if after is None else 'failed','source_revision':op.source_revision,'source_after':after,'operation_id':op.pk,'request_id':op.request_id,'receipt_digest':op.receipt_digest,'exit_code':op.receipt.get('exit_code'),'scope':identity(op.run)}
        if payload['result'] == 'passed' and check.get('inputs'):
            scoped = check_input_revision(op.run, check)
            if scoped and c.revision(op.run) == after:
                payload['input_revision'] = scoped
        store(op.run,'cab-operation',check['id']+':'+op.request_id if len(check['id']+':'+op.request_id)<=200 else c.digest([check['id'],op.request_id]),payload)

def identity(run):return {'project_id':run.project_id,'run_id':run.run_id,'session_id':run.session_id,'change':run.change,'generation':run.generation}

@transaction.atomic
def register_producer(actor,data):
    c.require(actor.role=='admin' and actor.active,'administrator-required',403)
    owner=Actor.objects.get(pk=data['actor_id']);c.require(owner.active and owner.role=='collector','evidence-collector-required',403)
    c.require(owner.projects.filter(pk=data['project_id']).exists(),'project-not-authorized',403)
    kinds=data['kinds'];c.require(isinstance(kinds,list) and kinds and all(k in KINDS for k in kinds),'evidence-kinds-invalid',400)
    key=c.identifier(data['producer_id']);c.require(key!='cab-update','evidence-producer-reserved',400)
    producer,created=EvidenceProducer.objects.get_or_create(pk=key,defaults={'project_id':data['project_id'],'actor':owner,'kinds':sorted(set(kinds))})
    c.require(producer.actor_id==owner.pk and producer.project_id==data['project_id'] and producer.kinds==sorted(set(kinds)) and producer.active,'evidence-producer-conflict')
    return {'producer_id':producer.pk,'actor_id':producer.actor_id,'project_id':producer.project_id,'kinds':producer.kinds}

def disable_producer(actor,data):
    c.require(actor.active and actor.role=='admin','administrator-required',403)
    producer=EvidenceProducer.objects.get(pk=data['producer_id']);producer.active=False;producer.save(update_fields=['active'])
    return {'producer_id':producer.pk,'active':False}

@transaction.atomic
def attest(actor,data):
    c.require(set(data)<={'project_id','run_id','session_id','change','generation','producer_id','evidence_id','rule_id','kind','result','source_revision','artifact_sha256','reference','exit_code'},'evidence-fields-invalid',400)
    producer=EvidenceProducer.objects.filter(pk=data.get('producer_id'),actor=actor,project_id=data.get('project_id'),active=True).first()
    c.require(producer and actor.active and actor.role=='collector','evidence-producer-not-authorized',403)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.require(identity(run)=={key:data.get(key) for key in identity(run)},'evidence-scope-divergent')
    c.require(data.get('kind') in producer.kinds,'evidence-kind-not-authorized',403)
    plan=FinalizationPlan.objects.filter(run=run).first();c.require(plan and plan.policy,'finalization-contract-required')
    rule=next((rule for rule in plan.policy['requirements'] if rule['id']==data.get('rule_id')),None)
    c.require(rule and rule['producer']==producer.pk and rule['kind']==data.get('kind'),'evidence-rule-divergent')
    c.require(data.get('result') in ('passed','failed','unavailable'),'evidence-result-invalid',400)
    c.require(isinstance(data.get('source_revision'),str) and re.fullmatch('[a-f0-9]{64}',data['source_revision']),'evidence-revision-invalid',400)
    if rule['kind'] in ('publication','installation','availability') and data['result']=='passed':c.require(isinstance(data.get('artifact_sha256'),str) and re.fullmatch('[a-f0-9]{64}',data['artifact_sha256']),'evidence-artifact-required',400)
    if rule['kind']=='verification' and data['result']=='passed':c.require(type(data.get('exit_code')) is int and data['exit_code']==0,'evidence-exit-required',400)
    reference=data.get('reference');c.require(isinstance(reference,str) and c.ID.fullmatch(reference),'evidence-reference-required',400)
    payload={'rule_id':rule['id'],'kind':rule['kind'],'result':data['result'],'source_revision':data['source_revision'],'artifact_sha256':data.get('artifact_sha256'),'reference':reference,'exit_code':data.get('exit_code'),'scope':identity(run),'producer_actor':actor.pk}
    row=store(run,'producer:'+producer.pk,data['evidence_id'],payload)
    return {'evidence_id':row.pk,'digest':row.digest,'source':row.source}

TED_REPORT_SOURCE = 'cab-ted'


def ted_report_rule(rule):
    return rule.get('producer') == 'ted-host' and rule.get('kind') == 'verification'


def reported_ted_events(run, record):
    from cab_platform.ted_host import deployment_digest, live_consumer, live_options, live_revision
    from cab_platform.ted_live_evidence import DIGEST

    proof = record.get('live_proof', {})
    consumer = live_consumer(record)
    c.require(record.get('state') == 'REPORTED' and record.get('review') == deployment_digest(record)
              and proof.get('digest') == live_revision(record)
              and proof.get('consumer') == consumer.name
              and proof.get('deployment_root') == consumer.deployment_root
              and record.get('live_checks') and proof.get('checks') == record['live_checks']
              and proof.get('components') == live_options(record).get('components')
              and DIGEST.fullmatch(proof['digest']), 'ted-finalization-proof-divergent')

    reviewed = {**record, 'state': 'REVIEWED'}
    active = {**record, 'state': 'ACTIVE'}
    del active['review']
    events = Event.objects.filter(run=run, data__test_target='active-host')
    report = events.filter(kind='ted-report', data__state='REPORTED',
                           data__digest=c.digest(record), data__actor=run.actor_id).order_by('-pk').first()
    c.require(report is not None, 'ted-finalization-report-missing')
    review = events.filter(kind='ted-review', data__state='REVIEWED', data__digest=c.digest(reviewed),
                           pk__lt=report.pk).order_by('-pk').first()
    c.require(review is not None, 'ted-finalization-review-missing')
    live = events.filter(kind='ted-live_check', data__state='ACTIVE', data__digest=c.digest(active),
                         pk__lt=review.pk).order_by('-pk').first()
    c.require(live is not None, 'ted-finalization-live-check-missing')

    tests = Operation.objects.filter(
        run=run, request__generation=run.generation, state='COMPLETED', receipt__exit_code=0,
        request__phase__in=('test', 'verification'), request__ted_environment=record['review'],
        receipt__ted_environment=record['review'], updated__lte=report.created,
    ).order_by('pk')
    test = next((item for item in tests if item.receipt_digest == c.digest(item.receipt)), None)
    c.require(test is not None, 'ted-finalization-test-missing')
    return {'report_event': report.pk, 'review_event': review.pk, 'live_event': live.pk,
            'test_operation': test.pk, 'test_receipt_digest': test.receipt_digest,
            'report_digest': c.digest(record), 'ted_revision': record['review']}


def verify_reported_ted_commit(delivery, record, git_proof=None):
    from hashlib import sha256
    from pathlib import PurePosixPath
    from cab_platform.git_commit_remove import OID, context
    from cab_platform.session_delivery import _git

    commit = delivery.commit_oid
    c.require(OID.fullmatch(commit or ''), 'ted-finalization-commit-missing')
    project = delivery.project
    options, env = context(project)
    merged = git_proof['paths'] if git_proof else {}
    c.require(set(merged) <= set(record['files']), 'ted-finalization-source-unsafe')
    for name, item in record['files'].items():
        if item['baseline'] == item['current'] and name not in merged:
            continue
        expected = item['current']
        if name in merged:
            c.require(merged[name]['ted_sha256'] == expected, 'ted-finalization-commit-divergent')
            expected = merged[name]['git_sha256']
        path = PurePosixPath(name)
        c.require(path.parts and str(path) == name and not path.is_absolute()
                  and not any(part in ('..', '.') or part in c.PROTECTED for part in path.parts)
                  and not c.SECRET.search(name), 'ted-finalization-source-unsafe')
        result = _git(project, options, env, 'cat-file', 'blob', f'{commit}:{name}')
        c.require(result.returncode == 0 and sha256(result.stdout).hexdigest() == expected,
                  'ted-finalization-commit-divergent')


def capture_reported_ted(plan):
    from cab_platform.git_workspaces import source_projection_delivery
    from cab_platform.ted_host import git_merge_proof, selected, state

    rules = [rule for rule in plan.policy['requirements'] if ted_report_rule(rule)]
    run = plan.run
    if not rules or not selected(run):
        return
    record = state(run)
    if record.get('state') != 'REPORTED':
        return
    publication = run.configuration.get('stage_protocol', {}).get('active', {}).get('11', {})
    delivery = source_projection_delivery(run)
    if not publication.get('validated') or delivery is None:
        return
    revision = delivery.plan.get('source_revision')
    if not revision or revision != publication.get('cab', {}).get('source_revision'):
        return
    keys = {rule['id']: c.digest([rule['id'], delivery.pk, c.digest(record)]) for rule in rules}
    existing = set(RunEvidence.objects.filter(run=run, source=TED_REPORT_SOURCE,
                                           evidence_id__in=keys.values()).values_list('evidence_id', flat=True))
    if len(existing) == len(keys):
        return
    try:
        witness = reported_ted_events(run, record)
        git_proof = git_merge_proof(run, record, revision)
        if git_proof:
            c.require(git_proof['report_event'] == witness['report_event'],
                      'ted-finalization-report-missing')
            verify_reported_ted_commit(delivery, record, git_proof)
            witness = {**witness, 'git_source_qualification': git_proof}
        else:
            verify_reported_ted_commit(delivery, record)
    except (KeyError, OSError, TypeError, ValueError, c.Refused):
        return
    for rule in rules:
        store(run, TED_REPORT_SOURCE, keys[rule['id']], {
            'rule_id': rule['id'], 'kind': 'verification', 'result': 'passed',
            'source_revision': revision, 'scope': identity(run),
            'delivery_id': delivery.pk, 'commit': delivery.commit_oid, **witness,
        })


def recorded_ted_proof_current(run, payload):
    from cab_platform.git_workspaces import source_projection_delivery
    from cab_platform.ted_host import state

    record = state(run)
    delivery = source_projection_delivery(run)
    return (record.get('state') == 'REPORTED' and payload.get('report_digest') == c.digest(record)
            and delivery is not None and payload.get('delivery_id') == delivery.pk
            and payload.get('commit') == delivery.commit_oid
            and payload.get('source_revision') == delivery.plan.get('source_revision'))


def capture_update(plan):
    policy=plan.policy
    if not policy.get('update_request_id'):return
    run=plan.run;job=SystemUpdate.objects.filter(pk=policy['update_request_id'],state='OK').first()
    if not job or job.actor_id not in (run.actor_id,run.mandate.get('orchestrator_id')):return
    from .models import ConnectorReload
    if ConnectorReload.objects.filter(update=job).exists():
        from cab_platform.system_updates import refresh_connectors
        if refresh_connectors(job.pk)['state']!='OK':return
        job.refresh_from_db()
    if job.result.get('verified') is not True or job.result.get('version')!=policy.get('target_version'):return
    artifact=job.result.get('package_sha256')
    if not isinstance(artifact,str) or not re.fullmatch('[a-f0-9]{64}',artifact):return
    for rule in policy['requirements']:
        if rule['producer']!='cab-update':continue
        key=c.digest([job.pk,rule['id']])
        if RunEvidence.objects.filter(run=run,source='cab-update',evidence_id=key).exists():continue
        store(run,'cab-update',key,{'rule_id':rule['id'],'kind':rule['kind'],'result':'passed','source_revision':c.revision(run),'artifact_sha256':artifact,'reference':job.pk,'job_result_digest':c.digest(job.result),'scope':identity(run)})
