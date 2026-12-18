"""FaçadeMCP, sans règles métier et sans accès aux credentials du service."""
import asyncio
from contextvars import ContextVar
import json
import inspect
import os
import re
from functools import wraps
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from .client import Client,ClientError
from . import __version__

shared_thread=ContextVar('cab_native_thread',default=None)


class ScopedMCPServer(MCPServer):
    async def call_tool(self,name,arguments,context=None):
        thread=None
        if os.environ.get('CAB_MCP_SHARED_STDIO')=='1':
            ctx=context.request_context if context is not None else None
            meta=ctx.meta if ctx is not None else None
            extra=meta if isinstance(meta,dict) else getattr(meta,'model_extra',None) or {}
            value=extra.get('threadId')
            thread=value if isinstance(value,str) and re.fullmatch(r'[0-9a-fA-F-]{36}',value) else ''
        token=shared_thread.set(thread)
        try:return await super().call_tool(name,arguments,context)
        finally:shared_thread.reset(token)


server=ScopedMCPServer('CAB',version=__version__,instructions='CAB système. Initialiser sur http://127.0.0.1:8790 si nécessaire. Les mandats pilotés sont autonomes ; exceptions et revue finale seulement. Aucun rejeu d’une requête connue.')

def public_tool():
    """Conserver signatures et refus publics, y compris pour les appels async."""
    def decorate(function):
        if inspect.iscoroutinefunction(function):
            @wraps(function)
            async def wrapped(*args,**kwargs):
                try:return await function(*args,**kwargs)
                except ClientError as error:
                    raise ToolError(f'{error}. {error.remediation}' if error.remediation else str(error)) from error
        else:
            @wraps(function)
            def wrapped(*args,**kwargs):
                try:return function(*args,**kwargs)
                except ClientError as error:
                    raise ToolError(f'{error}. {error.remediation}' if error.remediation else str(error)) from error
        return server.tool()(wrapped)
    return decorate

def client():return Client(native_thread=shared_thread.get())
@public_tool()
def cab_status()->dict:
    """État du service, amorçage et version ; ne lance aucun RUN."""
    return client().get('health')
@public_tool()
def cab_update_status(request_id:str)->dict:
    """Lit le même reçu durable de mise à jour ; aucune nouvelle installation."""
    return client().command('system.update.status',{'request_id':request_id})
@public_tool()
async def cab_update(request_id:str,version:str='',timeout_ms:int=1800000)->dict:
    """Demande explicite CABU : CAB met à jour sa source officielle sans sudo client ni LLM intermédiaire. OK porte la version vérifiée."""
    if type(timeout_ms) is not int or not 1000<=timeout_ms<=1800000:raise ValueError('update-wait-invalid')
    c=client()
    try:result=await asyncio.to_thread(c.command,'system.update',{'request_id':request_id,'version':version})
    except ClientError as error:
        return {'request_id':request_id,'state':'ADMISSION_UNCONFIRMED','error':str(error),'next_action':'cab_update_status','retry_execution':False}
    deadline=asyncio.get_running_loop().time()+timeout_ms/1000
    while result['state'] not in ('OK','FAILED','UNKNOWN','RELOAD_REQUIRED') and asyncio.get_running_loop().time()<deadline:
        await asyncio.sleep(1)
        try:result=await asyncio.to_thread(c.command,'system.update.status',{'request_id':request_id})
        except ClientError as error:
            if str(error)!='cab-unavailable':raise
    return result
@public_tool()
def cab_contract()->dict:
    """Contrat commun avant cadrage et autonomie ; aucune initialisation ni permission implicite."""
    return {'version':__version__,'service':'cab.service','api':'/api/v1/openapi.json','profiles':['direct','piloted'],'pilotage':'choix résolus et mandat initial, autonomie de réalisation/tests/coordination, exceptions et revue finale seulement','exceptions':['outside-change','outside-framing','missing-tool','web-consultation'],'workshop':'/tmp/cab/<project>/.cab-tests/<change>/<RUN> ; atelier historique enregistré selon le RUN','recovery':'Même request_id, lecture du reçu ; UNKNOWN interdit tout rejeu.','finalization':__import__('cab_platform.finalization_contract',fromlist=['describe']).describe()}
@public_tool()
def finalization_validate(policy:dict,criteria:list[str],mode:str='direct')->dict:
    """Prévol pur : schéma strict, critères exacts et modes ; aucun RUN ni effet."""
    from .finalization_contract import validate,describe,ContractError
    try:return {'valid':True,'policy':validate(policy,criteria,mode,legacy=False),'contract':describe(),'effects_issued':False}
    except ContractError as error:return {'valid':False,'error':str(error),'contract':describe(),'effects_issued':False}
@public_tool()
def native_control(project_id:str,run_id:str,session_id:str,generation:int,request_id:str,action:str,text:str='')->dict:
    """Orchestrateur : créer le SID cadré ou transmettre un mandat. Un seul envoi durable, jamais de retry de prompt."""
    return client().command('operation.start',{'project_id':project_id,'run_id':run_id,'session_id':session_id,'generation':generation,'request_id':request_id,'kind':'native','native_action':action,'text':text})
@public_tool()
def project_register(root:str)->dict:
    """Rattache un projet canonique autorisé au compte effectif."""
    return client().command('project.register',{'root':root})

@public_tool()
def project_read(project_id: str) -> dict:
    """Consulte les métadonnées autorisées d’un projet prêt sans lancer de RUN."""
    return client().command('project.read', {'project_id': project_id})
@public_tool()
def project_state_observe(project_id: str, include_lower: bool = False) -> dict:
    """Réévalue le parcours en lecture seule, y compris si PROJECT_STATE est déclaré."""
    return client().command('project.state.observe', {'project_id': project_id, 'include_lower': include_lower})
@public_tool()
def project_bind_historical_github_packages(project_id: str, request_id: str, repository_id: int,
                                            delivery_ids: list[int], anchor_delivery_ids: list[int],
                                            authorization: str) -> dict:
    """Vérifie et rattache des reçus au dépôt GitHub historique, sous mandat administrateur."""
    return client().command('project.publication.bind_historical_github', locals())
@public_tool()
def project_state_initialize(project_id: str, state: str, revision: str) -> dict:
    """Soumet la décision motivée du LLM pour initialiser PROJECT_STATE si CAB la corrobore."""
    return client().command('project.state.initialize', {'project_id': project_id, 'state': state, 'revision': revision})
@public_tool()
def project_state_authorize_transition(project_id: str, authorization_id: str, coder_id: str,
                                       state: str, revision: str, authorization: str,
                                       include_lower: bool = False) -> dict:
    """Enregistre le mandat explicite de transition, avec un compte CAB administrateur."""
    return client().command('project.state.transition.authorize', locals())
@public_tool()
def project_state_transition(project_id: str, authorization_id: str) -> dict:
    """Enregistre la transition autorisée et corroborée ou relit le même reçu."""
    return client().command('project.state.transition', locals())
@public_tool()
def run_begin(project_id:str,run_id:str,session_id:str,change:str,mode:str,paths:list[str],criteria:list[str],decisions:list[str],resources:list[str]|None=None,orchestrator_id:str='',coder_id:str='',external_profiles:list[dict]|None=None,runtime_roots:list[str]|None=None,model:dict|None=None,finalization:dict|None=None,replaces_run_id:str='',mandates:list[str]|None=None,action_prompts:list[str]|None=None,archive_retirements:dict[str,str|list[str]]|None=None)->dict:
    """Cadre un RUN. Piloté : autorité orchestrateur requise, choix résolus avant codage."""
    return client().command('run.begin',{'project_id':project_id,'run_id':run_id,'session_id':session_id,'change':change,'mode':mode,'paths':paths,'criteria':criteria,'decisions':decisions,'decisions_resolved':True,'resources':resources or [],'orchestrator_id':orchestrator_id,'coder_id':coder_id,'external_profiles':external_profiles or [],'runtime_roots':runtime_roots or [],'model':model,'finalization':finalization,**({'replaces_run_id':replaces_run_id} if replaces_run_id else {}),**({'mandates':mandates} if mandates is not None else {}),**({'action_prompts':action_prompts} if action_prompts is not None else {}),**({'archive_retirements':archive_retirements} if archive_retirements is not None else {})})
@public_tool()
def run_cancel_replaced(project_id:str,run_id:str,replacement_run_id:str,request_id:str)->dict:
    """Annule sur preuves un RUN direct jamais exécuté, relié au RUN livré."""
    return client().command('run.cancel_replaced',locals())


def run_target(project_id,run_id):
    return {key:value for key,value in (('project_id',project_id),('run_id',run_id)) if value}


@public_tool()
def session_delivery_start(version:str='',project_id:str='',run_id:str='')->dict:
    """CICD livre les fichiers préparés dans l’index du change courant."""
    return client().command('session.delivery.start',{'version':version,**run_target(project_id,run_id)})

@public_tool()
def session_delivery_full_start(version:str='',project_id:str='',run_id:str='')->dict:
    """Livre le projet sous CICDF ou publie uniquement Git sous GITF."""
    return client().command('session.delivery.full_start',{'version':version,**run_target(project_id,run_id)})

@public_tool()
def session_delivery_select_version(project_id:str,run_id:str,version:str)->dict:
    """Déclare la version choisie : orchestrateur en piloté, codeur en direct ; sans question systématique au développeur."""
    return client().command('session.delivery.select_version',{'project_id':project_id,'run_id':run_id,'version':version})

@public_tool()
def version_skill_acknowledge(project_id:str,run_id:str,revision:str,confirmed:bool)->dict:
    """Confirme à CAB la lecture et la compréhension du skill Version."""
    return client().command('version.skill_acknowledge',locals())

@public_tool()
def version_propose(project_id:str,run_id:str,position:int,reason:str,explicit_version:str='')->dict:
    """Le codeur propose une composante, ou la version explicite du développeur."""
    return client().command('version.propose',locals())

@public_tool()
def session_delivery_status(version:str='',project_id:str='',run_id:str='')->dict:
    """Lit le reçu sans relancer ses effets ; version vide pour un projet sans numéro sous NV."""
    return client().command('session.delivery.status',{'version':version,**run_target(project_id,run_id)})

@public_tool()
def session_reservations(project_id:str='', run_id:str='')->dict:
    """Lit les réservations actives et les avis d’échéance et de restitution de la session."""
    return client().command('session.reservations', run_target(project_id, run_id))


@public_tool()
def session_reservations_renew(reservation_ids:list[int], request_id:str, project_id:str='', run_id:str='')->dict:
    """Renouvelle les réservations encore utilisées à 240 secondes, avant leur échéance."""
    return client().command('session.reservations.renew', {
        'reservation_ids':reservation_ids, 'request_id':request_id, **run_target(project_id, run_id),
    })


@public_tool()
def session_git_context(project_id:str='',run_id:str='')->dict:
    """Identifie le RUN attaché à cette connexion MCP."""
    return client().command('session.git.context',run_target(project_id,run_id))

@public_tool()
def session_git_release(request_id:str,project_id:str='',run_id:str='',paths:list[str]|None=None)->dict:
    """Libère les fichiers validés et indexés, tous ou seulement les chemins précisés."""
    data={'request_id':request_id,**run_target(project_id,run_id)}
    if paths is not None:data['paths']=paths
    return client().command('session.git.release',data)

@public_tool()
def session_git_finish_write(paths:list[str],request_id:str,project_id:str='',run_id:str='')->dict:
    """Constate les octets écrits. Les baux de tentative sont rendus à la frontière."""
    return client().command('session.git.finish_write',{'paths':paths,'request_id':request_id,**run_target(project_id,run_id)})

@public_tool()
def session_git_reserve(request_id:str,paths:list[str],project_id:str='',run_id:str='')->dict:
    """Réserve avant modification les fichiers du RUN lié à cette connexion."""
    return client().command('session.git.reserve',{'request_id':request_id,'paths':paths,**run_target(project_id,run_id)})

@public_tool()
def session_git_stage(request_id:str,paths:list[str],project_id:str='',run_id:str='')->dict:
    """Indexe les fichiers réservés d'une étape validée dans l'index de session."""
    return client().command('session.git.stage',{'request_id':request_id,'paths':paths,**run_target(project_id,run_id)})

@public_tool()
def session_git_status(request_id:str,project_id:str='',run_id:str='')->dict:
    """Lit le reçu de la même indexation sans la rejouer."""
    return client().command('session.git.status',{'request_id':request_id,**run_target(project_id,run_id)})

@public_tool()
def session_git_inspect(include_paths:bool=False,project_id:str='',run_id:str='')->dict:
    """Lit l’état compact Git et les réservations du RUN lié à cette connexion."""
    return client().command('session.git.inspect',{'include_paths':include_paths,**run_target(project_id,run_id)})

@public_tool()
def finalization_status(project_id:str,run_id:str)->dict:
    """Consulte le contrat, les preuves et les attentes ; aucun reçu inventé."""
    return client().get('finalization',project_id=project_id,run_id=run_id)
@public_tool()
def finalization_configure(project_id:str,run_id:str,policy:dict)->dict:
    """Déclare ou corrige le prévol sans effet/source modifiée ; conserve nature, critères et revue réservée."""
    return client().command('finalization.configure',locals())
@public_tool()
def finalization_revise_check(project_id:str,run_id:str,request_id:str,expected_policy_digest:str,check_id:str,argv:list[str],reason:str)->dict:
    """Codeur : corrige un contrôle récupérable, sans changer critères/reçus ni rejouer ; preuve nouvelle obligatoire."""
    return client().command('finalization.revise_check',locals())
@public_tool()
def native_mcp_reload(request_id:str,version:str='')->dict:
    """Demande une fois le rechargement par l'API native enregistrée ; jamais de rejeu métier."""
    return client().command('native.control.reload',{'request_id':request_id,**({'version':version} if version else {})})
@public_tool()
def native_mcp_reload_status(request_id:str)->dict:
    """Relit le même contrôle natif ; UNKNOWN conserve ses protections."""
    return client().command('native.control.status',locals())
@public_tool()
def run_status(project_id:str,run_id:str)->dict:
    """Lit le mandat, la revue et les reçus ; aucune reprise implicite."""
    return client().get('run',project_id=project_id,run_id=run_id)
@public_tool()
def run_recovery_inspect(project_id:str,run_id:str)->dict:
    """Liste les reprises actuellement prouvées pour ce RUN."""
    return client().command('run.recovery.inspect',locals())
@public_tool()
def run_recovery_preview(project_id:str,run_id:str,recovery:str,operation_request_id:str='',
                         resolutions:dict[str,str]|None=None)->dict:
    """Prépare une reprise sans effet et retourne l’empreinte à confirmer."""
    return client().command('run.recovery.preview',{key:value for key,value in locals().items() if value})
@public_tool()
def run_recovery_apply(project_id:str,run_id:str,recovery:str,digest:str,request_id:str,
                       operation_request_id:str='',resolutions:dict[str,str]|None=None)->dict:
    """Applique une reprise admissible après relecture de l’empreinte."""
    return client().command('run.recovery.apply',{key:value for key,value in locals().items() if value})
@public_tool()
def run_recovery_status(project_id:str,run_id:str,request_id:str)->dict:
    """Consulte le reçu stable de la reprise, sans réémission."""
    return client().command('run.recovery.status',locals())
@public_tool()
def run_worktree_prepare(project_id:str,run_id:str)->dict:
    """Prépare le worktree privé autorisé avant les écritures du change."""
    return client().command('run.worktree.prepare',locals())
@public_tool()
def run_worktree_inspect(project_id:str,run_id:str)->dict:
    """Lit l’identité vérifiée de l’arborescence d’écriture du RUN."""
    return client().command('run.worktree.inspect',locals())
@public_tool()
def run_progress(project_id:str,run_id:str,stage:int,phase:str='WORK',description:str|None=None)->dict:
    """Déclare la position du cycle. CAB calcule les durées et conserve la description facultative."""
    try:return client().command('run.progress',locals())
    except ClientError as error:raise ToolError(str(error)) from error
@public_tool()
def run_stage_begin(project_id:str,run_id:str,request_id:str,stage:int,text:str,version:str|None=None,scope:str|None=None,restart:bool=False,reservations:dict[str,list[str]]|None=None)->dict:
    """Ouvre une étape et déclare ses write_paths et resources pour le profil par tentative."""
    return client().command('run.stage.begin',{key:value for key,value in locals().items() if value is not None})
@public_tool()
def run_stage_validate(project_id:str,run_id:str,request_id:str,attempt:int,text:str)->dict:
    """Valide la part agent si les retours CAB de ce passage sont tous réussis."""
    return client().command('run.stage.validate',locals())
@public_tool()
def run_stage_status(project_id:str,run_id:str)->dict:
    """Lit la tentative active et les retours CAB sans relancer leurs effets."""
    return client().command('run.stage.status',locals())
@public_tool()
def run_stage_action(project_id:str,run_id:str,request_id:str,attempt:int,action:str,text:str='',mandates:list[str]|None=None,blocker_path:str|None=None)->dict:
    """Enregistre une validation réellement effectuée dans le passage d’étape courant."""
    return client().command('run.stage.action',{key:value for key,value in locals().items() if value is not None})
@public_tool()
def run_mandates_add(project_id:str,run_id:str,request_id:str,mandates:list[str],authorization:str)->dict:
    """Ajoute au RUN actif les mandats explicitement autorisés par le développeur."""
    return client().command('run.mandates.add',locals())
@public_tool()
def run_stage_action_catalogue(project_id:str,run_id:str)->dict:
    """Lit les validations agent possibles pour l’étape et les mandats déclarés à l’Initialisation."""
    return client().command('run.stage.action_catalogue',locals())
@public_tool()
def run_stage_substep(project_id:str,run_id:str,request_id:str,key:str,state:str,description:str)->dict:
    """Enregistre une sous-étape réelle du RUN avec un identifiant par tentative."""
    return client().command('run.stage_substep',locals())
@public_tool()
def run_reevaluate(project_id:str,run_id:str)->dict:
    """Réévalue et clôture seulement sur preuves ; aucun rejeu ni levée de protection."""
    return client().command('run.reevaluate',locals())
@public_tool()
def session_archive(project_id:str,run_id:str,evaluation_digest:str,request_id:str)->dict:
    """Archive une session CLOSED validée, en conservant son RUN et ses preuves."""
    return client().command('session.archive',locals())
@public_tool()
def run_reconcile_archive(project_id:str,run_id:str,archive_path:str,expected_framing_digest:str)->dict:
    """Relocalise le seul change archivé du RUN direct propriétaire, sans rejeu."""
    try:return client().command('run.reconcile_archive',locals())
    except ClientError as error:raise ToolError(str(error)) from error
@public_tool()
def run_inspect_historical(project_id:str,run_id:str,archive_path:str)->dict:
    """Inspecte les preuves locales pour une régularisation historique explicite."""
    return client().command('run.inspect_historical',locals())
@public_tool()
def run_block(project_id:str,run_id:str,receipt_id:str,dependencies:list[str])->dict:
    """Arrêter sur des dépendances non satisfaites et produire BLOCKERS.md sans archiver le change."""
    return client().command('run.close',{**locals(),'branch':'BLOQUÉ'})

@public_tool()
def run_close_historical(project_id:str,run_id:str,archive_path:str,evidence_digest:str,receipt_id:str,authorization:str,reason:str,developer_authorized:bool)->dict:
    """Clôture historique autorisée ; aucun test rejoué ni acceptation reconstruite."""
    return client().command('run.close_historical',locals())
@public_tool()
async def wait_for_handoff(project_id:str,run_id:str,after:int=0,timeout_ms:int=86400000)->dict:
    """Attend mécaniquement exception ou revue finale sans tours LLM de suivi. Lectures seulement ; aucune décision ou exécution implicite."""
    if not 1<=timeout_ms<=86400000:raise ValueError('handoff-timeout-invalid')
    deadline=asyncio.get_running_loop().time()+timeout_ms/1000;c=client()
    while asyncio.get_running_loop().time()<deadline:
        try:
            result=await asyncio.to_thread(c.get,'handoff',project_id=project_id,run_id=run_id,after=after)
            if result['events'] or result['state'] in ('REVIEW_PENDING','CLOSED','BLOCKED','CANCELLED_BEFORE_START'):return result
        except ClientError as error:
            if str(error)!='cab-unavailable':raise
        await asyncio.sleep(1)
    return {'run_id':run_id,'state':'WAIT_TIMEOUT','after':after,'effects_issued':False}
@public_tool()
def native_bind(project_id:str,run_id:str,source_file:str='',codex_home:str='',resume:bool=False)->dict:
    """Rattache le journal du RUN ; source omise : résolution ciblée au SID, aucun contenu exporté."""
    import os
    return client().command('native.bind',{'project_id':project_id,'run_id':run_id,'source_file':source_file,'codex_home':codex_home or os.environ.get('CODEX_HOME',''),'resume':resume})
@public_tool()
def native_locate(project_id:str,session_id:str,codex_home:str='')->dict:
    """Prévol en lecture seule du seul SID Codex demandé ; ne crée aucun RUN."""
    import os
    return client().command('native.locate',{'project_id':project_id,'session_id':session_id,'codex_home':codex_home or os.environ.get('CODEX_HOME','')})

async def execute(kind,project_id,run_id,session_id,generation,request_id,argv,timeout_ms,resources,adapter_id='',files=None,phase='test',write_paths=None):
    c=client();data={'project_id':project_id,'run_id':run_id,'session_id':session_id,'generation':generation,'request_id':request_id,'kind':kind,'argv':argv,'timeout_ms':timeout_ms,'resources':resources or [],'phase':phase}
    if kind=='external':data.update(adapter_id=adapter_id,files=files or [])
    if write_paths:data['write_paths']=write_paths
    try:result=await asyncio.to_thread(c.command,'operation.start',data)
    except ClientError as error:
        return {'state':'ADMISSION_UNCONFIRMED','error':str(error),'request_id':request_id,'run_id':run_id,'retry_execution':False,'next_action':'read-same-receipt'}
    # Attente mécanique du même reçu, jamais de nouvelle exécution.
    deadline=asyncio.get_running_loop().time()+timeout_ms/1000+60
    while result['state'] in ('WAITING','INTENT','RUNNING') and asyncio.get_running_loop().time()<deadline:
        await asyncio.sleep(0.2)
        try:result=await asyncio.to_thread(c.get,'operation',project_id=project_id,run_id=run_id,request_id=request_id)
        except ClientError as error:
            if str(error)!='cab-unavailable':return {'state':'RECEIPT_UNCONFIRMED','error':str(error),'request_id':request_id,'run_id':run_id,'retry_execution':False}
    return result

@public_tool()
def ted_host(project_id:str,run_id:str,action:str,args:dict|None=None)->dict:
    """Prévol, édition hôte, revue, restauration et report sous mandat TED."""
    return client().command('ted.host',{'project_id':project_id,'run_id':run_id,
                                       'action':action,'args':args or {}})

@public_tool()
async def atelier_execute(project_id:str,run_id:str,session_id:str,generation:int,request_id:str,argv:list[str],timeout_ms:int=120000,resources:list[str]|None=None,write_paths:list[str]|None=None)->dict:
    """Exécute le test du RUN dans l’atelier ou sur le déploiement TED qualifié."""
    return await execute('local',project_id,run_id,session_id,generation,request_id,argv,timeout_ms,resources,
                         phase='write' if write_paths else 'test',write_paths=write_paths)
@public_tool()
def atelier_status(project_id:str,run_id:str,request_id:str)->dict:
    """Consulte le même reçu, sans rejeu."""
    try:return client().get('operation',project_id=project_id,run_id=run_id,request_id=request_id)
    except ClientError as error:
        return {'state':'NOT_FOUND' if str(error)=='not-found' else 'RECEIPT_UNCONFIRMED','error':str(error),'request_id':request_id,'run_id':run_id,'retry_execution':False}
@public_tool()
def external_describe(project_id:str,run_id:str,profile:dict)->dict:
    """Prépare les références publiques du profil ; les valeurs de connexion restent locales."""
    return client().command('external.describe',{'project_id':project_id,'run_id':run_id,'profile':profile})
@public_tool()
async def external_execute(project_id:str,run_id:str,session_id:str,generation:int,request_id:str,adapter_id:str,argv:list[str],resources:list[str],files:list[dict]|None=None,phase:str='test',timeout_ms:int=120000)->dict:
    """Exécute sur un banc déjà réservé et un profil attaché ; reçu et nettoyage obligatoires."""
    return await execute('external',project_id,run_id,session_id,generation,request_id,argv,timeout_ms,resources,adapter_id,files,phase)
@public_tool()
def external_status(project_id:str,run_id:str,request_id:str)->dict:
    """Lit le reçu durable ; UNKNOWN conserve la protection."""
    try:return client().get('operation',project_id=project_id,run_id=run_id,request_id=request_id)
    except ClientError as error:
        return {'state':'NOT_FOUND' if str(error)=='not-found' else 'RECEIPT_UNCONFIRMED','error':str(error),'request_id':request_id,'run_id':run_id,'retry_execution':False}
@public_tool()
def bank_reserve(project_id:str,run_id:str,resource:str)->dict:
    """Réserve une ressource déjà cadrée ; ne crée pas d’autorisation métier."""
    return client().command('bank.reserve',{'project_id':project_id,'run_id':run_id,'resource':resource})
@public_tool()
def external_release(project_id:str,run_id:str,lease_id:int,cleanup_request_id:str='',verification_request_id:str='')->dict:
    """Restitue un banc inutilisé ou un banc avec preuves de nettoyage et de vérification corrélées."""
    return client().command('bank.release',locals())
@public_tool()
def external_attach(project_id:str,run_id:str,profile:dict)->dict:
    """Attache une seule fois un profil approuvé ; réservé à l’autorité initiale."""
    return client().command('external.attach',locals())
@public_tool()
def session_coordinate(project_id:str,run_id:str,action:str,args:dict)->dict:
    """Abonnements, avis, boîte et acquittements par le codeur, sans relais courant du parent."""
    return client().command('coordinate',locals())
@public_tool()
def run_authorize_paths(project_id:str,run_id:str,request_id:str,paths:list[str],authorization:str)->dict:
    """En direct, enregistre l’autorisation du développeur pour des fichiers exacts du RUN rattaché."""
    return client().command('exception.authorize_direct_paths',locals())

@public_tool()
def autonomy_exception(project_id:str,run_id:str,request_id:str,category:str,summary:str)->dict:
    """Soumet seulement hors change, hors cadrage, outil absent ou consultation web."""
    return client().command('exception.request',locals())
@public_tool()
def autonomy_submit(project_id:str,run_id:str,submission_id:str,summary:str,tests:list[dict],limits:list[str]|None=None)->dict:
    """Soumet code et preuves finales ; tous les critères doivent être couverts."""
    limits=limits or []
    return client().command('run.submit',locals())
@public_tool()
def autonomy_review(project_id:str,run_id:str,submission_digest:str,decision:str,reason:str)->dict:
    """Revue finale par l’autorité du RUN ; aucun accord intermédiaire."""
    return client().command('run.review',locals())
@public_tool()
def incident_report(project_id:str,incident_id:str,category:str,summary:str,evidence:list[dict])->dict:
    """Déclare un incident avec références etSHA256, sans secret ni prompt."""
    return client().command('incident.report',locals())

@public_tool()
def session_effect(project_id:str,run_id:str,action:str,args:dict)->dict:
    """Commit/build/publication demandés ou reprise ; inspect puis request, même reçu, sans rejeu."""
    if action not in ('authorize','inspect','request','status','open_recovery','diagnose','remediate'):raise ValueError('session-effect-action-invalid')
    if set(args)&{'project_id','run_id'}:raise ValueError('session-effect-identity-invalid')
    result=client().command('session.effect.'+action,{'project_id':project_id,'run_id':run_id,**args})
    if action=='request' and result.get('state')=='INTENT':
        import time
        deadline=time.monotonic()+45
        while time.monotonic()<deadline:
            time.sleep(.5)
            result=client().command('session.effect.status',{'project_id':project_id,'run_id':run_id,'request_id':args['request_id']})
            if result.get('state')!='INTENT':break
    if action in ('request','status') and isinstance(result.get('delivery'),dict):
        item=result['delivery']
        return {'state':result['state'],'request_id':result['request_id'],'delivery_id':result.get('delivery_id'),'delivery_state':item.get('state'),'commit':item.get('commit'),'version':item.get('version'),'failed_steps':[s['key'] for s in item.get('steps',[]) if s['state'] in ('FAILED','UNKNOWN')]}
    return result

@public_tool()
def session_version_prepare(project_id:str,run_id:str,request_id:str,version:str)->dict:
    """Aligne les versions publiques CAB réservées avant qualification et commit."""
    return client().command('session.version.prepare',locals())
@public_tool()
def statistics(project_id:str,run_id:str,after:int=0)->dict:
    """Mesures bornées du RUN ; totaux historiques de session exclus, manques explicites."""
    return client().get('metrics',project_id=project_id,run_id=run_id,after=after)
@public_tool()
def statistics_begin(project_id:str,run_id:str,request_id:str,from_coding_start:bool=False)->dict:
    """Ouvre la mesure du change et ferme le contexte précédent du même SID, en autonomie."""
    return client().command('statistics.begin',locals())
@public_tool()
def statistics_end(project_id:str,run_id:str,request_id:str)->dict:
    """Ferme la période du seul RUN ; même request_id, même reçu sans rejeu."""
    return client().command('statistics.end',locals())
@public_tool()
def statistics_change(project_id:str,change:str,after:int=0)->dict:
    """Projection du STATISTICS.md local, seul maître, avec historique et champs structurés."""
    return client().command('statistics.change',locals())
@public_tool()
def change_refactoring(project_id: str, run_id: str, action: str, request_id: str = '',
                       preview_digest: str = '', confirmation: str = '',
                       keep: list[str] | None = None) -> dict:
    """Prévisualise, applique ou consulte la remise à zéro RCF/RCFP dans le RUN."""
    data = {'project_id': project_id, 'run_id': run_id}
    if action in ('preview', 'apply'):
        data['keep'] = keep or []
    if action in ('apply', 'status', 'resume'):
        data['request_id'] = request_id
    if action == 'apply':
        data.update(preview_digest=preview_digest, confirmation=confirmation)
    return client().command('change.refactoring.' + action, data)


@public_tool()
def statistics_archive_retirement(project_id:str,run_id:str,action:str,archive:str='',replacement:str|list[str]='',request_id:str='',preview_digest:str='',confirm:bool=False)->dict:
    """Prévisualise ou retire l’archive exacte du mandat, puis réconcilie SGS. Lit ou reprend le même reçu."""
    data={'project_id':project_id,'run_id':run_id}
    if action in ('preview','remove'):
        data.update(archive=archive,replacement=replacement)
    if action in ('remove','status','resume'):
        data['request_id']=request_id
    if action=='remove':
        data.update(preview_digest=preview_digest,confirm=confirm)
    return client().command('statistics.archive.'+action,data)


@public_tool()
def statistics_sync(project_id:str,request_id:str,change:str='',full:bool=False)->dict:
    """Demande la synchronisation CAB ; génération automatique, aucune rédaction statistique LLM."""
    return client().command('statistics.sync',locals())
@public_tool()
def statistics_project(project_id:str)->dict:
    """État du catalogue, du global dérivé et des jobs PostgreSQL du projet."""
    return client().command('statistics.project',locals())

def run():server.run(transport='stdio')
