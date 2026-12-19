import mimetypes
import re
from pathlib import Path
import json
from django.http import FileResponse,HttpResponse,JsonResponse,StreamingHttpResponse
from .core.auth import principal
from .core.commands import Refused,scope
from .core.models import Project
from .paths import runtime_config as config
from .project_templates import template_route
from .ted_template_assets import PRIVATE_WEB
import os

WEB=Path(os.environ.get('CAB_WEB_ROOT','/usr/lib/cab/web'))

def initial_ted_witness():
    root = Path('/usr/lib/cab')
    here = Path(__file__)
    if not here.is_relative_to(root / 'python'):
        return None
    from . import ted_host, ted_live_evidence
    return ted_live_evidence.installed_consumer(root,
        here, Path(ted_host.__file__), Path(ted_live_evidence.__file__))


ACTIVE_TED_WITNESS = initial_ted_witness()

def initial_package_hashes():
    root = Path('/usr/lib/cab')
    if not Path(__file__).is_relative_to(root / 'python'):
        return {}
    from .ted_package import python_files
    return {'python/' + path: digest for path, digest in python_files(root, trusted=True).items()}


ACTIVE_TED_PYTHON_HASHES = initial_package_hashes()

def frontend(request,path=''):
    if path.startswith('api/'):return JsonResponse({'error':'not-found'},status=404)
    if path.startswith('ted-preview/'):return ted_preview(request,path.removeprefix('ted-preview/'))
    if path.rstrip('/') == 'ted-actif':return active_ted_status(request)
    if path.rstrip('/') == 'ted-actif/empreinte':return active_ted_witness(request)
    if path.rstrip('/') == 'ted-actif/empreinte-web':return active_web_witness(request)
    if path.rstrip('/') == 'ted-actif/empreinte-migration':return active_web_witness(request, stateful=True)
    if path.startswith('ted-actif/empreinte/'):
        return active_package_witness(request, path.removeprefix('ted-actif/empreinte/').strip('/'))
    target=(WEB/path) if path else WEB/'index.html'
    resolved = target.resolve()
    web_root = WEB.resolve()
    if resolved.is_relative_to(web_root / PRIVATE_WEB):
        return HttpResponse(status=404)
    if resolved.is_relative_to(web_root) and resolved.is_file():
        return FileResponse(resolved.open('rb'), content_type=mimetypes.guess_type(str(resolved))[0] or 'application/octet-stream')
    index=WEB/'index.html'
    action_detail = re.fullmatch(r'actions/(?:prompts|mandates)/[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}/?', path)
    template_detail = template_route(path)
    if index.is_file() and ('.' not in Path(path).name or action_detail or template_detail):return FileResponse(index.open('rb'),content_type='text/html')
    return HttpResponse('Interface CAB non construite',status=503,content_type='text/plain')


def active_ted_witness(request):
    if request.method not in ('GET', 'HEAD'):
        return HttpResponse(status=405)
    if ACTIVE_TED_WITNESS is None:
        return HttpResponse(status=503)
    response = JsonResponse(ACTIVE_TED_WITNESS)
    response['Cache-Control'] = 'no-store'
    return response


def active_web_witness(request, *, stateful=False):
    from . import ted_web

    if request.method not in ('GET', 'HEAD'):
        return HttpResponse(status=405)
    if ACTIVE_TED_WITNESS is None:
        return HttpResponse(status=503)
    try:
        digest = ted_web.revision(WEB)
    except (OSError, ted_web.WebDeploymentError):
        return HttpResponse(status=503)
    payload = {**ACTIVE_TED_WITNESS, 'deployment_root': str(WEB), 'digest': digest}
    if stateful:
        from django.db import DatabaseError
        from .ted_stateful import cab_components

        try:
            payload.update(cab_components(ACTIVE_TED_PYTHON_HASHES))
        except (DatabaseError, ValueError):
            return HttpResponse(status=503)
    response = JsonResponse(payload)
    response['Cache-Control'] = 'no-store'
    return response


def active_package_witness(request, path):
    from .core.commands import digest
    from .core.models import Event

    match = re.fullmatch(r'([a-f0-9]{64})/([A-Za-z0-9][A-Za-z0-9_.:-]{0,127})', path)
    if request.method not in ('GET', 'HEAD') or not match or ACTIVE_TED_WITNESS is None:
        return HttpResponse(status=404)
    grant = Event.objects.filter(project_id=match[1], run__run_id=match[2],
                                  kind='ted-active-package-authorized').order_by('-pk').first()
    if grant is None:
        return HttpResponse(status=404)
    files = [item['deployed'] for item in grant.data['receipt']['files'].values()]
    if not set(files) <= ACTIVE_TED_PYTHON_HASHES.keys():
        return HttpResponse(status=409)
    proof = {**ACTIVE_TED_WITNESS, 'digest': digest({
        'root': '/usr/lib/cab', 'files': {path: ACTIVE_TED_PYTHON_HASHES[path] for path in files},
    })}
    response = JsonResponse(proof)
    response['Cache-Control'] = 'no-store'
    return response


def active_ted_status(request):
    from django.utils.html import format_html
    from . import __version__

    if request.method not in ('GET', 'HEAD'):
        return HttpResponse(status=405)
    html = format_html(
        '<!doctype html><html lang="fr"><meta charset="utf-8">'
        '<title>Travail en direct sur l’hôte</title>'
        '<main><h1>Travail en direct sur l’hôte</h1>'
        '<p>Portail actif CAB {}</p>'
        '<p>Le report vers le projet source exige une recette réussie '
        'sur la révision chargée par le service.</p>'
        '<p><a href="/">Accueil CAB</a></p></main></html>', __version__)
    response = HttpResponse(html,content_type='text/html; charset=utf-8')
    response['Cache-Control'] = 'no-store'
    response['X-CAB-TED-Contract'] = 'active-host-first'
    response['Content-Security-Policy'] = "default-src 'none'; frame-ancestors 'none'"
    return response


def ted_preview(request, path):
    """Affiche la capture de recette sans servir du JavaScript candidat sur l’origine CAB."""
    import base64
    from django.utils.html import format_html
    from . import __version__, ted_host
    from .core.models import Run, Workshop

    match = re.fullmatch(r'([A-Za-z0-9][A-Za-z0-9_.-]{0,199})/([A-Za-z0-9][A-Za-z0-9_.-]{0,199})/', path)
    if request.method not in ('GET', 'HEAD') or not match:
        return HttpResponse(status=404)
    try:
        actor = principal(request)
        run = Run.objects.select_related('project', 'actor').get(project_id=match[1], run_id=match[2])
        scope(actor, run.project)
        if actor.role != 'admin' and actor.pk not in (run.actor_id, run.mandate.get('orchestrator_id')):
            return HttpResponse(status=404)
    except (Refused, Run.DoesNotExist):
        return HttpResponse(status=404)
    record = ted_host.state(run)
    workshop = Workshop.objects.filter(run=run).first()
    if (run.state in ted_host.TERMINAL_RUNS or run.suspension or run.stage is None or run.stage >= 10
            or 'frontend_files' not in record or record.get('state') not in ted_host.OPEN
            or workshop is None or not Path(workshop.path).is_dir()
            or Path(workshop.path) / ted_host.ted_package.CANDIDATE != Path(record['root'])):
        return HttpResponse(status=404)
    preview = record.get('preview')
    if preview and preview.get('revision') != ted_host.deployment_digest(record):
        preview = None
    if request.GET.get('image') == '1':
        if not preview:
            return HttpResponse(status=404)
        try:
            observed = ted_host.inspect_deployment(run, record)
            if observed != preview['revision'] or record.get('build_revision') != observed:
                return HttpResponse(status=404)
            artifact = ted_host.package_worker(run, 'preview', directory=record['root'],
                marker_digest=record['marker_digest'], request_id=preview['request_id'],
                preview_digest=preview['sha256'], content=True)
            response = HttpResponse(base64.b64decode(artifact['content'], validate=True), content_type='image/png')
        except (Refused, OSError, ValueError):
            return HttpResponse(status=404)
    else:
        display = (format_html('<img src="{}" alt="{}">', '?image=1', 'Rendu de qualification du candidat TED')
                   if preview else format_html('<p>{}</p>', 'En attente d’un rendu de qualification.'))
        response = HttpResponse(format_html(
            '<!doctype html><html lang="fr"><meta charset="utf-8"><title>Prévisualisation TED</title>'
            '<h1>Prévisualisation TED</h1><p>Candidat issu du paquet {} · Portail installé {}</p>{}</html>',
            record['version'], __version__, display))
    response['Cache-Control'] = 'no-store'
    response['Content-Security-Policy'] = "default-src 'none'; img-src 'self'; frame-ancestors 'none'"
    return response


def sync_template_catalogue(request):return sync_projection(request,'project_template_catalog')

def sync_project_template_catalogue(request):return sync_projection(request,'project_template_projection')


def sync_sessions(request):return sync_projection(request,'cab_core_sessionprojection')

def sync_reservations(request):
    return sync_projection(request, 'resource_reservations', all_projects=True)


def sync_project_sessions(request):return sync_projection(request,'cab_core_sessionprojection',all_projects=True)

def sync_session_pins(request):return sync_projection(request,'session_pin_projection',all_projects=True)

def sync_project_archives(request):return sync_projection(request,'cab_core_sessionprojection',all_projects=True,archived=True)

def sync_project_changes(request):return sync_projection(request,'changes')

def sync_change_pins(request):
    return sync_projection(request, 'change_pin_projection')

def sync_project_incident_states(request):return sync_projection(request,'ccab')

def sync_global_incident_states(request):return sync_projection(request,'ccab',all_projects=True)

def sync_project(request):return sync_projection(request,'project_metadata_projection')

def sync_forge_artifacts(request):return sync_projection(request,'project_forge_artifacts')

def sync_connectors(request):return sync_projection(request,'mcp_connector_projection')

def sync_agents(request):return sync_projection(request,'agents')

def sync_agent_catalog(request):return sync_projection(request,'agent_catalog_projection')

def sync_action_catalog(request):return sync_projection(request,'actions')

def sync_agent_users(request):return sync_projection(request,'agent_users')

def sync_cab_version(request):return sync_projection(request,'cab_version_projection')

def sync_administration_projects(request):return sync_projection(request,'administration')

def sync_notifications(request):return sync_projection(request,'cab_notifications')

def sync_binary_counts(request):return sync_projection(request,'cab_binary_counts')

def sync_binaries(request):return sync_projection(request,'cab_observed_binaries')

def sync_interface_preferences(request):return sync_projection(request,'interface_preferences_projection')

def sync_run_data(request,kind):
    from .core.models import Change,Run
    tables={
        'run':('runs','id,project_id,run_id,state,suspension,cycle_steps,stage,phase,updated,cycle_summary'),
        'tasks':('cab_core_sessionprojection','binding_id,updated,tasks_done,tasks_total'),
        'stages':('change_stages','id,change_id,key,parent_id,iteration_count,duration_seconds,updated_at'),
        'iterations':('change_stage_iterations','id,stage_id,run_id,parent_id,cycle_id,reference,state,asynchronous,receipt,iteration_number,duration_seconds,started_at,ended_at,description,description_source,time_projection,total_cost'),
        'cycles':('run_cycle_iterations','id,run_id,number,started_at,ended_at,duration_seconds,visited,complete,time_projection,total_cost'),
        'evidence':('run_evidence','id,run_id,source,evidence_id,digest,created'),
        'finalization':('run_finalization_plans','id,run_id,phase,missing,digest,updated'),
    }
    if kind not in tables:return JsonResponse({'error':'not-found'},status=404)
    try:
        actor=principal(request);project=Project.objects.get(pk=request.GET.get('project_id',''))
        scope(actor,project)
        change_id=request.GET.get('change_id')
        if kind=='stages' and change_id and not request.GET.get('run_id'):
            change=Change.objects.get(project=project,pk=change_id)
            run=None
        else:
            run=Run.objects.get(project=project,run_id=request.GET.get('run_id',''))
            change_id=run.change_record_id
    except (Refused,Project.DoesNotExist,Run.DoesNotExist,Change.DoesNotExist):return JsonResponse({'error':'project-not-authorized'},status=403)
    table,columns=tables[kind]
    if kind=='run':where='id = '+str(run.pk)
    elif kind=='tasks':where='binding_id = '+str(run.pk)
    elif kind=='stages':where="change_id = '"+str(change.pk if run is None else change_id or '').replace("'","''")+"'"
    else:where='run_id = '+str(run.pk)
    cfg=config();params={k:request.GET[k] for k in ('offset','handle','live','cursor') if k in request.GET}
    params.update(table=table,columns=columns,where=where,secret=cfg['electric_secret'])
    import httpx
    try:response=httpx.get('http://127.0.0.1:'+str(cfg.get('electric_port',8791))+'/v1/shape',params=params,timeout=65)
    except httpx.HTTPError:return JsonResponse({'error':'sync-unavailable'},status=503)
    if response.status_code not in (200,204,304,409):return JsonResponse({'error':'sync-unavailable'},status=503)
    result=HttpResponse(response.content,status=response.status_code,content_type=response.headers.get('content-type','application/json'))
    for key,value in response.headers.items():
        if key.lower().startswith('electric-'):result[key]=value
    result['Cache-Control']='private, no-store';return result

def all_sessions_where(actor,*,archived=False, predicate=None):
    predicate=predicate or ('archived = true' if archived else 'archived = false')
    if actor.role=='admin':return predicate
    identities=list(actor.projects.values_list('pk',flat=True))
    if not identities:return 'false'
    return predicate+" AND project_id IN ("+','.join("'"+key.replace("'","''")+"'" for key in identities)+")"


def sync_projection(request,table,*,all_projects=False,archived=False):
    try:
        actor=None if table in ('cab_version_projection','interface_preferences_projection') else principal(request)
        if all_projects:
            if not actor.active:raise Refused('project-not-authorized',403)
            if table not in ('cab_core_sessionprojection', 'resource_reservations', 'ccab', 'session_pin_projection'):raise Refused('session-projection-invalid',403)
            project=None
        elif table in ('cab_version_projection','interface_preferences_projection','actions','project_template_catalog'):project=None
        elif table in ('administration','agents','agent_users','agent_catalog_projection','cab_notifications','cab_binary_counts','cab_observed_binaries'):
            if actor.role!='admin':raise Refused('administrator-required',403)
            if table=='agent_users' and request.GET.get('agent') not in ('codex_desktop','codex','opencode'):raise Refused('agent-not-found',404)
            project=None
        else:project=None if table=='mcp_connector_projection' else Project.objects.get(pk=request.GET.get('project_id',''))
        if project is not None and actor.role!='admin':scope(actor,project)
    except (Refused,Project.DoesNotExist):return JsonResponse({'error':'project-not-authorized'},status=403)
    cfg=config();params={k:request.GET[k] for k in ('offset','handle','live','cursor') if k in request.GET}
    if table in ('cab_version_projection','interface_preferences_projection') and (not cfg.get('initialized') or not cfg.get('electric_secret')):return JsonResponse({'error':'sync-unavailable'},status=503)
    # L'identifiant est encodé comme littéral SQL même pour un catalogue importé.
    if table=='resource_reservations':where=all_sessions_where(actor,predicate='true')
    elif table=='change_pin_projection':
        account = actor.pk.replace("'", "''")
        identity = project.pk.replace("'", "''")
        where = "actor_id = '"+account+"' AND project_id = '"+identity+"'"
    elif table=='session_pin_projection':
        account = actor.pk.replace("'", "''")
        where = all_sessions_where(actor, predicate="actor_id = '"+account+"'")
    elif all_projects and table=='ccab':where=all_sessions_where(actor,predicate='project_id IS NOT NULL')
    elif all_projects:where=all_sessions_where(actor,archived=archived)
    elif table in ('cab_version_projection','interface_preferences_projection','cab_binary_counts'):where='id = 1'
    elif table=='administration':where="key = 'projects'"
    elif table in ('agents','agent_catalog_projection','cab_notifications','cab_observed_binaries','actions','project_template_catalog'):where='true'
    elif table=='agent_users':where="agent_id = '"+request.GET['agent']+"'"
    elif table=='mcp_connector_projection':where='true' if actor.role=='admin' else 'uid = '+str(actor.uid)
    else:
        identity=project.pk.replace("'","''")
        where=("id" if table=='project_metadata_projection' else 'project_id')+" = '"+identity+"'"
    params.update(table=table,where=where,secret=cfg['electric_secret'])
    if table=='cab_core_sessionprojection':
        params['columns']='binding_id,project_id,run_id,session_id,mode,state,suspension,archived,change,lot_code,generation,cycle_steps,cycle_profile,stage,stage_progress,phase,tasks_done,tasks_total,cycle_totals,updated'
    if table=='session_pin_projection':params['columns']='id,project_id,run_key'
    if table=='change_pin_projection':params['columns']='id,change_id,source'
    if table=='resource_reservations':params['columns']='id,project_id,session_id,change,kind,description,count,started,expires'
    if table=='changes':params['columns']='id,project_id,catalogue'
    if table=='ccab':params['columns']='incident_id,project_id,state'
    if table=='project_metadata_projection':params['columns']='id,public_metadata'
    if table=='project_forge_artifacts':params['columns']='id,project_id,forge,source,artifacts'
    if table=='mcp_connector_projection':params['columns']='connector_id,agent,uid,loaded_version,catalog_version,relay_version,state,connected'
    if table=='cab_notifications':params['columns']='id,project_id,sender,title,body,kind,choices,artifacts,read_at,created,updated'
    if table=='cab_binary_counts':params['columns']='id,inactive,active'
    if table=='cab_observed_binaries':params['columns']='id,pid,username,executable,role,active,first_seen,last_seen,stopped'
    if table=='agent_catalog_projection':params['columns']='id,kind,data'
    if table=='project_template_catalog':params['columns']='name,data'
    if table=='project_template_projection':params['columns']='project_id,data'
    if table=='actions':params['columns']='id,type,code,version,status,word_count,token_count'
    if table=='agents':params['columns']='id,label,position,installed,running,local_version,mcp_connected,mcp_versions'
    if table=='agent_users':params['columns']='id,agent_id,username,home,config_present,config_path,mcp_declared,config_error,reconcile_state'
    if table=='cab_version_projection':params['columns']='id,version,git_version'
    if table=='interface_preferences_projection':params['columns']='id,preferences'
    if table=='administration':params['columns']='key,settings,revision'
    import httpx
    try:response=httpx.get('http://127.0.0.1:'+str(cfg.get('electric_port',8791))+'/v1/shape',params=params,timeout=65)
    except httpx.HTTPError:return JsonResponse({'error':'sync-unavailable'},status=503)
    if response.status_code not in (200,204,304,409):return JsonResponse({'error':'sync-unavailable'},status=503)
    result=HttpResponse(response.content,status=response.status_code,content_type=response.headers.get('content-type','application/json'))
    for key,value in response.headers.items():
        if key.lower().startswith('electric-'):result[key]=value
    result['Cache-Control']='private, no-store';return result
