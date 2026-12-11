"""Autorisations interprojets explicites ; identité native conservée."""
from pathlib import Path
from uuid import UUID
from django.db import transaction
from . import commands as c
from .models import Actor, CodexProjectReadGrant, CodexProjectReadRevocation, Event, Project, Run
from cab_platform.native_sources import inspect, locate, NativeSourceError

KINDS=('native-project-granted','native-project-revoked')
CODEX_AGENTS = ('codex', 'codex-cli')
READ_HELP = (
    'Ouvrir un chat Codex à la racine du projet READY et demander à un administrateur CAB '
    'de vérifier les associations Web–Codex et le droit de consultation dans Administration → Projets.'
)
NATIVE_READ_HELP = 'Ouvrir un chat Codex avec un profil CAB authentifié à la racine canonique du projet READY.'


def refuse_project_read(*, require_grant: bool):
    help_text = READ_HELP if require_grant else NATIVE_READ_HELP
    raise c.Refused('project-not-authorized', 403, details={'remediation': help_text})


def consult_project(actor, candidates, session_id, *, peer, mcp=False, require_grant=True):
    """Vérifie le contexte natif pour la consultation demandée."""
    candidates = candidates.filter(creation_state='READY')
    if require_grant:
        candidates = candidates.filter(codex_read_grants__account=actor)
    project = candidates.first()
    if project is None or not actor.active or actor.agent not in CODEX_AGENTS:
        refuse_project_read(require_grant=require_grant)
    try:
        valid_session = str(UUID(session_id)) == session_id
    except (ValueError, AttributeError, TypeError):
        valid_session = False
    if not valid_session:
        refuse_project_read(require_grant=require_grant)
    if mcp:
        from .connectors import worker_connector
        if worker_connector(actor, peer) is None:
            refuse_project_read(require_grant=require_grant)
    try:
        if require_grant:
            c.resolve_native(actor, project, session_id, {})
        else:
            locate(actor.uid, session_id, project.root, allow_worktree=False)
    except (c.Refused, NativeSourceError):
        refuse_project_read(require_grant=require_grant)
    return project


@transaction.atomic
def manage_project_read(actor, data, *, revoke=False):
    """Enregistre le lien de consultation, sans modifier les droits de travail."""
    c.require(actor.active and actor.role == 'admin', 'administrator-required', 403)
    c.require(set(data) == {'project_id', 'actor_id'}, 'codex-project-read-fields-invalid', 400)
    project_id = c.identifier(data['project_id'])
    projects = Project.objects.select_for_update()
    project = projects.filter(pk=project_id).first() or projects.filter(identifier=project_id).first()
    c.require(project is not None, 'project-not-found', 404)
    account = Actor.objects.filter(pk=c.identifier(data['actor_id']), agent__in=CODEX_AGENTS).first()
    c.require(account is not None, 'codex-account-not-found', 404)
    if revoke:
        _, recorded = CodexProjectReadRevocation.objects.update_or_create(
            project=project, account=account, defaults={'revoked_by': actor},
        )
        deleted, _ = CodexProjectReadGrant.objects.filter(project=project, account=account).delete()
        changed = recorded or deleted
    else:
        c.require(project.creation_state == 'READY', 'project-creation-needs-reconciliation', 409)
        c.require(account.active and account.role != 'admin', 'codex-account-not-eligible', 409)
        CodexProjectReadRevocation.objects.filter(project=project, account=account).delete()
        grant, changed = CodexProjectReadGrant.objects.get_or_create(
            project=project, account=account, defaults={'granted_by': actor},
        )
        if grant.web_association_id is not None:
            grant.web_association = None
            grant.granted_by = actor
            grant.save(update_fields=['web_association', 'granted_by'])
            changed = True
    return {'project_id': project.pk, 'actor_id': account.pk, 'granted': not revoke, 'changed': bool(changed)}


def within(paths,allowed):
    return bool(paths) and all(any(path==base or path.startswith(base+'/') for base in allowed) for path in paths)


def root_for(run):
    grant=Event.objects.filter(run=run,kind__in=KINDS).order_by('-pk').first()
    if grant is None:return run.project.root
    c.require(grant.kind=='native-project-granted','native-project-access-revoked',403)
    data=grant.data
    c.require(within(run.mandate.get('paths',[]),data.get('paths',[])),'native-project-path-not-authorized',403)
    source=Run.objects.select_related('actor','project').filter(pk=data.get('source_run')).first()
    c.require(source is not None and source.actor_id==run.actor_id and source.session_id==run.session_id and source.project_id==data.get('source_project'),'native-project-source-divergent',403)
    c.require(source.actor.active and source.project.root==data.get('source_root'),'native-project-source-divergent',403)
    native=source.mandate.get('native_source',{})
    c.require(native and native==data.get('native_source'),'native-project-source-divergent',403)
    try:checked=inspect(source.actor.uid,source.session_id,source.project.root,native['source_file'])
    except NativeSourceError as error:raise c.Refused(str(error),403) from None
    c.require(checked==native,'native-project-source-divergent',403)
    return source.project.root


@transaction.atomic
def grant(actor,data):
    c.require(actor.role=='admin','native-project-admin-required',403)
    c.require(set(data)=={'project_id','run_id','request_id','source_project_id','source_run_id','paths','authorization'},'native-project-fields-invalid',400)
    target=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    request_id=c.identifier(data['request_id'])
    fingerprint=c.digest(data)
    previous=Event.objects.filter(run=target,kind__in=KINDS,data__request_id=request_id).first()
    if previous:
        c.require(previous.data.get('request_digest')==fingerprint,'native-project-request-conflict',409)
        return {'granted':previous.kind=='native-project-granted','request_id':request_id}
    c.require(target.state in ('WORKING','FINALIZATION_PENDING') and not target.suspension and c.no_pending(target),'native-project-run-protected',409)
    paths=data['paths']
    c.require(isinstance(paths,list) and 0<len(paths)<=128 and all(isinstance(p,str) for p in paths),'native-project-path-invalid',400)
    for path in paths:c.safe_path(Path(target.project.root),path,exists=False)
    c.require(within(target.mandate.get('paths',[]),paths),'native-project-path-not-authorized',403)
    authorization=data['authorization']
    c.require(isinstance(authorization,str) and 0<len(authorization)<=4000,'native-project-authorization-required',400)
    source=Run.objects.select_related('actor','project').filter(project_id=data['source_project_id'],run_id=data['source_run_id']).first()
    c.require(source is not None,'native-project-source-not-found',404)
    c.scope(actor,source.project)
    c.require(source.project_id!=target.project_id and source.actor_id==target.actor_id and source.session_id==target.session_id,'native-project-source-divergent',403)
    native=source.mandate.get('native_source',{})
    c.require(isinstance(native,dict) and native.get('source_file'),'native-project-source-unbound',403)
    try:checked=inspect(source.actor.uid,source.session_id,source.project.root,native['source_file'])
    except NativeSourceError as error:raise c.Refused(str(error),403) from None
    c.require(checked==native,'native-project-source-divergent',403)
    if target.mandate.get('native_source'):c.require(target.mandate['native_source']==native,'native-project-source-divergent',403)
    c.event(target,'native-project-granted',{'request_id':request_id,'request_digest':fingerprint,'source_run':source.pk,'source_project':source.project_id,'source_root':source.project.root,'native_source':native,'paths':paths,'authorization':authorization,'authority':actor.pk})
    return {'granted':True,'request_id':request_id}


@transaction.atomic
def revoke(actor,data):
    c.require(actor.role=='admin','native-project-admin-required',403)
    c.require(set(data)=={'project_id','run_id','request_id'},'native-project-fields-invalid',400)
    target=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    request_id=c.identifier(data['request_id'])
    previous=Event.objects.filter(run=target,kind__in=KINDS,data__request_id=request_id).first()
    if previous:
        c.require(previous.kind=='native-project-revoked','native-project-request-conflict',409)
        return {'revoked':True,'request_id':request_id}
    c.require(c.no_pending(target),'native-project-run-protected',409)
    c.event(target,'native-project-revoked',{'request_id':request_id,'authority':actor.pk})
    return {'revoked':True,'request_id':request_id}
