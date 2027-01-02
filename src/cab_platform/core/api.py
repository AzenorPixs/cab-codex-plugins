"""Contrat public OpenAPI. Toutes les mutations délèguent aux commandes."""
import hashlib
import json
import secrets
from decimal import Decimal
from pathlib import Path
from subprocess import TimeoutExpired
from typing import Annotated,Any,Literal
from uuid import UUID
from django.contrib.auth import authenticate,login,logout
from django.db import transaction
from django.http import HttpResponse,JsonResponse,StreamingHttpResponse
from django.middleware.csrf import CsrfViewMiddleware,get_token
from django.core.exceptions import ObjectDoesNotExist
from django.db import DatabaseError, IntegrityError
from django.utils import timezone
from ninja import NinjaAPI,Schema
from ninja.errors import ValidationError as NinjaValidationError
from ninja.security import HttpBearer,APIKeyHeader,APIKeyCookie
from pydantic import Field, SecretStr, StrictBool, ValidationError as SchemaValidationError
from cab_platform import __version__
from cab_platform.connector_process import identity,alive
from cab_platform import bootstrap
from cab_platform.paths import config
from . import commands
from .auth import principal
from .interface_style import FIELDS as INTERFACE_STYLE_FIELDS, patch_group, patch_profile
from .models import Actor,Event,Incident,Lease,Maintenance,Metric,Operation,Project,Run,SessionProjection,Configuration,SystemUpdate,McpConnector,InterfacePreferencesProjection

class LocalBearer(HttpBearer):
    def authenticate(self,request,token):return principal(request)
class AdministratorKey(APIKeyHeader):
    param_name='X-CAB-Admin'
    def authenticate(self,request,key):
        if key:return principal(request,admin=True)
class WebSession(APIKeyCookie):
    param_name='sessionid'
    def authenticate(self,request,key):
        if key and request.user.is_authenticated:return principal(request)

api=NinjaAPI(title='CAB',version='1.0.0',description='Contrat CAB système ; règles métier Django. Bearer lié au pair Unix, administration locale explicite ou session Web avec CSRF.',auth=[LocalBearer(),AdministratorKey(),WebSession()])
class CodexWebAssociationRequest(Schema):
    web_account_id: str
    profile_id: str


class CodexWebCreatorResolution(Schema):
    web_account_id: str
    evidence: str = Field(max_length=1000)
    revocations_verified: StrictBool
    revoked_profile_ids: list[str] = Field(default_factory=list, max_length=128)


class Command(Schema):
    name:str
    data:dict[str,Any]
class Bootstrap(Schema):
    username:str
    password:str
    database_port:int=5433
class Login(Schema):
    username:str
    password:str
class ResponsiveProfile(Schema):
    layout:int=Field(default=100,ge=50,le=150)
    font:int=Field(default=100,ge=50,le=150)
class ResponsiveProfiles(Schema):
    mobile:ResponsiveProfile=Field(default_factory=ResponsiveProfile)
    tablet:ResponsiveProfile=Field(default_factory=ResponsiveProfile)
    hd:ResponsiveProfile=Field(default_factory=ResponsiveProfile)
    fullhd:ResponsiveProfile=Field(default_factory=ResponsiveProfile)
    qhd:ResponsiveProfile=Field(default_factory=ResponsiveProfile)
    uhd:ResponsiveProfile=Field(default_factory=ResponsiveProfile)
class InterfacePreferences(Schema):
    font_scale:int=Field(ge=80,le=160)
    theme:Literal['light','dark']
    responsive:ResponsiveProfiles|None=None
    developer_mode:bool|None=None
    page_responsive:dict[str,dict[str,dict[str,int]]]|None=None
class PageResponsiveAdjustment(Schema):
    page:str=Field(min_length=1,max_length=500)
    profile:Literal['mobile','tablet','hd','fullhd','qhd','uhd']
    field:Literal['layout','font']
    value:int=Field(ge=50,le=150)
class InterfaceStyleAdjustment(Schema):
    group:Literal['blocs','columns','general','menus','resolutions','tables','titles','top_bar']
    profile:Literal['mobile','tablet','hd','fullhd','qhd','uhd']|None=None
    values:dict[str,Any]=Field(default_factory=dict)
    reset:bool=False
class ServiceConfiguration(Schema):
    revision:str
    configuration:dict[str,Any]
class ProjectDefaultLicense(Schema):
    revision: str
    license: str = Field(min_length=1, max_length=255)

class NewProject(Schema):
    name:str
    folder:str
    request_id:str
    project_path:str=''

class ExistingProject(Schema):
    project_path:str

class ProjectConfigurationEdit(Schema):
    fields:dict[str,str]
    revision:str
    project_path:str|None=None

class ProjectDeletionPreview(Schema):
    delete_files:StrictBool

class ProjectDeletionConfirmation(ProjectDeletionPreview):
    purge_cab:StrictBool
    confirm:StrictBool
    deletion_digest:str=Field(min_length=64,max_length=64)

class VersionPolicyEdit(Schema):
    policy:int
    side:str
    revision:str
    preview_id:str|None=None

class ForgeEdit(Schema):
    fields:dict[str,str]
    token:str|None=None
    revision:str
    enabled:bool|None=None

class AgentUserRequest(Schema):
    agent:str
    username:str

class AgentUserRemove(Schema):
    agent:str
    id:int

@api.exception_handler(commands.Refused)
def refused(request,error):
    body={'error':error.code}
    if error.details is not None:
        body['details']=error.details
    return api.create_response(request,body,status=error.status)


def csrf_check(request):
    if getattr(request,'cab_peer',None):return
    checker=CsrfViewMiddleware(lambda req:HttpResponse())
    checker.process_request(request)
    result=checker.process_view(request,lambda *a:None,(),{})
    if result:raise commands.Refused('csrf-required',403)

@api.exception_handler(ObjectDoesNotExist)
def not_found(request,error):return api.create_response(request,{'error':'not-found'},status=404)

@api.exception_handler(IntegrityError)
def conflict(request,error):return api.create_response(request,{'error':'identity-conflict'},status=409)

@api.exception_handler(KeyError)
@api.exception_handler(TypeError)
@api.exception_handler(ValueError)
def invalid_input(request,error):return api.create_response(request,{'error':'command-input-invalid'},status=400)

class NotificationRead(Schema):
    id:UUID

class NotificationAnswer(NotificationRead):
    choice:str=Field(min_length=1,max_length=100)

class ReservationFileUpdate(Schema):
    content: str = Field(max_length=262144)
    digest: str = Field(pattern=r'^[0-9a-f]{64}$')


class ActionEdit(Schema):
    content: str = Field(max_length=2097152)
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    version: str | None = Field(default=None, max_length=80)


class TemplateEdit(Schema):
    content: str = Field(max_length=524288)
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    publication_variables: dict[str, str] | None = Field(default=None, max_length=5)


class TemplateMetadataEdit(Schema):
    version: str = Field(max_length=80)
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')


class ActionMetadataEdit(Schema):
    label: str = Field(max_length=275)
    scope: str = Field(max_length=300)
    version: str = Field(max_length=80)
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')


class ActionCreate(Schema):
    code: str = Field(max_length=80)
    label: str = Field(max_length=275)
    content: str = Field(max_length=2097152)
    mode: Literal['direct', 'piloté', 'run', 'host']
    scope: str = Field(default='', max_length=300)


class ActionSelection(Schema):
    prompts: list[str] = Field(default_factory=list, max_length=32)
    mandates: list[str] = Field(default_factory=list, max_length=32)


ExportFamily = Literal['prompt', 'mandat', 'template']
ExportActionCode = Annotated[str, Field(min_length=1, max_length=80)]


class ActionExportDestinations(Schema):
    prompt: str = Field(max_length=1500)
    mandat: str = Field(max_length=1500)
    template: str | None = Field(default=None, max_length=1500)


class ActionExportSettings(Schema):
    destination: str | None = Field(default=None, max_length=1500)
    destinations: ActionExportDestinations | None = None


class ActionExport(Schema):
    type: Literal['prompt', 'mandat', 'both'] | None = None
    families: list[ExportFamily] | None = Field(default=None, max_length=3)
    mode: Literal['selection', 'revised', 'all']
    destination: str | None = Field(default=None, max_length=1500)
    destinations: dict[ExportFamily, str] | None = None
    template: str | None = Field(default=None, max_length=80)
    action_selection: dict[Literal['prompt', 'mandat'], ExportActionCode | None] | None = None
    codes: list[str] = Field(default_factory=list, max_length=200)
    mandate_codes: list[str] = Field(default_factory=list, max_length=200)
    preview: str = Field(default='', max_length=64)
    overwrite: list[str] = Field(default_factory=list, max_length=500)


class ActionExportFolder(Schema):
    type: Literal['prompt', 'mandat']
    destination: str = Field(max_length=1500)
    path: str | None = Field(default=None, max_length=3072)


class ActionExportFolderOpen(Schema):
    type: ExportFamily
    destination: str = Field(max_length=1500)


class ActionExportFolderTicket(Schema):
    token: str = Field(pattern=r'^[0-9a-f]{64}$')


class ActionTransition(Schema):
    operation: Literal['enable', 'disable', 'delete', 'restore']
    confirmed: bool = False


class ActionPurge(Schema):
    preview: str = Field(pattern=r'^[0-9a-f]{64}$')
    confirmed: bool = False


@api.get('/actions/export/settings')
def action_export_settings(request):
    from cab_platform.action_export import settings
    return settings(principal(request, admin=True))


@api.post('/actions/export/settings')
def action_save_export_settings(request, body: ActionExportSettings):
    from cab_platform.action_export import settings
    destinations = body.destinations.model_dump(exclude_none=True) if body.destinations else None
    commands.require(body.destination is not None or destinations is not None,
                     'action-export-destination-invalid', 400)
    return settings(principal(request, admin=True), body.destination, destinations)


@api.post('/actions/export')
def action_export(request, body: ActionExport):
    from cab_platform.action_export import export
    return export(principal(request, admin=True), body)


@api.post('/actions/export/folder')
def action_export_folder(request, body: ActionExportFolder):
    from cab_platform.action_export import explore
    return explore(principal(request, admin=True), body.type, body.destination, body.path)


@api.post('/actions/export/folder/open')
def action_open_export_folder(request, body: ActionExportFolderOpen):
    from cab_platform.action_export import issue_folder_ticket
    return issue_folder_ticket(principal(request, admin=True), body.type, body.destination)


@api.post('/actions/export/folder/redeem', auth=None)
def action_redeem_export_folder(request, body: ActionExportFolderTicket):
    from cab_platform.action_export import redeem_folder_ticket
    return redeem_folder_ticket(getattr(request, 'cab_peer', None), body.token)


@api.post('/actions/compose')
def action_compose(request, body: ActionSelection):
    from cab_platform.action_catalog import selection
    principal(request)
    return {'actions': selection(body.prompts, body.mandates, include_base=True)}


@api.get('/actions/trash')
def action_trash(request):
    from cab_platform.action_catalog import trash
    principal(request)
    return {'actions': trash()}


@api.get('/actions/{kind}/{code}/purge')
def action_purge_preview(request, kind: str, code: str):
    from cab_platform.action_catalog import purge_preview
    principal(request, admin=True)
    return purge_preview(kind, code)


@api.post('/actions/{kind}/{code}/purge')
def action_purge(request, kind: str, code: str, body: ActionPurge):
    from cab_platform.action_catalog import purge
    principal(request, admin=True)
    commands.require(body.confirmed, 'action-purge-confirmation-required', 400)
    return purge(kind, code, body.preview)


@api.post('/actions/{kind}/{code}/status')
def action_status(request, kind: str, code: str, body: ActionTransition):
    from cab_platform.action_catalog import transition
    principal(request, admin=True)
    commands.require(body.operation != 'delete' or body.confirmed,
                     'action-delete-confirmation-required', 400)
    return transition(kind, code, body.operation)


@api.get('/prompts/resolve')
def resolve_prompt(request, code: str, project_root: str, change: str | None = None, session_id: str = ''):
    from cab_platform.action_catalog import active_prompt, rows
    from cab_platform.native_sources import same_git_worktree
    from cab_platform.prompt_dispatch import PromptError, dispatch
    from .native_access import consult_project

    actor = principal(request)
    root = str(commands.project_path(project_root))
    ready = Project.objects.filter(creation_state='READY')
    project = None
    if code != 'DOP':
        projects = ready if actor.role == 'admin' else actor.projects.filter(creation_state='READY')
        project = projects.filter(root=root).first()
        if project is None:
            project = next((candidate for candidate in projects
                            if same_git_worktree(actor.uid, candidate.root, root)), None)
    if project is None:
        native_thread = request.headers.get('X-CAB-Shared-Thread')
        project = consult_project(
            actor, ready.filter(root=root), session_id if native_thread is None else native_thread,
            peer=getattr(request, 'cab_peer', None), mcp=native_thread is not None,
            require_grant=False,
        )
    try:
        result = dispatch(code, root, lambda: rows('prompt'), active_prompt, change=change)
    except PromptError as error:
        raise commands.Refused(str(error), error.status) from error
    return {**result, 'project_id': project.pk}


@api.get('/templates')
def project_template_catalogue(request):
    from cab_platform.project_templates import template_catalogue

    actor = principal(request)
    try:
        return {'models': template_catalogue(), 'editable': actor.role == 'admin'}
    except (OSError, ValueError, RuntimeError, DatabaseError) as error:
        raise commands.Refused('template-unavailable', 503) from error


@api.post('/templates/{name}/metadata')
def project_template_metadata(request, name: str, body: TemplateMetadataEdit):
    from cab_platform.project_templates import save_template_version

    principal(request, admin=True)
    try:
        return {**save_template_version(name, body.version, body.sha256), 'editable': True}
    except KeyError:
        raise commands.Refused('template-not-found', 404) from None
    except (OSError, ValueError, RuntimeError, DatabaseError) as error:
        raise commands.Refused('template-unavailable', 503) from error


@api.get('/templates/licenses')
def project_license_catalogue(request):
    from cab_platform.project_templates import license_names

    principal(request)
    try:
        return {'licenses': license_names()}
    except (OSError, ValueError) as error:
        raise commands.Refused('license-catalogue-unavailable', 503) from error


@api.get('/templates/licenses/{name}')
def project_license_document(request, name: str):
    from cab_platform.project_templates import read_license

    principal(request)
    try:
        return {'content': read_license(name)}
    except KeyError:
        raise commands.Refused('license-not-found', 404) from None
    except (OSError, ValueError) as error:
        raise commands.Refused('license-unavailable', 503) from error


@api.get('/templates/license-catalogue')
def project_license_table(request, category: str | None = None):
    from cab_platform.license_catalogue import catalogue_rows

    principal(request)
    try:
        return {'licenses': catalogue_rows(category)}
    except KeyError:
        raise commands.Refused('license-category-not-found', 404) from None
    except (OSError, ValueError, DatabaseError) as error:
        raise commands.Refused('license-catalogue-unavailable', 503) from error


@api.post('/templates/devops.md/regenerate')
def regenerate_devops_template(request):
    from cab_platform.devops_template import regenerate

    principal(request, admin=True)
    try:
        return {**regenerate(), 'editable': False}
    except (OSError, ValueError, RuntimeError, DatabaseError) as error:
        raise commands.Refused('devops-template-regeneration-failed', 503) from error


@api.get('/templates/{name}')
def project_template(request, name: str, revision: bool = False):
    from cab_platform.project_templates import DEVOPS, TEMPLATE_FILES, read_template, template_revision

    actor = principal(request)
    try:
        if revision:
            return {**template_revision(name), 'editable': actor.role == 'admin' and name in TEMPLATE_FILES}
        return {'content': read_template(name)}
    except KeyError:
        raise commands.Refused('template-not-found', 404) from None
    except FileNotFoundError as error:
        code = 'devops-template-generation-pending' if name == DEVOPS else 'template-unavailable'
        raise commands.Refused(code, 503) from error
    except (OSError, ValueError, RuntimeError, DatabaseError) as error:
        raise commands.Refused('template-unavailable', 503) from error


@api.post('/templates/{name}')
def project_template_edit(request, name: str, body: TemplateEdit):
    from cab_platform.project_templates import save_template

    principal(request, admin=True)
    try:
        return {**save_template(name, body.content, body.sha256, body.publication_variables),
                'editable': True}
    except KeyError:
        raise commands.Refused('template-not-found', 404) from None
    except (OSError, ValueError, RuntimeError, DatabaseError) as error:
        raise commands.Refused('template-unavailable', 503) from error


@api.get('/actions/{kind}')
def action_list(request, kind: str):
    from cab_platform.action_catalog import rows
    principal(request)
    return {'actions': rows(kind)}


@api.post('/actions/{kind}')
def action_create(request, kind: str, body: ActionCreate):
    from cab_platform.action_catalog import create
    principal(request, admin=True)
    return create(kind, body.code, body.label, body.content, body.mode, body.scope)


@api.get('/actions/{kind}/{code}')
def action_detail(request, kind: str, code: str):
    from cab_platform.action_catalog import detail
    principal(request)
    return detail(kind, code)


@api.post('/actions/{kind}/{code}')
def action_edit(request, kind: str, code: str, body: ActionEdit):
    from cab_platform.action_catalog import edit
    principal(request, admin=True)
    return edit(kind, code, body.content, body.sha256, version=body.version)


@api.post('/actions/{kind}/{code}/metadata')
def action_metadata_edit(request, kind: str, code: str, body: ActionMetadataEdit):
    from cab_platform.action_catalog import edit
    principal(request, admin=True)
    return edit(kind, code, None, body.sha256, version=body.version, metadata=(body.label, body.scope))


@api.get('/reservations/{reservation_id}/file')
def reservation_file(request, reservation_id: int):
    from cab_platform.reservation_file_view import view
    return view(principal(request), reservation_id)


@api.post('/reservations/{reservation_id}/file')
def reservation_file_update(request, reservation_id: int, body: ReservationFileUpdate):
    from cab_platform.reservation_file_view import view
    return view(principal(request), reservation_id, body)


@api.get('/notifications')
def notifications_list(request):
    from cab_platform.notifications import administrator,serialize
    from .models import Notification
    administrator(request.auth)
    return {'notifications':[serialize(row) for row in Notification.objects.order_by('created','id')]}

@api.post('/notifications/read')
def notifications_read(request,body:NotificationRead):
    from cab_platform.notifications import read
    return read(request.auth,body.id)

@api.post('/notifications/answer')
def notifications_answer(request,body:NotificationAnswer):
    from cab_platform.notifications import answer
    return answer(request.auth,body.id,body.choice)

@api.post('/notifications/clear-messages')
def notifications_clear_messages(request):
    from cab_platform.notifications import clear_messages
    return clear_messages(request.auth)

@api.get('/health',auth=None)
def health(request):return {**bootstrap.status(),'csrf_token':get_token(request)}

@api.get('/cab-version',auth=None)
def cab_version(request):
    from django.db import DatabaseError
    from .models import CabVersionProjection
    try:row=CabVersionProjection.objects.filter(pk=1).first()
    except DatabaseError:return api.create_response(request,{'error':'version-unavailable'},status=503)
    return {'version':row.version if row else None,'git_version':row.git_version if row else None}

@api.get('/interface/preferences',auth=None)
def interface_preferences(request):
    from cab_platform.paths import runtime_config
    initialized=bool(runtime_config().get('initialized'));value={'font_scale':100,'theme':'light'}
    styles={'component_style':{},'profile_styles':{}}
    if initialized:
        record=Configuration.objects.filter(pk='interface').first()
        if record:
            value=InterfacePreferences.model_validate(record.value).model_dump()
            styles={key:record.value.get(key) or {} for key in styles}
    if value.get('responsive') is None:value['responsive']=ResponsiveProfiles().model_dump()
    if value.get('developer_mode') is None:value['developer_mode']=False
    if value.get('page_responsive') is None:value['page_responsive']={}
    return {**value,**styles,'style_fields':INTERFACE_STYLE_FIELDS,'persistent':initialized,'csrf_token':get_token(request)}

@api.post('/interface/preferences',auth=None)
def save_interface_preferences(request,body:InterfacePreferences):
    csrf_check(request)
    from cab_platform.paths import runtime_config
    commands.require(runtime_config().get('initialized'),'initialization-required',503)
    with transaction.atomic():
        record=Configuration.objects.select_for_update().filter(pk='interface').first()
        value=body.model_dump()
        if value['responsive'] is None:
            value['responsive']=(record.value.get('responsive') if record else None) or ResponsiveProfiles().model_dump()
        previous=bool(record.value.get('developer_mode',False)) if record else False
        if value['developer_mode'] is None:value['developer_mode']=previous
        if value['developer_mode']!=previous:principal(request,admin=True)
        value['page_responsive']=(record.value.get('page_responsive') if record else None) or {}
        value['component_style']=(record.value.get('component_style') if record else None) or {}
        value['profile_styles']=(record.value.get('profile_styles') if record else None) or {}
        Configuration.objects.update_or_create(pk='interface',defaults={'value':value})
        InterfacePreferencesProjection.objects.update_or_create(pk=1,defaults={'preferences':value})
    return {**value,'style_fields':INTERFACE_STYLE_FIELDS,'persistent':True}

@api.post('/interface/style')
def save_interface_style(request,body:InterfaceStyleAdjustment):
    csrf_check(request)
    principal(request,admin=True)
    with transaction.atomic():
        record=Configuration.objects.select_for_update().get(pk='interface')
        value=record.value.copy()
        try:
            if body.profile is not None:
                value=patch_profile(value,body.profile,body.group,body.values,body.reset)
            else:
                if body.group in ('general','resolutions'):
                    raise ValueError('interface-style-invalid')
                value['component_style']=patch_group(value.get('component_style'),body.group,body.values,body.reset)
        except ValueError as error:
            raise commands.Refused('interface-style-invalid',400) from error
        if value!=record.value:
            record.value=value
            record.save(update_fields=['value','updated'])
            InterfacePreferencesProjection.objects.update_or_create(pk=1,defaults={'preferences':value})
    return {key:value.get(key) or {} for key in ('component_style','profile_styles','responsive')}

@api.post('/interface/responsive/page',auth=None)
def save_page_responsive(request,body:PageResponsiveAdjustment):
    csrf_check(request)
    from cab_platform.paths import runtime_config
    commands.require(runtime_config().get('initialized'),'initialization-required',503)
    page=body.page
    commands.require(page.startswith('/') and '?' not in page and '#' not in page and not any(ord(c)<32 for c in page),'interface-page-invalid',400)
    with transaction.atomic():
        record=Configuration.objects.select_for_update().get(pk='interface')
        value=record.value.copy()
        commands.require(value.get('developer_mode') is True,'developer-mode-disabled',403)
        pages=value.get('page_responsive') or {}
        commands.require(page in pages or len(pages)<500,'interface-page-limit',400)
        profile=pages.setdefault(page,{}).setdefault(body.profile,{})
        profile[body.field]=body.value
        value['page_responsive']=pages
        record.value=value;record.save(update_fields=['value'])
        InterfacePreferencesProjection.objects.update_or_create(pk=1,defaults={'preferences':value})
    return {'page':page,'profile':body.profile,'field':body.field,'value':body.value}

@api.get('/administration/agents')
def administration_agents(request):
    principal(request,admin=True)
    from cab_platform.agent_binaries import inventory
    return inventory()


class AgentReminderSettings(Schema):
    seconds: int
    second_seconds: int
    last_seconds: int


@api.get('/administration/agent-reminders')
def agent_reminder_settings(request):
    principal(request,admin=True)
    from cab_platform.stage_reminders import settings
    return settings()


@api.post('/administration/agent-reminders')
def save_agent_reminder_settings(request,body:AgentReminderSettings):
    principal(request,admin=True)
    from cab_platform.stage_reminders import configure
    return configure(**body.model_dump())

class AgentProviderInput(Schema):
    name: str
    api_url: str
    models_url: str = ''
    key: SecretStr | None = None


class AgentApiKeyInput(Schema):
    provider_id: int = Field(gt=0, lt=2**63)
    key: SecretStr


class AgentApiKeyID(Schema):
    id: UUID


class AgentApiKeyReplacement(AgentApiKeyID):
    key: SecretStr


def agent_catalog_response(key, data):
    response = JsonResponse({key: data})
    response['Cache-Control'] = 'private, no-store'
    return response


@api.get('/administration/agent-providers')
def agent_providers(request):
    principal(request, admin=True)
    from cab_platform.agent_catalog import providers
    return agent_catalog_response('providers', providers())


@api.post('/administration/agent-providers')
def save_agent_provider(request, body: AgentProviderInput):
    principal(request, admin=True)
    from cab_platform.agent_catalog import add_provider
    return add_provider(**body.model_dump(exclude={'key'}),
                        key=body.key.get_secret_value() if body.key else None)


@api.get('/administration/agent-api-keys')
def agent_api_keys(request):
    principal(request, admin=True)
    from cab_platform.agent_catalog import keys
    return agent_catalog_response('keys', keys())


@api.post('/administration/agent-api-keys')
def save_agent_api_key(request, body: AgentApiKeyInput):
    principal(request, admin=True)
    from cab_platform.agent_catalog import add_key
    return add_key(body.provider_id, body.key.get_secret_value())


@api.post('/administration/agent-api-keys/reveal')
def reveal_agent_api_key(request, body: AgentApiKeyID):
    principal(request, admin=True)
    from cab_platform.agent_catalog import reveal_key
    return agent_catalog_response('key', reveal_key(body.id))


@api.post('/administration/agent-api-keys/replace')
def replace_agent_api_key(request, body: AgentApiKeyReplacement):
    principal(request, admin=True)
    from cab_platform.agent_catalog import replace_key
    return replace_key(body.id, body.key.get_secret_value())


@api.post('/administration/agent-api-keys/refresh')
def refresh_agent_key(request, body: AgentApiKeyID):
    principal(request, admin=True)
    from cab_platform.agent_key_health import request_refresh
    return request_refresh(body.id)


@api.post('/administration/agent-api-keys/remove')
def delete_agent_api_key(request, body: AgentApiKeyID):
    principal(request, admin=True)
    from cab_platform.agent_catalog import remove_key
    return remove_key(body.id)


CatalogID = Annotated[int, Field(gt=0, lt=2**63)]
PolicyPrice = Annotated[Decimal, Field(ge=0, max_digits=24, decimal_places=12)]


class CatalogRemoval(Schema):
    id: CatalogID


PolicyProviderID = Annotated[int, Field(strict=True, gt=0, lt=2**63)]


class ModelPolicyInput(Schema):
    name: str
    provider_ids: list[PolicyProviderID] | None = None
    sort_column: Literal['input_cost', 'output_cost', 'cache_read_cost', 'cache_write_cost'] = 'input_cost'
    sort_descending: bool = False
    model_filter: str = ''
    include_free: bool = True
    include_paid: bool = True
    context_min: int = 0
    output_min: int = 0
    input_price_min: PolicyPrice = Decimal(0)
    input_price_max: PolicyPrice = Decimal(0)
    output_price_min: PolicyPrice = Decimal(0)
    output_price_max: PolicyPrice = Decimal(0)
    cache_read_min: PolicyPrice = Decimal(0)
    cache_read_max: PolicyPrice = Decimal(0)
    cache_write_min: PolicyPrice = Decimal(0)
    cache_write_max: PolicyPrice = Decimal(0)


class ModelPolicyEdit(ModelPolicyInput):
    id: CatalogID


class AgentProviderEdit(AgentProviderInput):
    id: CatalogID


class CatalogSourceURL(Schema):
    url: str


def catalog_document(key):
    from cab_platform.agent_catalog_files import preview
    response = HttpResponse(preview(key), content_type='application/json')
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response


@api.get('/administration/agent-catalog-display')
def agent_catalog_display(request):
    principal(request, admin=True)
    from cab_platform.agent_catalog_files import display
    return agent_catalog_response('rows', display())


@api.get('/administration/agent-models/detail')
def agent_model_detail(request, id: CatalogID):
    principal(request, admin=True)
    from cab_platform.agent_catalog import model_document
    return agent_catalog_response('model', model_document(id))


@api.post('/administration/agent-catalog-scan')
def scan_agent_catalog(request):
    principal(request, admin=True)
    from cab_platform.agent_catalog_files import request_scan
    return request_scan()


@api.post('/administration/agent-providers/edit')
def edit_agent_provider(request, body: AgentProviderEdit):
    principal(request, admin=True)
    from cab_platform.agent_catalog import save_provider
    return save_provider(body.id, **body.model_dump(exclude={'id', 'key'}),
                         key=body.key.get_secret_value() if body.key else None)


@api.post('/administration/agent-providers/refresh')
def refresh_agent_provider(request, body: CatalogRemoval):
    principal(request, admin=True)
    from cab_platform.agent_catalog_files import request_download
    return request_download('provider-'+str(body.id))


@api.get('/administration/agent-providers/file')
def agent_provider_file(request, id: CatalogID):
    principal(request, admin=True)
    return catalog_document('provider-'+str(id))


@api.post('/administration/agent-completion-catalog')
def save_agent_completion_catalog(request, body: CatalogSourceURL):
    principal(request, admin=True)
    from cab_platform.agent_catalog_files import configure_completion
    return configure_completion(body.url)


@api.post('/administration/agent-completion-catalog/refresh')
def refresh_agent_completion_catalog(request):
    principal(request, admin=True)
    from cab_platform.agent_catalog_files import COMPLETION, request_download
    return request_download(COMPLETION)


@api.get('/administration/agent-completion-catalog/file')
def agent_completion_catalog_file(request):
    principal(request, admin=True)
    from cab_platform.agent_catalog_files import COMPLETION
    return catalog_document(COMPLETION)


@api.post('/administration/agent-providers/remove')
def delete_agent_provider(request, body: CatalogRemoval):
    principal(request, admin=True)
    from cab_platform.agent_catalog import remove_provider
    return remove_provider(body.id)


@api.get('/administration/agent-models')
def agent_models(request, policy_id: CatalogID | None = None):
    principal(request, admin=True)
    from cab_platform.agent_catalog import models
    return agent_catalog_response('models', models(policy_id))


@api.get('/administration/agent-model-policies')
def list_agent_model_policies(request):
    principal(request, admin=True)
    from cab_platform.model_policies import policy_list
    return agent_catalog_response('policies', policy_list())


@api.post('/administration/agent-model-policies')
def add_agent_model_policy(request, body: ModelPolicyInput):
    principal(request, admin=True)
    from cab_platform.model_policies import save_policy
    return save_policy(None, body.model_dump())


@api.post('/administration/agent-model-policies/edit')
def edit_agent_model_policy(request, body: ModelPolicyEdit):
    principal(request, admin=True)
    from cab_platform.model_policies import save_policy
    values = body.model_dump(exclude={'id'})
    if 'provider_ids' not in body.model_fields_set:
        values.pop('provider_ids')
    return save_policy(body.id, values)


@api.post('/administration/agent-model-policies/remove')
def delete_agent_model_policy(request, body: CatalogRemoval):
    principal(request, admin=True)
    from cab_platform.model_policies import remove_policy
    return remove_policy(body.id)


@api.get('/administration/agent-status')
def administration_agent_status(request):
    principal(request,admin=True)
    from .models import Agent
    return {'agents':list(Agent.objects.order_by('position','id').values('id','label','position','installed','running','local_version','mcp_connected','mcp_versions'))}

@api.get('/administration/agent-users')
def administration_agent_users(request,agent:str):
    principal(request,admin=True)
    from cab_platform.agent_users import list_users
    return list_users(agent)

@api.post('/administration/agent-users')
def administration_agent_user_add(request,body:AgentUserRequest):
    principal(request,admin=True)
    from cab_platform.agent_users import register_user
    return register_user(body.agent,body.username)

@api.post('/administration/agent-users/remove')
def administration_agent_user_remove(request,body:AgentUserRemove):
    principal(request,admin=True)
    from cab_platform.agent_users import remove_user
    return remove_user(body.agent,body.id)

class AgentReconcileRequest(Schema):
    agent:str

@api.post('/administration/agent-users/reconcile')
def administration_agent_users_reconcile(request,body:AgentReconcileRequest):
    principal(request,admin=True)
    from cab_platform.agent_users import request_reconciliation
    return request_reconciliation(body.agent)

@api.get('/administration/agent-config-preview')
def administration_agent_config_preview(request,agent:str,id:int):
    principal(request,admin=True)
    from django.http import JsonResponse
    from cab_platform.agent_config_view import read_configuration
    response=JsonResponse({'content':read_configuration(agent,id)})
    response['Cache-Control']='private, no-store'
    response['X-Content-Type-Options']='nosniff'
    return response

@api.get('/administration/configuration')
def administration_configuration(request):
    principal(request,admin=True)
    from cab_platform.administration import view
    return view()

@api.post('/administration/configuration')
def save_administration_configuration(request,body:ServiceConfiguration):
    principal(request,admin=True)
    from cab_platform.administration import save
    result=save(body.revision,body.configuration)
    if result['logging_reload']:
        import os,signal
        os.kill(os.getppid(),signal.SIGHUP)
    return result

@api.get('/administration/codex-project-access')
def administration_codex_project_access(request):
    from .codex_web_project_access import administration_view
    return administration_view(principal(request, admin=True))


@api.post('/administration/codex-project-access/associations')
def request_codex_web_association(request, body: CodexWebAssociationRequest):
    from .codex_web_project_access import request_association
    result = request_association(principal(request, admin=True), body.web_account_id, body.profile_id)
    response = JsonResponse({**result, 'expires_at': result['expires_at'].isoformat()})
    response['Cache-Control'] = 'no-store'
    return response


@api.post('/administration/codex-project-access/associations/{association_id}/{operation}')
def manage_codex_web_association(request, association_id: int, operation: Literal['activate', 'revoke']):
    from .codex_web_project_access import manage_association
    return manage_association(principal(request, admin=True), association_id, revoke=operation == 'revoke')


@api.post('/administration/codex-project-access/projects/{project_id}/creator')
def resolve_codex_web_project_creator(request, project_id: str, body: CodexWebCreatorResolution):
    actor = principal(request, admin=True)
    commands.require(body.revocations_verified, 'codex-web-revocation-history-unverified', 409)
    from .codex_web_project_access import resolve_historical_creator
    return resolve_historical_creator(actor, project_id, body.web_account_id, body.evidence, body.revoked_profile_ids)


@api.get('/administration/project-settings')
def administration_project_settings(request):
    principal(request,admin=True)
    from cab_platform.administration import project_projection
    return project_projection()

@api.post('/administration/project-settings')
def save_administration_project_settings(request,body:ServiceConfiguration):
    principal(request,admin=True)
    from cab_platform.administration import save
    return save(body.revision,body.configuration,projects_only=True)

class ProjectPosixRefresh(Schema):
    request_id: str


@api.get('/administration/project-settings/posix-refresh')
def administration_project_posix_refresh(request):
    principal(request, admin=True)
    from cab_platform.project_posix import refresh_status

    return refresh_status()


@api.post('/administration/project-settings/posix-refresh')
def request_administration_project_posix_refresh(request, body: ProjectPosixRefresh):
    principal(request, admin=True)
    from cab_platform.project_posix import request_refresh

    return request_refresh(body.request_id)


@api.get('/administration/devops')
def administration_devops(request):
    principal(request, admin=True)
    from cab_platform.devops_settings import settings_view
    response = JsonResponse(settings_view())
    response['Cache-Control'] = 'no-store'
    return response


@api.post('/administration/devops')
def save_administration_devops(request, body: ServiceConfiguration):
    principal(request, admin=True)
    from cab_platform.devops_settings import save_settings
    response = JsonResponse(save_settings(body.revision, body.configuration))
    response['Cache-Control'] = 'no-store'
    return response


@api.get('/administration/project-default-license')
def administration_project_default_license(request):
    principal(request, admin=True)
    from cab_platform.administration import project_default_license

    return project_default_license()


@api.post('/administration/project-default-license')
def save_administration_project_default_license(request, body: ProjectDefaultLicense):
    principal(request, admin=True)
    from cab_platform.administration import save_project_default_license

    return save_project_default_license(body.revision, body.license)


@api.post('/bootstrap',auth=None)
def initialize(request,body:Bootstrap):
    csrf_check(request)
    try:return bootstrap.initialize(body.model_dump(),request.headers.get('X-CAB-Bootstrap',''))
    except bootstrap.BootstrapError as error:return api.create_response(request,{'error':str(error)},status=409)

@api.post('/login',auth=None)
def web_login(request,body:Login):
    csrf_check(request)
    user=authenticate(request,username=body.username,password=body.password)
    if user is None:return api.create_response(request,{'error':'authentication-required'},status=401)
    login(request,user);return {'authenticated':True}

@api.post('/logout')
def web_logout(request):logout(request);return {'authenticated':False}

def run_data(run):
    from .run_replacement import closed_recovery
    change=run.change_record if run.state!='CANCELLED_BEFORE_START' else None
    from .monitor import run_task_snapshot
    tasks = run_task_snapshot(run) if change else {}
    done = change.tasks_done if tasks is None and change else (tasks or {}).get('tasks_done')
    total = change.tasks_total if tasks is None and change else (tasks or {}).get('tasks_total')

    projection = getattr(run, 'sessionprojection', None)
    return {'project_id':run.project_id,'run_id':run.run_id,'session_id':run.session_id,'mode':run.mode,'change':run.change,'state':run.state,'suspension':run.suspension,'generation':run.generation,'cycle_steps':run.cycle_steps,'cycle_profile':run.configuration.get('cycle_profile',''),'stage':run.stage,'stage_progress':projection.stage_progress if projection else {},'lot_code':projection.lot_code if projection else None,'phase':run.phase or None,'tasks_done':done,'tasks_total':total,'updated':run.updated.isoformat(),'replacement':run.configuration.get('replacement'),'closed_recovery':closed_recovery(run)}

def operation_data(op):
    resolution=Event.objects.filter(run=op.run,kind='operation-reconciled-stopped',data__operation_id=op.pk).order_by('-pk').first()
    return {'id':op.pk,'request_id':op.request_id,'state':op.state,'receipt':op.receipt or None,'receipt_digest':op.receipt_digest or None,'source_revision':op.source_revision,'reconciliation':resolution.data['receipt'] if resolution else None}

@api.get('/projects')
def projects(request):
    actor=principal(request);rows=Project.objects.all() if actor.role=='admin' else actor.projects.all()
    from cab_platform.projects import project_data
    return {'projects':[{**project_data(p),'can_delete':actor.role=='admin'} for p in rows.order_by('name','root')]}

@api.get('/projects/settings')
def projects_settings(request):
    principal(request,admin=True)
    from cab_platform.projects import settings_view
    return settings_view()

@api.get('/projects/browse')
def browse_project_directories(request,path:str=''):
    principal(request,admin=True)
    from cab_platform.projects import browse_directories
    return browse_directories(path)

@api.post('/projects/import')
def add_existing_project(request,body:ExistingProject):
    actor=principal(request,admin=True)
    from cab_platform.projects import add_existing_project,project_data
    project,created=add_existing_project(actor,body.project_path)
    return {**project_data(project),'created':created}

@api.get('/projects/{project_id}/artifacts')
def read_project_artifacts(request,project_id:str):
    actor=principal(request)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    from cab_platform.project_artifacts import snapshot
    return snapshot(project)


@api.get('/projects/{project_id}/artifacts/builds/{kind}/{tag}')
def read_published_artifact_build(request, project_id: str, kind: str, tag: str):
    actor = principal(request)
    project = Project.objects.filter(pk=project_id).first()
    commands.require(project is not None, 'project-not-authorized', 403)
    commands.scope(actor, project)
    from cab_platform.project_artifacts import published_build
    return {'build': published_build(project, kind, tag)}


@api.get('/projects/{project_id}/published-artifacts')
def read_published_artifacts(request,project_id:str):
    actor=principal(request)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    from .models import ProjectArtifact,ProjectForgeArtifact,ProjectForgeArtifactPublication
    from cab_platform.forge_publish_artifacts import public
    local_kinds=list(ProjectArtifact.objects.filter(project=project).values_list('kind',flat=True).distinct())
    jobs=ProjectForgeArtifactPublication.objects.filter(project=project).order_by('forge','-created').distinct('forge')
    return {'rows':list(ProjectForgeArtifact.objects.filter(project=project).values('forge','source','artifacts')),
            'local_kinds':local_kinds,'jobs':{job.forge:public(job) for job in jobs}}


class ArtifactBuildInput(Schema):
    request_id: str


@api.get('/projects/{project_id}/published-artifacts/receipts/{request_id}')
def read_publication_receipt(request,project_id:str,request_id:str):
    actor=principal(request)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    from .models import ProjectForgeArtifactPublication
    from cab_platform.forge_publish_artifacts import public
    job=ProjectForgeArtifactPublication.objects.filter(pk=request_id,project=project).first()
    commands.require(job is not None,'artifact-publication-receipt-missing',404)
    return public(job)


class ArtifactReconciliationInput(ArtifactBuildInput):
    tag: str
    image_id: str


@api.post('/projects/{project_id}/published-artifacts/reconcile')
def reconcile_project_artifacts(request,project_id:str,body:ArtifactReconciliationInput):
    actor=principal(request,admin=True)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    from cab_platform.forge_publish_artifacts import reconcile_docker
    return reconcile_docker(project,body.request_id,body.tag,body.image_id)


class ArtifactPublicationInput(ArtifactBuildInput):
    platform: str | None = None
    source_digest: str | None = None


@api.post('/projects/{project_id}/published-artifacts/{forge}')
def publish_project_artifacts(request,project_id:str,forge:str,body:ArtifactPublicationInput):
    actor=principal(request,admin=True)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    from cab_platform.forge_publish_artifacts import request as enqueue
    return enqueue(project,forge.upper(),body.request_id,platform=body.platform,source_digest=body.source_digest)


@api.post('/projects/{project_id}/artifacts/{kind}/build')
def build_project_artifact(request,project_id:str,kind:str,body:ArtifactBuildInput):
    actor=principal(request,admin=True)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    from cab_platform.project_artifacts import BuildConfigurationRefused, request_build
    try:
        return request_build(project,kind,body.request_id)
    except BuildConfigurationRefused as error:
        return api.create_response(request, {'error':error.code, 'details':{
            'phase':'configuration', 'steps':['configuration'],
            'configuration':error.configuration, 'process_started':False,
        }}, status=error.status)


@api.get('/projects/{project_id}/git/files/{kind}')
def project_git_files(request,project_id:str,kind:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import files_overview
    return files_overview(project,kind)

@api.get('/projects/{project_id}/git/branches')
def project_git_branches(request,project_id:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import branches_overview
    return {**branches_overview(project), 'can_align': actor.role == 'admin'}

@api.get('/projects/{project_id}/git/alignment-preview')
def project_git_alignment_preview(request, project_id: str):
    principal(request, admin=True)
    from cab_platform.branch_alignment import preview
    project = Project.objects.filter(pk=project_id, creation_state='READY').first()
    if project is None:
        return api.create_response(request, {'error': 'project-not-authorized'}, status=403)
    return preview(project)


class GitAlignmentDecision(Schema):
    defer: dict[str, str] = Field(default_factory=dict, max_length=128)


@api.post('/projects/{project_id}/git/alignment/{request_id}')
def align_project_git_branches(request, project_id: str, request_id: str, resume: int | None = None,
                               retire_branch: str | None = None, expected_commit: str | None = None,
                               body: GitAlignmentDecision | None = None):
    principal(request, admin=True)
    from cab_platform.branch_alignment import align
    project = Project.objects.filter(pk=project_id, creation_state='READY').first()
    if project is None:
        return api.create_response(request, {'error': 'project-not-authorized'}, status=403)
    return align(project, request_id, resume=resume, retire_branch=retire_branch,
                 expected_commit=expected_commit, defer=body.defer if body else None)


@api.get('/projects/{project_id}/git/alignment/{request_id}')
def project_git_alignment_status(request, project_id: str, request_id: str):
    principal(request, admin=True)
    from cab_platform.branch_alignment import status
    project = Project.objects.filter(pk=project_id, creation_state='READY').first()
    if project is None:
        return api.create_response(request, {'error': 'project-not-authorized'}, status=403)
    return status(project, request_id)


class GuidedGitAlignmentDecision(Schema):
    branch: str = Field(max_length=128)
    digest: str = Field(min_length=64, max_length=64)
    choice: Literal['KEEP', 'REMOVE', 'MERGE_REMOVE', 'REMOVE_PURGE']
    orphan_change: str | None = Field(default=None, max_length=200)
    successor_run: str | None = Field(default=None, max_length=128)


def _guided_git_project(request, project_id):
    principal(request, admin=True)
    project = Project.objects.filter(pk=project_id, creation_state='READY').first()
    commands.require(project is not None, 'project-not-authorized', 403)
    return project


@api.get('/projects/{project_id}/git/alignment-guided/{request_id}')
def guided_git_alignment_status(request, project_id: str, request_id: str):
    from cab_platform.branch_alignment import guided_status

    return {'receipts': guided_status(_guided_git_project(request, project_id), request_id)}


@api.get('/projects/{project_id}/git/alignment-guided-preview')
def guided_git_alignment_preview(request, project_id: str, branch: str, file: str | None = None,
                                 local: bool = False, orphan_change: str | None = None,
                                 successor_run: str | None = None):
    from cab_platform.branch_alignment import guided_preview

    return guided_preview(_guided_git_project(request, project_id), branch, file=file, local=local,
                          orphan_change=orphan_change, successor_run=successor_run)


@api.post('/projects/{project_id}/git/alignment-guided/{request_id}')
def guided_git_alignment_apply(request, project_id: str, request_id: str,
                               body: GuidedGitAlignmentDecision):
    from cab_platform.branch_alignment import guided_apply

    return guided_apply(_guided_git_project(request, project_id), request_id,
                        body.branch, body.digest, body.choice,
                        orphan_change=body.orphan_change, successor_run=body.successor_run)


@api.post('/projects/{project_id}/git/alignment-guided/{request_id}/restore')
def guided_git_alignment_restore(request, project_id: str, request_id: str, branch: str):
    from cab_platform.branch_alignment import guided_restore

    return guided_restore(_guided_git_project(request, project_id), request_id, branch)


@api.get('/projects/{project_id}/forges/{forge}/commit/{commit}')
def project_forge_commit(request,project_id:str,forge:str,commit:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.forge_repository import commit_details
    return commit_details(project,forge.upper(),commit)

@api.get('/projects/{project_id}/forges/{forge}/comparison')
def project_forge_comparison(request,project_id:str,forge:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.forge_comparison import details
    return details(project,forge.upper())

@api.get('/projects/{project_id}/git/commit-removal')
def preview_git_commit_removal(request,project_id:str):
    principal(request,admin=True)
    from cab_platform.git_commit_remove import inspect
    return inspect(Project.objects.get(pk=project_id))

class GitCommitRemoval(Schema):
    expected_head:str
    expected_parent:str
    expected_branch:str
    mode:Literal['keep','discard']
    expected_status:str=''

@api.get('/projects/{project_id}/git/commit-removal/details')
def git_commit_removal_details(request,project_id:str,expected_head:str,expected_parent:str,expected_branch:str):
    principal(request,admin=True)
    from cab_platform.git_commit_remove import restoration_plan
    return restoration_plan(Project.objects.get(pk=project_id),expected_head,expected_parent,expected_branch)

@api.post('/projects/{project_id}/git/commit-removal')
def remove_git_commit(request,project_id:str,body:GitCommitRemoval):
    principal(request,admin=True)
    from cab_platform.git_commit_remove import remove
    return remove(project_id,body.expected_head,body.expected_parent,body.expected_branch,body.mode,body.expected_status)

@api.get('/projects/{project_id}/git/tag')
def read_project_git_tag(request,project_id:str,name:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.git_tag_edit import read_tag
    return read_tag(project,name)

class GitTagEditInput(Schema):
    name:str
    new_name:str
    description:str
    expected_oid:str
    expected_commit:str

class GitTagCreateInput(Schema):
    name:str
    description:str
    expected_commit:str

@api.post('/projects/{project_id}/git/tag/create')
def create_project_git_tag(request,project_id:str,body:GitTagCreateInput):
    principal(request,admin=True)
    from cab_platform.git_tag_edit import create_tag
    return create_tag(project_id,body.name,body.description,body.expected_commit)

@api.post('/projects/{project_id}/git/tag')
def edit_project_git_tag(request,project_id:str,body:GitTagEditInput):
    principal(request,admin=True)
    from cab_platform.git_tag_edit import edit_tag
    return edit_tag(project_id,body.name,body.new_name,body.description,body.expected_oid,body.expected_commit)

class GitStageModifiedInput(Schema):
    digest:str

@api.get('/projects/{project_id}/git/stage-modified')
def preview_stage_modified(request,project_id:str):
    principal(request,admin=True)
    from cab_platform.git_stage_modified import describe
    return describe(Project.objects.get(pk=project_id))

@api.post('/projects/{project_id}/git/stage-modified')
def stage_modified(request,project_id:str,body:GitStageModifiedInput):
    principal(request,admin=True)
    from cab_platform.git_stage_modified import stage
    return stage(project_id,body.digest)

@api.get('/projects/{project_id}/git/changes')
def project_git_changes(request,project_id:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import changes_overview
    return changes_overview(project)

@api.get('/projects/{project_id}/git/history')
def project_git_history(request,project_id:str,page:int=1,head:str='',search:str=''):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import commit_history
    return commit_history(project,page,head,search)

class GitHistoryRemoval(Schema):
    expected_head:str
    commits:list[str]

@api.post('/projects/{project_id}/git/history/remove')
def project_git_history_remove(request,project_id:str,body:GitHistoryRemoval):
    principal(request,admin=True)
    from cab_platform.git_history_remove import remove_selected
    return remove_selected(project_id,body.expected_head,body.commits)

class GitCommitMetadataInput(Schema):
    request_id:str
    commit:str
    expected_head:str
    expected_branch:str
    refs_digest:str
    author:str
    email:str
    date:str
    message:str
    tag_name:str=''
    new_tag:str=''
    tag_description:str=''

@api.get('/projects/{project_id}/git/history/commit/{commit}/metadata')
def project_git_commit_metadata(request,project_id:str,commit:str,head:str=''):
    principal(request,admin=True)
    from cab_platform.git_commit_metadata import preview
    return preview(Project.objects.get(pk=project_id),commit,head)

@api.post('/projects/{project_id}/git/history/commit-metadata')
def project_git_edit_commit_metadata(request,project_id:str,body:GitCommitMetadataInput):
    principal(request,admin=True)
    from cab_platform.git_commit_metadata import edit
    return edit(project_id,body.model_dump())

@api.get('/projects/{project_id}/git/history/commit/{commit}')
def project_git_history_commit(request,project_id:str,commit:str,head:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import commit_overview
    return commit_overview(project,commit,head)

@api.get('/projects/{project_id}/git/commit/{commit}')
def project_git_commit(request,project_id:str,commit:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import commit_overview
    return commit_overview(project,commit)

class GitMonitorSettings(Schema):
    quiet_seconds:int
    interval_seconds:int
    maximum_seconds:int
    forge_auto_interval_minutes:int=60

@api.get('/administration/git')
def git_monitor_settings(request):
    principal(request,admin=True)
    from cab_platform.git_monitor_config import read
    return read()

@api.post('/administration/git')
def save_git_monitor_settings(request,body:GitMonitorSettings):
    principal(request,admin=True)
    from cab_platform.git_monitor_config import save
    return save(body.model_dump())

@api.post('/projects/{project_id}/git/status/refresh/manual')
def refresh_project_git_status_manually(request,project_id:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import refresh_status
    return {'git_status':refresh_status(project.pk,manual=True)}

@api.post('/projects/{project_id}/git/status/refresh')
def refresh_project_git_status(request,project_id:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_git import refresh_status
    return {'git_status':refresh_status(project.pk)}

class GitCommitInput(Schema):
    author:str|None = None
    email:str|None = None
    date:str|None = None
    tag_description:str|None = None
    change:str = ''
    tag:str|None = None
    description:str = ''
    expected_tag:str = ''
    request_id:str = ''

@api.post('/projects/{project_id}/git/commit')
def commit_project_git(request,project_id:str,body:GitCommitInput):
    principal(request,admin=True)
    from cab_platform.project_git import commit_local,commit_progress
    try:
        return commit_local(project_id,body.tag,body.description,body.expected_tag,body.request_id,author=body.author,email=body.email,date=body.date,tag_description=body.tag_description,change=body.change)
    except Exception:
        if body.request_id and len(body.request_id)<=80 and all(c in '0123456789abcdef-' for c in body.request_id):
            commit_progress(project_id,body.request_id,'failed')
        raise

@api.post('/projects/{project_id}/git/commit-stream')
def stream_project_git_commit(request,project_id:str,body:GitCommitInput):
    principal(request,admin=True)
    import asyncio
    import threading
    from django.db import close_old_connections
    from cab_platform.project_git import commit_local,commit_progress
    async def events():
        loop = asyncio.get_running_loop()
        queue = asyncio.Queue()
        def send(event):
            try:
                loop.call_soon_threadsafe(queue.put_nowait,event)
            except RuntimeError:
                pass
        def work():
            emitted = 0
            truncated = False
            def output(text):
                nonlocal emitted,truncated
                remaining = 1048576 - emitted
                if remaining > 0:
                    part = text[:remaining]
                    emitted += len(part)
                    if part:send({'type':'output','text':part})
                if len(text) > remaining and not truncated:
                    truncated = True
                    send({'type':'output','text':'\n[Sortie limitée à 1 Mio.]\n'})
            try:
                result=commit_local(project_id,body.tag,body.description,body.expected_tag,body.request_id,output,author=body.author,email=body.email,date=body.date,tag_description=body.tag_description,change=body.change)
                send({'type':'result','result':result})
            except commands.Refused as error:
                if body.request_id and len(body.request_id)<=80 and all(c in '0123456789abcdef-' for c in body.request_id):
                    try:commit_progress(project_id,body.request_id,'failed')
                    except Exception:pass
                send({'type':'error','error':error.code})
            except Exception:
                if body.request_id and len(body.request_id)<=80 and all(c in '0123456789abcdef-' for c in body.request_id):
                    try:commit_progress(project_id,body.request_id,'failed')
                    except Exception:pass
                send({'type':'error','error':'project-git-commit-uncertain'})
            finally:
                close_old_connections()
                send({'type':'end'})
        threading.Thread(target=work,daemon=True,name='cab-git-commit-stream').start()
        while True:
            event=await queue.get()
            yield (json.dumps(event,ensure_ascii=False)+'\n').encode('utf-8')
            if event['type']=='end':break
    response=StreamingHttpResponse(events(),content_type='application/x-ndjson; charset=utf-8')
    response['Cache-Control']='no-store'
    response['X-Accel-Buffering']='no'
    return response

@api.post('/projects/{project_id}/git/clean')
def clean_project_git(request,project_id:str):
    principal(request,admin=True)
    from cab_platform.project_git import clean_packed_objects
    return {'git_status':clean_packed_objects(project_id)}

@api.post('/projects/{project_id}/git/initialize')
def initialize_project_git(request,project_id:str):
    principal(request,admin=True)
    from cab_platform.project_git import initialize
    return initialize(project_id)

@api.post('/projects/{project_id}/refresh')
def refresh_project(request,project_id:str,include_forges:bool=True,include_git:bool=True):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.project_metadata import synchronize
    return {'public_metadata':synchronize(project.pk,include_forges=include_forges,include_git=include_git)}

@api.get('/projects/{project_id}/effective-licences')
def project_effective_licences(request, project_id: str):
    from django.db.models import Q
    from cab_platform.project_configuration_edit import effective_project_licences

    actor = principal(request)
    project = Project.objects.filter(Q(pk=project_id) | Q(identifier=project_id)).first()
    commands.require(project is not None, 'project-not-authorized', 403)
    if actor.role != 'admin':
        commands.scope(actor, project)
    response = JsonResponse({'licences': effective_project_licences((project.public_metadata or {}).get('values', {}))})
    response['Cache-Control'] = 'no-store'
    return response


class ProjectDevopsRegeneration(Schema):
    sha256: str | None


def devops_project_for_request(request, project_id, *, admin=False):
    from django.db.models import Q

    actor = principal(request, admin=admin)
    project = Project.objects.filter(Q(pk=project_id) | Q(identifier=project_id)).first()
    commands.require(project is not None, 'project-not-authorized', 403)
    if actor.role != 'admin':
        commands.scope(actor, project)
    commands.require(project.creation_state == 'READY', 'project-creation-needs-reconciliation', 409)
    return actor, project


@api.get('/devops/system/host')
def devops_system_host(request):
    from cab_platform.devops_system import host_identity

    principal(request)
    response = JsonResponse(host_identity())
    response['Cache-Control'] = 'no-store'
    return response


@api.get('/devops/system/packages/{category}')
def devops_system_packages(request, category: str):
    from cab_platform.devops_system import SOURCES
    from .models import DevOpsInventory

    principal(request)
    if category == 'github':
        from cab_platform.github_packages import public_row
        from .models import GithubPackage

        packages = [public_row(row) for row in GithubPackage.objects.order_by('repository')]
        response = JsonResponse({
            'source': 'CAB',
            'items': [{'name': item['name'], 'version': item['local']['version']}
                      for item in packages if item['local']],
            'collected_at': max((item['checked_at'] for item in packages if item['checked_at']), default=None),
            'unavailable': bool(packages) and all(item['error'] for item in packages),
        })
        response['Cache-Control'] = 'no-store'
        return response
    commands.require(category in SOURCES, 'devops-package-category-not-found', 404)
    row = DevOpsInventory.objects.filter(category=category).first()
    response = JsonResponse({
        'source': row.source if row and row.source else SOURCES[category],
        'items': row.inventory if row else None,
        'collected_at': row.collected_at if row else None,
        'unavailable': bool(row and row.unavailable),
    })
    response['Cache-Control'] = 'no-store'
    return response


class GithubPackageDiscovery(Schema):
    url: str
    major: int | None = None


class GithubPackageAdd(GithubPackageDiscovery):
    name: str
    asset: str
    member: str = ''


class GithubPackageEdit(Schema):
    name: Annotated[str, Field(min_length=1, max_length=120)]
    asset: Annotated[str, Field(min_length=1, max_length=240)]
    member: Annotated[str, Field(max_length=240)] = ''
    major: Annotated[int, Field(ge=0, le=99999999)] | None = None
    expected_revision: Annotated[int, Field(ge=0)]


class GithubPackageOperation(Schema):
    action: str
    request_id: str
    confirmed: StrictBool
    expected_digest: str | None = None


@api.get('/devops/github-packages')
def list_github_packages(request):
    from cab_platform.github_packages import public_row
    from .models import GithubPackage

    actor = principal(request)
    response = JsonResponse({'admin': actor.role == 'admin', 'packages': [
        public_row(row) for row in GithubPackage.objects.order_by('repository') if row.data
    ]})
    response['Cache-Control'] = 'no-store'
    return response


def github_package_result(function, *args):
    from cab_platform.github_packages import GithubPackageError
    from .models import GithubPackage

    try:
        return function(*args)
    except GithubPackage.DoesNotExist as error:
        raise commands.Refused('github-package-not-found', 404) from error
    except GithubPackageError as error:
        raise commands.Refused(str(error), 409) from error
    except (OSError, ValueError) as error:
        raise commands.Refused('github-package-source-unavailable', 503) from error


@api.post('/devops/github-packages/discover')
def discover_github_package(request, body: GithubPackageDiscovery):
    from cab_platform.github_packages import discover

    principal(request, admin=True)
    return github_package_result(discover, body.url, body.major)


@api.post('/devops/github-packages')
def register_github_package(request, body: GithubPackageAdd):
    from cab_platform.github_packages import add_package, writes_allowed

    principal(request, admin=True)
    commands.require(writes_allowed(), 'github-package-qualification-active', 409)
    return {'repository': github_package_result(add_package, body.name, body.url, body.asset, body.member, body.major)}


@api.post('/devops/github-packages/{owner}/{repository}/metadata')
def edit_github_package(request, owner: str, repository: str, body: GithubPackageEdit):
    from cab_platform.github_packages import repository_key, update_metadata, writes_allowed

    principal(request, admin=True)
    commands.require(writes_allowed(), 'github-package-qualification-active', 409)
    key = github_package_result(repository_key, f'https://github.com/{owner}/{repository}')
    return github_package_result(update_metadata, key, body.name, body.asset, body.member,
                                 body.major, body.expected_revision)


@api.post('/devops/github-packages/{owner}/{repository}/refresh')
def refresh_github_package(request, owner: str, repository: str):
    from cab_platform.github_packages import queue_refresh, writes_allowed

    principal(request, admin=True)
    commands.require(writes_allowed(), 'github-package-qualification-active', 409)
    return github_package_result(queue_refresh, f'{owner}/{repository}'.lower())


@api.post('/devops/github-packages/{owner}/{repository}/operations')
def operate_github_package(request, owner: str, repository: str, body: GithubPackageOperation):
    from cab_platform.github_packages import queue_operation, writes_allowed

    principal(request, admin=True)
    commands.require(writes_allowed(), 'github-package-qualification-active', 409)
    return github_package_result(queue_operation, f'{owner}/{repository}'.lower(), body.action,
                                 body.request_id, body.confirmed, body.expected_digest)


class FlatpakRegistration(Schema):
    name: Annotated[str, Field(min_length=1, max_length=120)]
    application: Annotated[str, Field(min_length=1, max_length=255)]
    origin: Annotated[str, Field(min_length=1, max_length=63)] = 'flathub'


class FlatpakPackageEdit(Schema):
    name: Annotated[str, Field(min_length=1, max_length=120)]
    expected_revision: Annotated[int, Field(ge=0)]


class FlatpakPackageOperation(Schema):
    action: str
    request_id: str
    confirmed: StrictBool
    expected_local: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')] | None
    expected_remote: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')] | None


@api.get('/devops/flatpak-packages')
def list_flatpak_packages(request):
    from cab_platform.apt_packages import catalog, observe_flatpak
    from cab_platform.flatpak_packages import public_row
    from .models import FlatpakPackage

    actor = principal(request)
    admin = actor.role == 'admin'
    engine = observe_flatpak(catalog().data)
    writable = admin and engine['state'] == 'active' and not engine['busy']
    response = JsonResponse({'admin': admin, 'writable': writable, 'engine': engine, 'packages': [
        public_row(row, writable=writable) for row in FlatpakPackage.objects.order_by('application')
    ]})
    response['Cache-Control'] = 'no-store'
    return response


def flatpak_package_result(function, *args):
    from cab_platform.flatpak_packages import FlatpakPackageError
    from .models import FlatpakPackage

    try:
        return function(*args)
    except FlatpakPackage.DoesNotExist as error:
        raise commands.Refused('flatpak-package-not-found', 404) from error
    except FlatpakPackageError as error:
        raise commands.Refused(str(error), 409) from error


@api.post('/devops/flatpak-packages')
def register_flatpak_package(request, body: FlatpakRegistration):
    from cab_platform.flatpak_packages import register

    principal(request, admin=True)
    return flatpak_package_result(register, body.application, body.name, body.origin)


@api.post('/devops/flatpak-packages/{application}/metadata')
def edit_flatpak_package(request, application: str, body: FlatpakPackageEdit):
    from cab_platform.flatpak_packages import update_metadata

    principal(request, admin=True)
    return flatpak_package_result(update_metadata, application, body.name, body.expected_revision)


@api.post('/devops/flatpak-packages/{application}/refresh')
def refresh_flatpak_package(request, application: str):
    from cab_platform.flatpak_packages import queue_refresh

    principal(request, admin=True)
    return flatpak_package_result(queue_refresh, application)


@api.post('/devops/flatpak-packages/{application}/operations')
def operate_flatpak_package(request, application: str, body: FlatpakPackageOperation):
    from cab_platform.flatpak_packages import queue_operation

    principal(request, admin=True)
    return flatpak_package_result(queue_operation, application, body.action, body.request_id,
                                 body.confirmed, body.expected_local, body.expected_remote)


class FlatpakEnginePlan(Schema):
    action: str


class FlatpakRemotePlan(Schema):
    name: Annotated[str, Field(min_length=1, max_length=63)]
    descriptor: Annotated[str, Field(min_length=1, max_length=1024)]


class FlatpakConfirmation(Schema):
    request_id: Annotated[str, Field(pattern=r'^[A-Za-z0-9_-]{1,80}$')]
    confirmed: StrictBool
    digest: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]


class FlatpakEngineConfirmation(FlatpakConfirmation, FlatpakEnginePlan):
    pass


class FlatpakRemoteConfirmation(FlatpakConfirmation, FlatpakRemotePlan):
    pass


@api.post('/devops/flatpak-engine/plan')
def plan_flatpak_engine(request, body: FlatpakEnginePlan):
    from cab_platform.apt_packages import plan

    principal(request, admin=True)
    return flatpak_package_result(apt_result, plan, 'flatpak-engine', 'flatpak', body.action)


@api.post('/devops/flatpak-engine/operations')
def queue_flatpak_engine(request, body: FlatpakEngineConfirmation):
    from cab_platform.apt_packages import queue

    principal(request, admin=True)
    return flatpak_package_result(apt_result, queue, 'flatpak-engine', 'flatpak', body.action,
                                 body.request_id, body.confirmed, body.digest)


@api.post('/devops/flatpak-repositories/plan')
def plan_flatpak_repository(request, body: FlatpakRemotePlan):
    from cab_platform.apt_packages import plan

    principal(request, admin=True)
    return flatpak_package_result(apt_result, plan, 'flatpak-remote', body.name, 'add',
                                 {'descriptor': body.descriptor})


@api.post('/devops/flatpak-repositories/operations')
def queue_flatpak_repository(request, body: FlatpakRemoteConfirmation):
    from cab_platform.apt_packages import queue

    principal(request, admin=True)
    return flatpak_package_result(apt_result, queue, 'flatpak-remote', body.name, 'add',
                                 body.request_id, body.confirmed, body.digest,
                                 {'descriptor': body.descriptor})


class AptRegistration(Schema):
    variant: str | None = None
    name: str
    package: str
    linked: str = ''
    repositories: dict[str, str] = Field(default_factory=dict)


class AptPackageEdit(Schema):
    name: Annotated[str, Field(min_length=1, max_length=120)]
    linked: Annotated[str, Field(max_length=3400)] = ''
    repositories: dict[str, str] = Field(default_factory=dict, max_length=21)
    expected_revision: Annotated[int, Field(ge=0)]


class AptSourceInput(Schema):
    name: str
    uri: str
    suite: str
    components: str = ''
    architectures: str = ''
    key_url: str = ''
    fingerprint: str = ''


class AptInstanceInput(Schema):
    name: str = Field(min_length=1, max_length=63)
    server: str = Field(min_length=1, max_length=64)
    port: int = Field(strict=True, ge=1, le=65535)


class AptPlanInput(Schema):
    action: str
    source: AptSourceInput | None = None
    instance: AptInstanceInput | None = None

    def operation_values(self):
        if self.action == 'create-instance':
            commands.require(self.instance is not None and self.source is None, 'apt-instance-fields-required', 400)
            return self.instance.model_dump()
        commands.require(self.instance is None, 'apt-action-invalid', 400)
        return self.source.model_dump() if self.source else None


class AptOperationInput(AptPlanInput):
    request_id: str
    confirmed: StrictBool
    digest: str | None = None


def apt_result(function, *args):
    from cab_platform.apt_sources import AptError
    try:
        return function(*args)
    except AptError as error:
        raise commands.Refused(str(error), 409) from error
    except (OSError, ValueError) as error:
        raise commands.Refused('apt-observation-unavailable', 503) from error


@api.get('/devops/apt-packages')
def list_apt_packages(request):
    from cab_platform.apt_packages import public_catalog
    actor = principal(request)
    response = JsonResponse(apt_result(public_catalog, actor.role == 'admin'))
    response['Cache-Control'] = 'no-store'
    return response



class DatabaseInstanceSettings(Schema):
    server: str
    port: int = Field(strict=True, ge=1, le=65535)
    expected_server: str
    expected_port: int = Field(strict=True, ge=1, le=65535)


class DatabaseInstancePrivilege(Schema):
    database: str
    role: str
    privilege: str
    grant: StrictBool


class DatabaseInstanceRole(Schema):
    role: str
    identifier: str
    password: SecretStr | None = None


class DatabaseInstanceCreation(Schema):
    database: str = Field(min_length=1, max_length=63)
    identifier: str = Field(min_length=1, max_length=63)
    password: SecretStr
    privileges: list[str] = Field(default_factory=list, max_length=3)
    devops: StrictBool
    protect_deletion: StrictBool = False


class DatabaseInstanceTarget(Schema):
    database: str = Field(min_length=1, max_length=63)
    oid: int = Field(strict=True, gt=0, le=4294967295)


class DatabaseInstanceDevops(DatabaseInstanceTarget):
    enabled: StrictBool


class DatabaseInstanceOwnership(DatabaseInstanceTarget):
    owner: str = Field(min_length=1, max_length=63)
    expected_owner: str = Field(min_length=1, max_length=63)


class DatabaseInstanceDeletionProtection(DatabaseInstanceTarget):
    enabled: StrictBool


class DatabaseInstanceDeletion(DatabaseInstanceTarget):
    confirmed: StrictBool


def database_instance_result(function, *args):
    from cab_platform.database_instances import InstanceError

    try:
        payload = function(*args)
    except InstanceError as error:
        status = 404 if str(error).endswith('-not-found') else 409
        raise commands.Refused(str(error), status) from None
    response = JsonResponse(payload, safe=isinstance(payload, dict))
    response['Cache-Control'] = 'no-store'
    return response


@api.get('/devops/database-instances')
def list_database_instances(request):
    from cab_platform.database_instances import inventory

    principal(request)
    return database_instance_result(inventory)


@api.get('/devops/database-instances/defaults')
def database_instance_defaults(request):
    from cab_platform.database_instances import instance_defaults

    principal(request, admin=True)
    return database_instance_result(instance_defaults)


class DatabaseInstanceActivation(Schema):
    active: StrictBool


@api.post('/devops/database-instances/{major}/{cluster}/service')
def change_database_instance_service(request, major: str, cluster: str, body: DatabaseInstanceActivation):
    from cab_platform.database_instances import set_instance_active

    principal(request, admin=True)
    return database_instance_result(set_instance_active, major, cluster, bool(body.active))


@api.get('/devops/database-instances/{major}')
def instance_databases(request, major: str, cluster: str | None = None):
    from cab_platform.database_instances import database_list

    actor = principal(request)

    def project_instance():
        result = database_list(major, cluster)
        result['admin'] = actor.role == 'admin'
        if actor.role != 'admin':
            for database in result['databases']:
                database['users'] = []
        return result

    return database_instance_result(project_instance)


@api.post('/devops/database-instances/{major}/{cluster}/settings')
def change_database_instance_settings(request, major: str, cluster: str, body: DatabaseInstanceSettings):
    from cab_platform.database_instances import update

    principal(request, admin=True)
    return database_instance_result(update, major, cluster, body.server, body.port,
                                    body.expected_server, body.expected_port)


@api.post('/devops/database-instances/{major}/{cluster}/create')
def create_database_in_instance(request, major: str, cluster: str, body: DatabaseInstanceCreation):
    from cab_platform.database_instances import create_database

    principal(request, admin=True)
    return database_instance_result(create_database, major, cluster, body.database, body.identifier,
                                    body.password.get_secret_value(), body.privileges, body.devops,
                                    body.protect_deletion)


@api.post('/devops/database-instances/{major}/{cluster}/devops')
def change_database_instance_devops(request, major: str, cluster: str, body: DatabaseInstanceDevops):
    from cab_platform.database_instances import change_devops

    admin(request)
    return database_instance_result(change_devops, major, cluster, body.database, body.oid, body.enabled)


@api.post('/devops/database-instances/{major}/{cluster}/owner')
def change_database_instance_owner(request, major: str, cluster: str, body: DatabaseInstanceOwnership):
    from cab_platform.database_instances import change_database_owner

    admin(request)
    return database_instance_result(change_database_owner, major, cluster, body.database, body.oid,
                                    body.expected_owner, body.owner)


@api.post('/devops/database-instances/{major}/{cluster}/protection')
def change_database_instance_deletion_protection(request, major: str, cluster: str,
                                                 body: DatabaseInstanceDeletionProtection):
    from cab_platform.database_instances import change_deletion_protection

    admin(request)
    return database_instance_result(change_deletion_protection, major, cluster,
                                    body.database, body.oid, body.enabled)


@api.post('/devops/database-instances/{major}/{cluster}/delete')
def delete_database_from_instance(request, major: str, cluster: str, body: DatabaseInstanceDeletion):
    from cab_platform.database_instances import delete_database

    admin(request)
    commands.require(body.confirmed, 'database-instance-delete-confirmation-required', 400)
    return database_instance_result(delete_database, major, cluster, body.database, body.oid)


@api.get('/devops/database-instances/{major}/{cluster}/roles')
def get_database_instance_roles(request, major: str, cluster: str, database: str):
    from cab_platform.database_instances import database_roles

    principal(request, admin=True)
    return database_instance_result(database_roles, major, cluster, database)


@api.post('/devops/database-instances/{major}/{cluster}/privileges')
def change_database_instance_privilege(request, major: str, cluster: str, body: DatabaseInstancePrivilege):
    from cab_platform.database_instances import change_privilege

    principal(request, admin=True)
    return database_instance_result(change_privilege, major, cluster, body.database, body.role,
                                    body.privilege, body.grant)


@api.post('/devops/database-instances/{major}/{cluster}/role')
def change_database_instance_role(request, major: str, cluster: str, body: DatabaseInstanceRole):
    from cab_platform.database_instances import change_role

    principal(request, admin=True)
    return database_instance_result(change_role, major, cluster, body.role, body.identifier,
                                    body.password.get_secret_value() if body.password is not None else None)


@api.post('/devops/apt-packages/discover')
def discover_apt_package(request, body: AptRegistration):
    from cab_platform.apt_packages import creation_plan
    principal(request, admin=True)
    if body.variant is not None:
        from cab_platform.apt_packages import discover_postgres
        return apt_result(discover_postgres, body.name, body.variant, body.linked, body.repositories)
    return apt_result(creation_plan, body.name, body.package, body.linked, body.repositories)


@api.post('/devops/apt-packages')
def register_apt_package(request, body: AptRegistration):
    from cab_platform.apt_packages import register
    principal(request, admin=True)
    return apt_result(register, body.name, body.package, body.linked, body.repositories)


@api.post('/devops/apt-packages/{package}/metadata')
def edit_apt_package(request, package: str, body: AptPackageEdit):
    from cab_platform.apt_packages import update_metadata

    principal(request, admin=True)
    if package.endswith(('--debian', '--pgdg')) and package.startswith('postgresql-'):
        from cab_platform.apt_packages import update_postgres_metadata
        return apt_result(update_postgres_metadata, package, body.name, body.linked, body.repositories,
                          body.expected_revision)
    return apt_result(update_metadata, package, body.name, body.linked, body.repositories,
                      body.expected_revision)


@api.get('/devops/apt-repositories/{identifier}/packages')
def list_apt_repository_packages(request, identifier: str, query: str = '', page: int = 1):
    from cab_platform.apt_sources import repository_packages
    from cab_platform.apt_packages import public_catalog
    principal(request)
    commands.require(len(query) <= 160, 'apt-query-invalid', 400)
    repositories = apt_result(public_catalog, False)['repositories']
    commands.require(any(item['id'] == identifier for item in repositories), 'apt-source-not-found', 404)
    return apt_result(repository_packages, identifier, query, page)


@api.post('/devops/apt-actions/{kind}/{name}/plan')
def plan_apt_operation(request, kind: str, name: str, body: AptPlanInput):
    from cab_platform.apt_packages import plan
    principal(request, admin=True)
    commands.require(kind in {'package', 'source', 'postgresql'}, 'apt-action-invalid', 400)
    commands.require(body.action != 'create-instance' or kind == 'postgresql', 'apt-action-invalid', 400)
    return apt_result(plan, kind, name, body.action, body.operation_values())


@api.post('/devops/apt-actions/{kind}/{name}/operations')
def queue_apt_operation(request, kind: str, name: str, body: AptOperationInput):
    from cab_platform.apt_packages import queue
    principal(request, admin=True)
    commands.require(kind in {'package', 'source', 'postgresql'}, 'apt-action-invalid', 400)
    commands.require(body.action != 'create-instance' or kind == 'postgresql', 'apt-action-invalid', 400)
    return apt_result(queue, kind, name, body.action, body.request_id, body.confirmed, body.digest,
                      body.operation_values())


class DockerPlanInput(Schema):
    action: Literal['install', 'uninstall', 'configure']
    compose: StrictBool | None = None
    log_driver: str | None = Field(default=None, max_length=64)
    insecure_registries: list[str] | None = Field(default=None, max_length=64)

    def options(self):
        return self.model_dump(include={'compose', 'log_driver', 'insecure_registries'}, exclude_none=True)


class DockerOperationInput(DockerPlanInput):
    request_id: Annotated[str, Field(pattern=r'^[A-Za-z0-9_-]{1,60}$')]
    confirmed: StrictBool
    digest: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]


@api.get('/devops/docker')
def docker_engine_observation(request):
    from cab_platform.docker_engine import observation

    actor = principal(request)
    return apt_result(observation, actor.role == 'admin')


@api.post('/devops/docker/plan')
def docker_engine_plan(request, body: DockerPlanInput):
    from cab_platform.apt_packages import plan
    from cab_platform.github_packages import writes_allowed

    principal(request, admin=True)
    commands.require(writes_allowed(), 'github-package-qualification-active', 409)
    return apt_result(plan, 'docker-engine', 'docker', body.action, body.options())


@api.post('/devops/docker/operations')
def queue_docker_engine_operation(request, body: DockerOperationInput):
    from cab_platform.apt_packages import queue
    from cab_platform.github_packages import writes_allowed

    principal(request, admin=True)
    commands.require(writes_allowed(), 'github-package-qualification-active', 409)
    return apt_result(queue, 'docker-engine', 'docker', body.action, body.request_id,
                      body.confirmed, body.digest, body.options())


class CatalogUpdateConfirmation(Schema):
    request_id: Annotated[str, Field(pattern=r'^[A-Za-z0-9_-]{1,60}$')]
    digest: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]


def package_catalog_rows(engine, *, lock=False):
    from .models import FlatpakPackage, GithubPackage

    if engine == 'github':
        rows = GithubPackage.objects.exclude(data=None).order_by('repository')
    else:
        rows = FlatpakPackage.objects.order_by('application')
    return rows.select_for_update() if lock else rows


def package_update_details(engine, rows):
    from cab_platform import flatpak_packages, github_packages

    if engine == 'flatpak':
        from cab_platform.apt_packages import catalog, flatpak_busy
        if flatpak_packages.engine_state()[0] != 'active' or flatpak_busy(catalog().data):
            return []
    details = []
    for row in rows:
        view = (github_packages.public_row(row) if engine == 'github'
                else flatpak_packages.public_row(row))
        local, remote = view['local'], view['remote']
        if not local or not remote or view['error']:
            continue
        if engine == 'github':
            if not view['outdated']:
                continue
            observed = {'local': local['version'], 'target': remote['version'], 'asset': remote['sha256']}
        else:
            local_commit, remote_commit = local['commit'], remote['commit']
            if local['origin'] != view['origin'] or local_commit == remote_commit:
                continue
            observed = {'local': local.get('version') or local_commit, 'target': remote.get('version') or remote_commit,
                        'local_commit': local_commit, 'target_commit': remote_commit}
        details.append({'id': row.pk, 'name': view['name'], 'revision': view['metadata_revision'], **observed})
    return details


@api.get('/devops/package-updates')
def package_updates(request):
    from cab_platform.apt_packages import public_catalog
    from cab_platform.service import PACKAGE_ENGINES, package_catalog_state, package_refresh_view

    actor = principal(request)
    counts = {'apt': sum(row['outdated'] for row in apt_result(public_catalog, False)['packages'])}
    for engine in ('github', 'flatpak'):
        counts[engine] = len(package_update_details(engine, package_catalog_rows(engine)))
    response = JsonResponse({'admin': actor.role == 'admin', 'counts': counts,
                             'refresh': {engine: package_refresh_view(package_catalog_state(engine))
                                         for engine in PACKAGE_ENGINES}})
    response['Cache-Control'] = 'no-store'
    return response


def check_package_engine(engine):
    from cab_platform.github_packages import writes_allowed
    from cab_platform.service import PACKAGE_ENGINES

    commands.require(engine in PACKAGE_ENGINES, 'package-engine-invalid', 404)
    if engine == 'github':
        commands.require(writes_allowed(), 'github-package-qualification-active', 409)
    if engine == 'flatpak':
        from cab_platform.flatpak_packages import require_application_access
        flatpak_package_result(require_application_access)


@api.post('/devops/package-updates/{engine}/refresh')
@transaction.atomic
def refresh_package_catalog(request, engine: str):
    from cab_platform.service import package_catalog_state, package_refresh_view
    from django.utils import timezone

    principal(request, admin=True)
    check_package_engine(engine)
    row = package_catalog_state(engine, lock=True)
    data = row.inventory or {}
    if not data.get('requested'):
        row.inventory = {**data, 'requested': timezone.now().isoformat()}
        row.save(update_fields=['inventory'])
    return package_refresh_view(row)


def package_update_plan(engine, *, lock=False):
    from cab_platform.apt_packages import catalog, catalog_update_plan, hash_data

    if engine == 'apt':
        data = catalog(lock=lock).data
        commands.require(not data.get('error'), 'apt-observation-unavailable', 409)
        plan = apt_result(catalog_update_plan, data)
        return {'digest': hash_data(plan), 'updates': plan['updates'], 'changes': plan['changes']}
    updates = package_update_details(engine, package_catalog_rows(engine, lock=lock))
    return {'digest': hash_data(updates), 'updates': updates, 'changes': []}


@api.get('/devops/package-updates/{engine}/plan')
@transaction.atomic
def plan_package_catalog_update(request, engine: str):
    principal(request, admin=True)
    check_package_engine(engine)
    response = JsonResponse(package_update_plan(engine))
    response['Cache-Control'] = 'no-store'
    return response


def catalog_update_receipts(engine, identifier, packages):
    from cab_platform.apt_packages import catalog, public_receipt

    if engine == 'apt':
        receipts = {item['id']: public_receipt(item) for item in catalog().data.get('operations', [])}
        receipt = receipts[identifier]
        return [{'id': package, 'state': receipt['state'], 'error': receipt['error']} for package in packages]
    receipts = {row.pk: next((op for op in row.data.get('operations', []) if op['id'] == identifier), None)
                for row in package_catalog_rows(engine).filter(pk__in=packages)}
    return [{'id': package, 'state': receipt['state'] if receipt else 'unknown',
             'error': receipt.get('error') if receipt else 'package-receipt-unavailable'}
            for package in packages for receipt in [receipts.get(package)]]


@api.post('/devops/package-updates/{engine}/operations')
@transaction.atomic
def queue_package_catalog_update(request, engine: str, body: CatalogUpdateConfirmation):
    from cab_platform import apt_packages, flatpak_packages, github_packages
    from cab_platform.service import package_catalog_state

    principal(request, admin=True)
    check_package_engine(engine)
    row = package_catalog_state(engine, lock=True)
    data = row.inventory or {}
    batches = data.setdefault('batches', {})
    identifier = 'catalog-' + body.request_id
    previous = batches.get(identifier)
    if previous:
        commands.require(previous['digest'] == body.digest, 'package-update-request-conflict', 409)
        return {'id': identifier, 'results': catalog_update_receipts(engine, identifier, previous['packages'])}
    plan = package_update_plan(engine, lock=True)
    commands.require(plan['digest'] == body.digest and plan['updates'], 'package-update-plan-changed', 409)
    packages = [item['id'] for item in plan['updates']]
    if engine == 'apt':
        apt_result(apt_packages.queue, 'catalog', 'all', 'update', identifier, True, body.digest,
                   {'packages': packages})
    else:
        for item in plan['updates']:
            if engine == 'github':
                github_package_result(github_packages.queue_operation, item['id'], 'update', identifier,
                                      True, item['asset'])
            else:
                flatpak_package_result(flatpak_packages.queue_operation, item['id'], 'update', identifier,
                                       True, item['local_commit'], item['target_commit'])
    batches[identifier] = {'digest': body.digest, 'packages': packages}
    row.inventory = data
    row.save(update_fields=['inventory'])
    return {'id': identifier, 'results': catalog_update_receipts(engine, identifier, packages)}


@api.get('/devops/package-updates/{engine}/operations/{identifier}')
def package_catalog_update_status(request, engine: str, identifier: str):
    from cab_platform.service import PACKAGE_ENGINES, package_catalog_state

    principal(request, admin=True)
    commands.require(engine in PACKAGE_ENGINES, 'package-engine-invalid', 404)
    row = package_catalog_state(engine)
    batch = (row.inventory or {}).get('batches', {}).get(identifier) if row else None
    commands.require(batch is not None, 'package-update-receipt-not-found', 404)
    response = JsonResponse({'id': identifier,
                             'results': catalog_update_receipts(engine, identifier, batch['packages'])})
    response['Cache-Control'] = 'no-store'
    return response


@api.get('/projects/{project_id}/templates')
def project_local_templates(request, project_id: str):
    from .models import ProjectTemplateProjection

    _, project = devops_project_for_request(request, project_id)
    row = ProjectTemplateProjection.objects.filter(project=project).first()
    response = JsonResponse({'models': row.data if row else {}})
    response['Cache-Control'] = 'no-store'
    return response


class ProjectLocalTemplateEdit(Schema):
    sha256: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')] | None
    content: str


class ProjectLocalTemplateSync(Schema):
    sha256: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')] | None
    enabled: StrictBool
    model_sha256: Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')] | None = None
    confirmed: StrictBool = False


@api.get('/projects/{project_id}/templates/{name}')
def project_local_template(request, project_id: str, name: str):
    from cab_platform.project_template_sync import generic_names, template_document

    actor, project = devops_project_for_request(request, project_id)
    filename = generic_names().get(name)
    commands.require(filename is not None, 'template-not-found', 404)
    return project_template_document_response(template_document, project, filename,
                                              editable=actor.role == 'admin')


def project_template_document_response(operation, *args, **kwargs):
    try:
        document = operation(*args, **kwargs)
    except Project.DoesNotExist as error:
        raise commands.Refused('project-creation-needs-reconciliation', 409) from error
    except (OSError, ValueError, TimeoutExpired, DatabaseError) as error:
        raise commands.Refused('template-unavailable', 503) from error
    response = JsonResponse(document, json_dumps_params={'ensure_ascii': False})
    response['Cache-Control'] = 'no-store'
    return response


@api.post('/projects/{project_id}/templates/{name}', openapi_extra={
    'requestBody': {
        'required': True,
        'content': {'application/json': {'schema': ProjectLocalTemplateEdit.model_json_schema()}},
    },
})
def edit_project_local_template(request, project_id: str, name: str):
    from cab_platform.devops_template import project_document_limit
    from cab_platform.project_template_sync import generic_names, save_project_template

    _, project = devops_project_for_request(request, project_id, admin=True)
    filename = generic_names().get(name)
    if filename == 'TECHNICAL.md':
        # Les échappements JSON peuvent employer six octets par octet de Markdown.
        limit = 6 * project_document_limit(filename) + 1024
        payload = request.read(limit + 1)
        commands.require(len(payload) <= limit, 'template-content-invalid', 400)
    else:
        payload = request.body
    try:
        body = ProjectLocalTemplateEdit.model_validate(json.loads(payload))
    except SchemaValidationError as error:
        raise NinjaValidationError(error.errors(include_url=False, include_context=False,
                                                include_input=False)) from error
    except (ValueError, RecursionError) as error:
        raise commands.Refused('template-content-invalid', 400) from error
    return project_template_document_response(save_project_template, project.pk, filename,
                                              body.sha256, body.content)


@api.post('/projects/{project_id}/templates/{name}/synchronization')
def synchronize_project_local_template(request, project_id: str, name: str, body: ProjectLocalTemplateSync):
    from cab_platform.project_template_sync import generic_names, set_project_template_sync

    _, project = devops_project_for_request(request, project_id, admin=True)
    return project_template_document_response(set_project_template_sync, project.pk, generic_names().get(name),
                                              body.sha256, body.enabled, body.model_sha256, body.confirmed)


@api.get('/projects/{project_id}/devops')
def project_devops(request, project_id: str):
    from cab_platform.devops_template import project_devops_info

    actor, project = devops_project_for_request(request, project_id)
    try:
        report = project_devops_info(project)
    except (OSError, ValueError, RuntimeError) as error:
        raise commands.Refused('devops-project-document-unavailable', 503) from error
    response = JsonResponse({**report, 'can_regenerate': actor.role == 'admin'})
    response['Cache-Control'] = 'no-store'
    return response


@api.post('/projects/{project_id}/devops/regenerate')
def regenerate_project_devops(request, project_id: str, body: ProjectDevopsRegeneration):
    from cab_platform.project_template_sync import regenerate_project_devops

    _, project = devops_project_for_request(request, project_id, admin=True)
    try:
        report = regenerate_project_devops(project.pk, body.sha256)
    except (OSError, ValueError, RuntimeError, DatabaseError) as error:
        raise commands.Refused('devops-project-document-unavailable', 503) from error
    response = JsonResponse({**report, 'can_regenerate': True})
    response['Cache-Control'] = 'no-store'
    return response


@api.get('/projects/{project_id}/configuration')
def project_configuration_read(request,project_id:str):
    principal(request,admin=True)
    from cab_platform.project_configuration_edit import verify
    response=JsonResponse(verify(project_id))
    response['Cache-Control']='no-store'
    return response

@api.post('/projects/{project_id}/configuration')
def project_configuration_save(request,project_id:str,body:ProjectConfigurationEdit):
    principal(request,admin=True)
    from cab_platform.project_configuration_edit import edit
    return edit(project_id,body.fields,body.revision,body.project_path)

@api.post('/projects/{project_id}/deletion/preview')
def project_deletion_preview(request,project_id:str,body:ProjectDeletionPreview):
    actor=principal(request,admin=True)
    from cab_platform.project_deletion import preview
    return preview(actor,project_id,body.delete_files)

@api.post('/projects/{project_id}/deletion')
def project_delete(request,project_id:str,body:ProjectDeletionConfirmation):
    actor=principal(request,admin=True)
    from cab_platform.project_deletion import delete
    return delete(actor,project_id,purge_cab=body.purge_cab,delete_files=body.delete_files,
                  confirm=body.confirm,expected_digest=body.deletion_digest)

@api.post('/projects/{project_id}/version-policy')
def project_version_policy(request,project_id:str,body:VersionPolicyEdit):
    principal(request,admin=True)
    from cab_platform.version_policy_migration import apply, preview
    if body.preview_id is None:
        return preview(project_id,body.policy,body.side,revision=body.revision)
    return apply(project_id,body.policy,body.side,body.preview_id,revision=body.revision)

@api.get('/projects/{project_id}/change-stage-metrics')
def project_change_stage_metrics(request,project_id:str,change_id:str|None=None,run_id:str|None=None,offset:int=0):
    actor=principal(request)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    if actor.role!='admin':commands.scope(actor,project)
    from .models import Change
    changes=Change.objects.filter(project=project)
    if run_id is not None:
        from .models import Run
        from cab_platform.change_stage_metrics import summarize
        run=Run.objects.filter(project=project,run_id=run_id).select_related('change_record').first()
        commands.require(run is not None,'run-not-found',404)
        if run.change_record is None:return {'run_id':run_id,'stages':[],'cycles':[],'duration_seconds':None,'complete_cycle_duration_seconds':None,'cycle_summary':run.cycle_summary}
        return {'identifier':run.change,'run_id':run_id,**summarize(run.change_record,run),'cycle_summary':run.cycle_summary}
    if change_id is not None:
        from cab_platform.change_stage_metrics import summarize
        change=changes.filter(pk=change_id).first()
        commands.require(change is not None,'change-not-found',404)
        return {'identifier':change.identifier,**summarize(change)}
    commands.require(0<=offset<=100000,'change-metrics-offset-invalid',400)
    items=list(changes.order_by('identifier','pk').values('id','identifier')[offset:offset+51])
    return {'changes':items[:50],'has_more':len(items)>50}

@api.get('/projects/{project_id}/changes')
def project_changes(request,project_id:str):
    from .models import Change

    actor=principal(request)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    rows=Change.objects.filter(project=project).exclude(catalogue=[]).values('id','identifier','catalogue')
    return {'changes':list(rows)}


class ChangePinInput(Schema):
    source: str
    pinned: bool


@api.post('/projects/{project_id}/changes/{change_id}/pin')
def update_change_pin(request, project_id: str, change_id: str, body: ChangePinInput):
    from cab_platform.session_pins import set_change_pin

    return set_change_pin(principal(request), project_id, change_id, body.source, body.pinned)


@api.post('/projects/{project_id}/changes/{change_id}/refresh')
def refresh_project_change(request,project_id:str,change_id:str):
    from cab_platform.change_catalogue import refresh
    from .models import Change

    actor=principal(request)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    change=Change.objects.filter(project=project,pk=change_id).first()
    commands.require(change is not None,'change-not-found',404)
    refresh(project.pk,identifier=change.identifier)
    return {'refreshed':True}

@api.get('/projects/{project_id}/changes/{change_id}')
def project_change_detail(request,project_id:str,change_id:str,source:str|None=None):
    from .models import Change, Run, StatisticsDocument
    from cab_platform.change_stage_metrics import LABELS

    actor=principal(request)
    project=Project.objects.filter(pk=project_id).first()
    commands.require(project is not None,'project-not-authorized',403)
    commands.scope(actor,project)
    changes=Change.objects.filter(project=project).exclude(catalogue=[])
    change=changes.filter(identifier=change_id).first() or changes.filter(pk=change_id).first()
    commands.require(change is not None,'change-not-found',404)
    ordered=sorted(change.catalogue,key=lambda row:(not row['archived'],row.get('archived_at') or '',row['source']),reverse=True)
    selected=next((row for row in ordered if source is None or row['source']==source),None)
    commands.require(selected is not None,'change-source-not-found',404)
    hashes=change.catalogue_hashes.get(selected['source'],{})
    task_hash=hashes.get('tasks.md')
    tasks=change.task_records.filter(active=True,source_sha256=task_hash).values('label','completed','position','source_line') if task_hash else []
    stages=[
        {**stage,'label':LABELS.get(stage['key'],stage['key'])}
        for stage in change.stages.order_by('pk').values('key','iteration_count','duration_seconds','updated_at')
    ]
    report=StatisticsDocument.objects.filter(source__change=change,source__path=selected['source'],source__present=True).first()
    statistics=None
    if report is not None:
        statistics={
            'status':report.status,'sha256':report.sha256,'imported_at':report.imported_at,
            'manual_override':report.manual_override,
            'metrics':list(report.metrics.order_by('key').values('key','state','value','unit')),
        }
    run_ids=Run.objects.filter(project=project,change_record=change).order_by('-updated','run_id').values_list('run_id',flat=True)
    return {
        'id':change.pk,'identifier':change.identifier,'selected':selected,'sources':ordered,
        'hashes':hashes,'tasks':list(tasks),'stages':stages,'statistics':statistics,'run_ids':list(run_ids),
    }


@api.post('/projects/{project_id}/forges/authenticate')
def forge_authenticate(request,project_id:str):
    actor=principal(request)
    project=Project.objects.get(pk=project_id)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.forge_auth import enqueue
    enqueue(project.pk)
    return {'queued':True}

@api.post('/projects/{project_id}/forges/repositories/refresh')
def refresh_forge_repositories(request,project_id:str):
    actor=principal(request)
    project=Project.objects.get(pk=project_id)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.forge_repository import enqueue
    enqueue(project.pk)
    return {'queued':True}

@api.post('/projects/{project_id}/forges/{forge}/authenticate-stream')
def stream_forge_authentication(request,project_id:str,forge:str):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.forge_repository import FORGES
    forge=forge.upper()
    commands.require(forge in FORGES,'forge-refresh-invalid',400)
    import asyncio
    import threading
    from django.db import close_old_connections
    from cab_platform.forge_auth import refresh_one
    async def events():
        loop=asyncio.get_running_loop()
        queue=asyncio.Queue()
        def send(event):
            try:loop.call_soon_threadsafe(queue.put_nowait,event)
            except RuntimeError:pass
        def work():
            def report(message):send({'type':'output','text':message})
            try:
                state=refresh_one(project.pk,forge,managed=False,report=report)
                report('Authentification réussie.\n' if state is True else 'Authentification échouée.\n' if state is False else 'Authentification non vérifiée.\n')
                send({'type':'result','result':{'state':state}})
            except Exception:
                report('La vérification a échoué avant sa conclusion.\n')
                send({'type':'error','error':'forge-auth-diagnostic-failed'})
            finally:
                close_old_connections()
                send({'type':'end'})
        threading.Thread(target=work,daemon=True,name='cab-forge-auth-stream').start()
        while True:
            event=await queue.get()
            yield (json.dumps(event,ensure_ascii=False)+'\n').encode('utf-8')
            if event['type']=='end':break
    response=StreamingHttpResponse(events(),content_type='application/x-ndjson; charset=utf-8')
    response['Cache-Control']='no-store'
    response['X-Accel-Buffering']='no'
    return response

class ForgePushInput(Schema):
    nonce:str

class ForgeSyncInput(Schema):
    source:Literal['local','remote']='local'
    visibility:Literal['private','public']='private'

class ForgeReconcileInput(Schema):
    confirmation:str|None=None

@api.post('/projects/{project_id}/forges/{forge}/push-prepare')
def prepare_forge_push(request,project_id:str,forge:str):
    actor=principal(request,admin=True)
    from cab_platform.forge_push import prepare
    return prepare(project_id,forge.upper(),actor.pk)

@api.post('/projects/{project_id}/forges/{forge}/push')
def execute_forge_push(request,project_id:str,forge:str,body:ForgePushInput):
    actor=principal(request,admin=True)
    from cab_platform.forge_push import execute
    return execute(project_id,forge.upper(),actor.pk,body.nonce)

@api.post('/projects/{project_id}/forges/{forge}/sync-prepare')
def prepare_forge_sync(request,project_id:str,forge:str,body:ForgeSyncInput):
    actor=principal(request,admin=True)
    from cab_platform.forge_sync import prepare
    return prepare(project_id,forge.upper(),actor.pk,source=body.source,visibility=body.visibility)

@api.post('/projects/{project_id}/forges/{forge}/sync')
def execute_forge_sync(request,project_id:str,forge:str,body:ForgePushInput):
    actor=principal(request,admin=True)
    from cab_platform.forge_sync import execute
    return execute(project_id,forge.upper(),actor.pk,body.nonce)

@api.post('/projects/{project_id}/forges/{forge}/reconcile')
def reconcile_forge_operation(request,project_id:str,forge:str,body:ForgeReconcileInput):
    actor=principal(request,admin=True)
    from cab_platform.forge_repository import FORGES
    from cab_platform.forge_sync import reconcile
    forge=forge.upper()
    commands.require(forge in FORGES,'forge-refresh-invalid',400)
    result=reconcile(project_id,forge,actor.pk,body.confirmation)
    return result if result['reconciled'] else api.create_response(request,result,status=409)

@api.post('/projects/{project_id}/forges/{forge}/refresh')
def refresh_one_forge(request,project_id:str,forge:str,automatic:bool=False):
    actor=principal(request)
    try:project=Project.objects.get(pk=project_id)
    except Project.DoesNotExist:return api.create_response(request,{'error':'project-not-authorized'},status=403)
    if actor.role!='admin':commands.scope(actor,project)
    from cab_platform.forge_repository import FORGES,refresh_one
    forge=forge.upper()
    commands.require(forge in FORGES,'forge-refresh-invalid',400)
    if automatic:
        return {'available':bool(refresh_one(project.pk,forge,wait=True,managed=False,automatic=True))}
    diagnostics=[]
    available=bool(refresh_one(project.pk,forge,wait=True,managed=False,automatic=False,report=diagnostics.append))
    return {'available':True} if available else {'available':False,'diagnostics':''.join(diagnostics)}

def forge_editor_revision(project, forge, env_digest, token):
    from cab_platform.paths import secret
    import hmac

    epoch = (project.configuration or {}).get('forge_activation_epochs', {}).get(forge, '')
    return hmac.new(secret('django-secret').encode(), '\0'.join((env_digest, token or '', epoch)).encode(),
                    hashlib.sha256).hexdigest()


@api.get('/projects/{project_id}/forges/{forge}')
def forge_read(request, project_id: str, forge: str):
    principal(request, admin=True)
    from cab_platform.forge_settings import file_operation, token_read, validate_forge
    from cab_platform.forge_repository import configured
    from cab_platform.project_metadata import read_metadata

    validate_forge(forge)
    with transaction.atomic():
        project = Project.objects.select_for_update().get(pk=project_id)
        values = read_metadata(project.root, include_inactive_forges=True)['values']
        env = file_operation(project, {'op': 'env-read'})
        token = token_read(project, forge)
        prefix = f'REMOTE_{forge}_'
        response = JsonResponse({'fields': {key: value for key, value in values.items()
                                           if key.startswith(prefix) and key != prefix+'ENABLED'},
                                 'token': token or '', 'enabled': configured(project, values, forge),
                                 'revision': forge_editor_revision(project, forge, env['digest'], token)})
    response['Cache-Control'] = 'no-store'
    return response


@api.post('/projects/{project_id}/forges/{forge}')
def forge_save(request, project_id: str, forge: str, body: ForgeEdit):
    principal(request, admin=True)
    from cab_platform.forge_auth import inputs, observe
    from cab_platform.forge_repository import configured, missing_configuration
    from cab_platform.forge_settings import crypt, edit_values, file_operation, token_read, validate_forge, synchronize_tokens
    from cab_platform.project_metadata import SUFFIXES, public_value, read_metadata, synchronize
    import hmac
    import secrets

    validate_forge(forge)
    prefix = f'REMOTE_{forge}_'
    flag = prefix + 'ENABLED'
    allowed = {prefix + suffix for suffix in SUFFIXES if suffix != 'ENABLED'}
    commands.require(set(body.fields) <= allowed and all(not value or public_value(key, value)
                     for key, value in body.fields.items()), 'forge-values-invalid', 400)
    commands.require(body.token is None or len(body.token.encode()) <= 16384
                     and not any(char in body.token for char in '\r\n\0'), 'forge-token-invalid', 400)
    with transaction.atomic():
        project = Project.objects.select_for_update().get(pk=project_id)
        env = file_operation(project, {'op': 'env-read'})
        current_token = token_read(project, forge)
        expected = forge_editor_revision(project, forge, env['digest'], current_token)
        commands.require(hmac.compare_digest(expected, body.revision), 'forge-file-changed', 409)
        previous = read_metadata(project.root, include_inactive_forges=True)['values']
        values = {**previous, **body.fields}
        enabled = body.enabled
        activation_refused = False
        if enabled is True:
            token = current_token if body.token is None else body.token
            if missing_configuration(project, values, forge, token_present=bool(token and token.strip())):
                enabled = False
            elif previous.get(flag) != '1' or not configured(project, previous, forge) or body.token is not None or any(
                values.get(prefix + suffix) != previous.get(prefix + suffix)
                for suffix in ('BASE_URL', 'OWNER', 'REPOSITORY', 'BRANCH')
            ):
                encrypted = crypt(project, forge, token.encode()).decode()
                enabled = observe(project, forge, values[prefix+'BASE_URL'], values[prefix+'OWNER'],
                                  encrypted, values[prefix+'REPOSITORY'], activation=True) is True
            activation_refused = not enabled
        edit_values(project, forge, body.fields, body.token, env['digest'], enabled=enabled)
        try:
            if enabled is not False:
                synchronize_tokens(project, (forge,))
            configuration = dict(project.configuration or {})
            if enabled is not None and previous.get(flag) != ('1' if enabled else '0'):
                epochs = dict(configuration.get('forge_activation_epochs') or {})
                epochs[forge] = secrets.token_hex(16)
                configuration['forge_activation_epochs'] = epochs
            if enabled is True:
                auth = dict(configuration.get('forge_auth') or {})
                auth[forge] = {'signature': inputs(project, values, forge)[3], 'state': True}
                configuration['forge_auth'] = auth
            if configuration != project.configuration:
                project.configuration = configuration
                project.save(update_fields=['configuration'])
            snapshot = synchronize(project.pk, include_git=False)
        except commands.Refused:
            raise commands.Refused('forge-file-outcome-uncertain',409) from None
    return {'saved': True, 'enabled': snapshot['forge_activation'][forge], 'activation_refused': activation_refused}


@api.post('/projects')
def new_project(request,body:NewProject):
    actor=principal(request,admin=True)
    from cab_platform.projects import create_project,project_data
    project,created=create_project(actor,body.name,body.folder,body.request_id,body.project_path)
    return {**project_data(project),'created':created}

@api.get('/sessions')
def sessions(request,project_id:str):
    actor=principal(request);p=Project.objects.get(pk=project_id)
    if actor.role!='admin':commands.scope(actor,p)
    return {'sessions':[run_data(r) for r in Run.objects.filter(project=p,session_archive__isnull=True).order_by('-updated')[:500]]}

@api.get('/closures')
def closure_evaluations(request,project_id:str):
    actor=principal(request);p=Project.objects.get(pk=project_id);commands.scope(actor,p)
    from .run_lifecycle import evaluate
    return {'evaluations':[evaluate(r) for r in Run.objects.filter(project=p).order_by('-updated')[:500]]}

@api.get('/session-archives')
def session_archives(request,project_id:str='',page:int=1,page_size:int=10,search:str=''):
    from cab_platform.archive_listing import archive_page
    rows,pagination=archive_page(principal(request),project_id,page,page_size,search)
    rows=rows.select_related('run__sessionprojection')
    return {'sessions':[{**run_data(row.run),
                         'cycle_totals':getattr(getattr(row.run,'sessionprojection',None),'cycle_totals',{}),
                         'archived_at':row.created.isoformat(),'archive_request_id':row.request_id}
                        for row in rows],**pagination}

class SessionPinInput(Schema):
    pinned: bool


@api.post('/projects/{project_id}/runs/{run_id}/pin')
def update_session_pin(request, project_id: str, run_id: str, body: SessionPinInput):
    from cab_platform.session_pins import set_pin
    return set_pin(principal(request), project_id, run_id, body.pinned)


@api.get('/session-pins')
def session_pins(request, project_id: str = '', page: int = 1, page_size: int = 10, search: str = ''):
    from cab_platform.session_pins import pinned_page
    rows, pagination = pinned_page(principal(request), project_id, page, page_size, search)
    result = []
    for run in rows:
        archive = getattr(run, 'session_archive', None)
        projection = getattr(run, 'sessionprojection', None)
        result.append({
            **run_data(run),
            'archived': archive is not None,
            'archived_at': archive.created.isoformat() if archive else None,
            'cycle_totals': projection.cycle_totals if projection else {},
        })
    return {'sessions': result, **pagination}


class SessionTerminalInput(Schema):
    action: Literal['open', 'poll', 'write', 'close']
    terminal_id: str | None = Field(default=None, max_length=64)
    offset: int = Field(default=0, ge=0, lt=2**53)
    text: str = Field(default='', max_length=4096)


@api.post('/projects/{project_id}/runs/{run_id}/terminal')
def session_terminal(request, project_id: str, run_id: str, body: SessionTerminalInput):
    actor = principal(request, admin=True)
    session_key = request.session.session_key
    commands.require(actor.agent == 'web' and bool(session_key), 'session-terminal-web-admin-required', 403)
    run = commands.run_scope(actor, run_id, project_id, owner=False)
    from cab_platform.session_terminal import access
    response = JsonResponse(access(run, actor.pk, session_key, **body.model_dump()))
    response['Cache-Control'] = 'private, no-store'
    return response


@api.get('/run')
def run_status(request,project_id:str,run_id:str):
    actor=principal(request);r=commands.run_scope(actor,run_id,project_id,owner=False)
    from .monitor import details
    return {**run_data(r),'cycle_summary':r.cycle_summary,'monitor':details(r),'mandate':r.mandate,'catalog_actions':r.configuration.get('catalog_actions',[]),'review':r.review,'operations':[operation_data(o) for o in r.operation_set.order_by('pk')[:200]],'exceptions':list(Event.objects.filter(run=r,kind__startswith='exception-').values('id','kind','data','created'))}

@api.get('/operation')
def operation_status(request,project_id:str,run_id:str,request_id:str):
    actor=principal(request);r=commands.run_scope(actor,run_id,project_id,owner=False)
    return operation_data(Operation.objects.get(run=r,request_id=request_id))

@api.get('/connectors/policy')
def connector_policy(request,connector_id:str='',version:str=''):
    actor=principal(request)
    from cab_platform.paths import config
    from cab_platform.worker_stop import policy
    blocked=Operation.objects.filter(run__actor=actor).exclude(state__in=commands.TERMINAL).exists() or Lease.objects.filter(run__actor=actor,state='HELD').exists() or Maintenance.objects.filter(state__in=['PREPARED','INSTALLING']).exists() or SystemUpdate.objects.filter(actor=actor,state='UNKNOWN').exists()
    native={'mode':'fallback','reason':'native-control-not-registered'}
    peer=getattr(request,'cab_peer',None)
    rows=McpConnector.objects.filter(actor=actor)
    row=rows.filter(pk=connector_id).first() if connector_id else next((r for r in rows if peer and r.process==identity(peer['pid'])),None)
    if row:
        from .native_control import gate
        target=version or __version__
        native={'mode':'wait-native','reason':'native-control-effects-protected'} if blocked else gate(actor,row,target)
        if native['mode']=='fallback' and row.loaded_version==target and row.catalog_version!=target and row.state=='CATALOG_PENDING' and alive(row.worker):
            native={'mode':'wait-native','reason':'catalog-refresh-required'}
    return {'mcp_reload':policy(config().get('mcp_reload')),'stop_allowed':not blocked and native['mode']=='fallback','native_control':native}

@api.get('/finalization')
def finalization_status(request,project_id:str,run_id:str):
    actor=principal(request);run=commands.run_scope(actor,run_id,project_id,owner=False)
    from .models import FinalizationPlan
    from .run_finalization import view
    from .run_closure import TED_PROBE_RECEIPT
    if run.state == 'CLOSED' and run.review.get('closure', {}).get('kind') == TED_PROBE_RECEIPT:
        from .run_lifecycle import terminal_proof
        return {'phase': 'CLOSED', 'missing': [], 'next_actions': [],
                'receipt': terminal_proof(run)['receipt'], 'policy': None, 'evidence': []}
    plan=FinalizationPlan.objects.filter(run=run).first()
    if plan is None:
        from cab_platform.finalization_contract import next_actions
        missing=['finalization-contract-required']
        actions=next_actions(missing,{})
        if run.operation_set.exists() or run.review or run.mandate.get('native_frozen_at') or run.mandate.get('legacy_snapshot_id'):
            actions[0]['blocked_by']=['finalization-adoption-not-safe']
        return {'phase':'LEGACY','missing':missing,'policy':None,'evidence':[],'next_actions':actions}
    return {**view(run,plan),'policy':plan.policy,'evidence':list(run.finalization_evidence.order_by('pk').values('id','source','evidence_id','digest','payload','created')[:200])}

@api.get('/handoff')
def handoff(request,project_id:str,run_id:str,after:int=0):
    actor=principal(request);r=commands.run_scope(actor,run_id,project_id,owner=False)
    commands.require(actor.role=='admin' or actor.pk==r.mandate.get('orchestrator_id') or r.mode=='direct' and r.actor_id==actor.pk,'handoff-authority-required',403)
    rows=list(Event.objects.filter(run=r,id__gt=max(0,after),kind__in=['exception-requested','review-requested','run-closed','run-cancelled-before-start']).order_by('id').values('id','kind','data')[:100])
    return {'run_id':r.run_id,'state':r.state,'events':rows,'next_after':rows[-1]['id'] if rows else after,'submission':r.review.get('submission') if r.state=='REVIEW_PENDING' else None}

@api.get('/events')
def events(request,project_id:str,after:int=0):
    actor=principal(request);p=Project.objects.get(pk=project_id)
    if actor.role!='admin':commands.scope(actor,p)
    return {'events':list(Event.objects.filter(project=p,id__gt=max(0,after)).order_by('id').values('id','kind','data','created')[:200])}

@api.get('/metrics')
def metrics(request,project_id:str,run_id:str,after:int=0):
    actor=principal(request);r=commands.run_scope(actor,run_id,project_id,owner=False)
    from .measurements import run_statistics
    return run_statistics(actor,r,after)

@api.get('/projects/{project_id}/incidents')
def project_incident_registry(request,project_id:str,page:int=1,page_size:int=25,search:str='',status_group:str=''):
    from .project_incidents import project_incidents
    return project_incidents(request,project_id,page,page_size,search,status_group)

@api.get('/project-incidents')
def global_project_incident_registry(request,page:int=1,page_size:int=25,search:str='',status_group:str=''):
    from .project_incidents import project_incidents
    response=JsonResponse(project_incidents(request,None,page,page_size,search,status_group))
    response['Cache-Control']='private, no-store'
    return response

class IncidentPurgeRequest(Schema):
    expected_revision:str

@api.post('/projects/{project_id}/incidents/{incident_id}/purge')
def project_incident_purge(request,project_id:str,incident_id:str,payload:IncidentPurgeRequest):
    from .project_incidents import purge_project_incident
    return purge_project_incident(request,project_id,incident_id,payload.expected_revision)

@api.get('/incidents')
def incidents(request,project_id:str|None=None):
    actor=principal(request);rows=Incident.objects.all() if actor.role=='admin' else Incident.objects.filter(project__in=actor.projects.all())
    if project_id:
        project=Project.objects.get(pk=project_id);commands.scope(actor,project);rows=rows.filter(project=project)
    values=list(rows.order_by('created').values('incident_id','category','summary','evidence','state','claim','resolution')[:200])
    return {'incidents':values,'snapshot_digest':commands.digest(values),'total':rows.count()}

@api.get('/updates/availability',auth=None)
def update_availability(request):
    from cab_platform.update_availability import view
    return view()

@api.post('/command')
def command(request,body:Command):
    actor=principal(request);data=body.data;name=body.name
    native_thread=request.headers.get('X-CAB-Shared-Thread')
    if name=='connector.heartbeat':
        from .connectors import heartbeat
        return heartbeat(actor,data,getattr(request,'cab_peer',None))
    if name=='connector.recovery_claim':
        from cab_platform.mcp_disconnect_recovery import claim
        return claim(actor,data,getattr(request,'cab_peer',None))
    if name=='connector.stop_report':
        from .connectors import stop_report
        return stop_report(actor,data,getattr(request,'cab_peer',None))
    if name=='connector.disconnected':
        from .connectors import disconnected
        return disconnected(actor,data,getattr(request,'cab_peer',None))
    if name in ('native.control.configure','native.control.reload','native.control.status'):
        from . import native_control
        return {'native.control.configure':native_control.configure,'native.control.reload':native_control.request,'native.control.status':native_control.status}[name](actor,data)
    if name=='connector.native_reload':
        from .native_control import request_connector
        return request_connector(actor,data,getattr(request,'cab_peer',None))
    if name=='finalization.contest_check':
        principal(request,admin=True)
        from .run_evidence import contest_check
        return contest_check(actor,data)
    if name in ('finalization.configure','finalization.revise_check','finalization.retarget_release','evidence.producer.register','evidence.producer.disable','evidence.attest'):
        from . import run_evidence
        return {'finalization.configure':run_evidence.configure,'finalization.revise_check':run_evidence.revise_check,'finalization.retarget_release':run_evidence.retarget_release,'evidence.producer.register':run_evidence.register_producer,'evidence.producer.disable':run_evidence.disable_producer,'evidence.attest':run_evidence.attest}[name](actor,data)
    if name=='system.update.check':
        commands.require(set(data)<={'force'} and type(data.get('force',False)) is bool,'update-fields-invalid',400)
        if data.get('force'):principal(request,admin=True)
        from cab_platform.update_availability import request_check
        return request_check(data.get('force',False))
    if name=='system.update.confirm_disconnected':
        principal(request,admin=True)
        from cab_platform import system_updates
        return system_updates.confirm_disconnected(actor,data)
    if name in ('system.update','system.update.status'):
        commands.require(set(data)<=({'request_id','version'} if name=='system.update' else {'request_id'}),'update-fields-invalid',400)
        from cab_platform import system_updates
        return system_updates.request(actor,data.get('request_id'),data.get('version',''),peer=getattr(request,'cab_peer',None)) if name=='system.update' else system_updates.status(actor,data.get('request_id'))
    if name=='operation.reconcile_stopped':
        from .operation_recovery import reconcile_stopped
        return reconcile_stopped(actor,data)
    if name.startswith('run.recovery.'):
        from cab_platform.run_recovery import (
            RELEASE_CLOSED_INDEX, TED_PROBE_CLOSURE, TED_PROBE_COMPLETION, WORKTREE_ACCESS,
        )
        from cab_platform.probe_task_archive import ACTION as PROBE_TASK_ARCHIVE
        from cab_platform.run_recovery import command as run_recovery
        action = name.removeprefix('run.recovery.')
        if action == 'apply':
            target = commands.run_scope(actor, data.get('run_id'), data.get('project_id'), owner=False)
            if target.mode == 'direct':
                from .connectors import current_worker_run
                access_recovery = data.get('recovery') == WORKTREE_ACCESS
                current_worker_run(actor, getattr(request, 'cab_peer', None), native_thread=native_thread,
                                   project_id=target.project_id, run_id=target.run_id,
                                   read_only=access_recovery,
                                   allow_closed=data.get('recovery') in (
                                       RELEASE_CLOSED_INDEX, TED_PROBE_CLOSURE, TED_PROBE_COMPLETION, PROBE_TASK_ARCHIVE,
                                   ))
                if access_recovery:
                    source = commands.resolve_native(actor, target.project, target.session_id,
                        {'codex_home': target.mandate.get('native_source_home', '')}, run=target)
                    commands.require(source == target.mandate.get('native_source'),
                                     'native-source-resume-required', 409)
        return run_recovery(actor, action, data)
    if name in ('run.worktree.reconcile_interrupted_preview', 'run.worktree.reconcile_interrupted_apply'):
        from cab_platform.git_workspaces import reconcile_interrupted_open_index
        return reconcile_interrupted_open_index(actor, data, preview=name.endswith('_preview'))
    if name in ('run.worktree.reconcile_preview', 'run.worktree.reconcile_apply'):
        from cab_platform.git_workspaces import reconcile
        return reconcile(actor, data, preview=name.endswith('_preview'))
    if name == 'run.runtime_roots.repair':
        from .connectors import current_worker_run
        current_worker_run(actor, getattr(request, 'cab_peer', None), native_thread=native_thread,
                           project_id=data.get('project_id'), run_id=data.get('run_id'))
        return commands.repair_runtime_roots(actor, data)
    if name in ('run.worktree.inspect', 'run.worktree.prepare'):
        from cab_platform.git_workspaces import prepare, view
        if name.endswith('.prepare'):
            from .connectors import current_worker_run
            current_worker_run(actor, getattr(request, 'cab_peer', None), native_thread=native_thread,
                               project_id=data.get('project_id'), run_id=data.get('run_id'))
            return prepare(actor, data)
        current = commands.run_scope(actor, data.get('run_id'), data.get('project_id'))
        return view(current)
    if name=='session.retire_technical':
        from .session_cleanup import retire_technical
        return retire_technical(actor,data)
    if name in ('session.delete_preview','session.delete'):
        from .session_cleanup import deletion_preview,delete
        return deletion_preview(actor,data) if name=='session.delete_preview' else delete(actor,data)
    if name=='session.cleanup':
        from .session_cleanup import terminal_cleanup
        return terminal_cleanup(actor,data)
    if name in ('publication.expiry.inspect', 'publication.expiry.reconcile'):
        from cab_platform.publication_history import reconcile_expired
        return reconcile_expired(principal(request, admin=True), data,
                                 apply=name.endswith('.reconcile'))
    if name in ('publication.history.inspect', 'publication.history.reconcile'):
        from cab_platform.publication_history import command as publication_history
        return publication_history(principal(request, admin=True), data,
                                   apply=name.endswith('.reconcile'))
    if name == 'run.refresh_session':
        from .session_refresh import dispatch
        return dispatch(actor, data)
    if name in ('run.reevaluate','session.archive'):
        from . import run_lifecycle
        return run_lifecycle.recheck(actor,data) if name=='run.reevaluate' else run_lifecycle.archive_session(actor,data)
    if name in ('run.inspect_historical','run.close_historical'):
        if 'worktree_root' in data or 'delivery_id' in data:
            peer = getattr(request, 'cab_peer', None)
            commands.require(peer and peer['uid'] == 0, 'historical-worktree-authority-required', 403)
        from . import historical
        return historical.inspect(actor,data) if name=='run.inspect_historical' else historical.close(actor,data)
    if name=='project.register':
        p=commands.register_project(actor,data['root'])
        from cab_platform.session_delivery import ensure_delivery_producer
        return {'project_id':p.pk,'root':p.root,'delivery_producer':ensure_delivery_producer(p)}
    if name == 'codex.web_association.confirm':
        from .codex_web_project_access import confirm_association
        return confirm_association(actor, data)
    if name in ('project.codex_read.grant', 'project.codex_read.revoke'):
        from .native_access import manage_project_read
        return manage_project_read(actor, data, revoke=name.endswith('.revoke'))
    if name == 'project.read':
        from django.db.models import Q
        from .native_access import consult_project
        from cab_platform.projects import project_data

        commands.require(set(data) == {'project_id'}, 'project-read-fields-invalid', 400)
        project_id = commands.identifier(data['project_id'])
        candidates = Project.objects.filter(Q(pk=project_id) | Q(identifier=project_id))
        project = consult_project(
            actor, candidates, native_thread, peer=getattr(request, 'cab_peer', None),
            mcp=True, require_grant=False,
        )
        return project_data(project)
    if name == 'project.state.observe':
        from cab_platform.project_metadata import project_state_decision

        mcp = native_thread is not None
        session_id = native_thread if mcp else request.headers.get('X-CAB-CLI-Session')
        return project_state_decision(
            actor, data, session_id=session_id, peer=getattr(request, 'cab_peer', None), mcp=mcp,
        )
    if name == 'project.state.initialize':
        from cab_platform.project_metadata import project_state_decision

        return project_state_decision(actor, data, initialize=True)
    if name == 'project.publication.bind_historical_github':
        principal(request, admin=True)
        from cab_platform.historical_package_targets import bind_github
        return bind_github(actor, data)
    if name in ('project.state.transition.authorize', 'project.state.transition'):
        from cab_platform.project_metadata import project_state_transition
        return project_state_transition(actor, data, authorize=name=='project.state.transition.authorize')
    if name=='actor.enroll':
        principal(request,admin=True)
        uid=int(data['uid']);role=data.get('role','coder');commands.require(role in ('coder','orchestrator','collector','admin'),'actor-role-invalid',400)
        token=secrets.token_urlsafe(48)
        a=Actor.objects.create(pk=commands.identifier(data['id']),uid=uid,role=role,agent=data['agent'],token_hash=hashlib.sha256(token.encode()).hexdigest(),native=data.get('native',{}))
        for key in data.get('projects',[]):a.projects.add(Project.objects.get(pk=key))
        return {'actor_id':a.pk,'token':token}
    if name=='run.begin':
        run=commands.begin_run(actor,data,stage_protocol=True)
        if native_thread and run.mode=='piloted' and run.mandate.get('orchestrator_id')==actor.pk:
            from uuid import UUID
            try:thread=str(UUID(native_thread))
            except ValueError:thread=None
            if thread and not run.configuration.get('reminder_orchestrator_thread'):
                run.configuration={**run.configuration,'reminder_orchestrator_thread':thread}
                run.save(update_fields=['configuration'])
        return {**run_data(run), 'catalog_actions': run.configuration['catalog_actions']} if 'catalog_actions' in run.configuration else run_data(run)
    if name in ('run.local_replacement.preview', 'run.local_replacement.apply'):
        from .run_replacement import reconcile_local
        return reconcile_local(actor, data, apply=name.endswith('.apply'))
    if name=='run.cancel_replaced':
        from .run_replacement import reconcile
        return reconcile(actor,data)
    if name=='run.link_recovery':
        from .run_replacement import link_recovery
        return link_recovery(actor,data)
    if name in ('run.inspect_replay_after_delivery','run.resume_replay_after_delivery'):
        from .recovery_replay import command as recovery_replay
        return recovery_replay(actor,data,resume=name=='run.resume_replay_after_delivery')
    if name in ('run.inspect_close_recovered_development', 'run.close_recovered_development'):
        from .recovery_replay import close_development
        return close_development(actor, data, apply=name == 'run.close_recovered_development')
    if name == 'run.recovered_development_stage':
        from .recovery_replay import development_stage
        return development_stage(actor, data)
    if name in ('run.inspect_recovered_development_passages', 'run.reconcile_recovered_development_passages'):
        from .recovery_replay import reconcile_development_passages
        return reconcile_development_passages(actor, data, apply=name == 'run.reconcile_recovered_development_passages')
    if name in ('run.inspect_restored_ted_recovery', 'run.resume_restored_ted_recovery'):
        from .run_replacement import recover_restored_ted_run
        return recover_restored_ted_run(actor, data, resume=name.startswith('run.resume_'))
    if name in ('run.inspect_blocked_verification', 'run.reopen_blocked_verification'):
        from .blocked_verification_recovery import command as blocked_verification
        return blocked_verification(actor, data, apply=name == 'run.reopen_blocked_verification')
    if name in ('run.inspect_expired_write_recovery', 'run.resume_expired_write_recovery'):
        from .run_replacement import recover_expired_write
        return recover_expired_write(actor, data, resume=name.startswith('run.resume_'))
    if name=='run.progress':return commands.progress(actor,data)
    if name=='run.browser_resources.amend':
        from cab_platform.stage_reservations import amend_browser_resources
        return amend_browser_resources(actor,data)
    if name=='run.mandates.add':
        from cab_platform.stage_actions import add_mandates
        return add_mandates(actor,data)
    if name in ('run.stage.begin','run.stage.validate','run.stage.status'):
        from cab_platform import stage_protocol
        return {'run.stage.begin':stage_protocol.begin,'run.stage.validate':stage_protocol.validate,'run.stage.status':stage_protocol.status}[name](actor,data)
    if name in ('run.stage.action','run.stage.action_catalogue'):
        from cab_platform import stage_actions
        return (stage_actions.declare if name=='run.stage.action' else stage_actions.catalogue)(actor,data)
    if name=='run.stage_substep':
        from cab_platform.stage_substeps import command as record_substep
        return record_substep(actor,data)
    if name in ('version.skill_acknowledge','version.propose'):
        from cab_platform.version_skill import acknowledge, propose
        return (acknowledge if name=='version.skill_acknowledge' else propose)(actor,data)
    if name=='run.reconcile_archive':return commands.reconcile_archive(actor,data)
    if name=='run.adopt':
        with transaction.atomic():
            r=commands.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
            commands.require(actor.role in ('admin','orchestrator') and data.get('orchestrator_id')==actor.pk,'adoption-authority-required',403)
            commands.require(r.suspension=='IMPORT_PROTECTED' and data.get('import_sha256')==r.mandate.get('import_sha256'),'adoption-snapshot-divergent')
            commands.require(data['session_id']==r.session_id and data['generation']==r.generation,'adoption-identity-divergent')
            commands.require(commands.no_pending(r) and not Lease.objects.filter(run=r,state='HELD').exists(),'adoption-effects-protected')
            commands.require(data.get('decisions_resolved') is True and data.get('criteria') and data.get('paths'),'adoption-framing-required')
            for path in data['paths']:commands.safe_path(Path(r.project.root),path)
            coder=Actor.objects.get(pk=data['coder_id'],active=True);commands.scope(coder,r.project)
            old={key:r.mandate[key] for key in ['legacy_snapshot_id','legacy_context_id','import_sha256'] if key in r.mandate}
            r.actor=coder;r.mandate={**data,**old,'framing_digest':commands.digest(data)}
            if coder.agent=='opencode':
                from cab_platform.opencode import session
                session(r)
            r.source_revision=commands.revision(r);r.state='WORKING';r.suspension='';r.save();commands.event(r,'legacy-run-adopted',{'session_id':r.session_id,'generation':r.generation})
            return run_data(r)
    if name=='notification.create':
        from cab_platform.notifications import create
        return create(actor,data)
    if name=='notification.receipt':
        from cab_platform.notifications import administrator,receipt_view
        from .models import NotificationReceipt
        administrator(actor)
        commands.require(set(data)=={'id'},'notification-fields-invalid',400)
        receipt=NotificationReceipt.objects.filter(pk=UUID(str(data['id']))).first()
        return receipt_view(receipt) if receipt else {'id':data['id'],'state':'PENDING'}
    if name in ('session.git.inspect_preexisting','session.git.authorize_preexisting'):
        from cab_platform.preexisting_git import inspect_preexisting,authorize_preexisting
        return (inspect_preexisting if name=='session.git.inspect_preexisting' else authorize_preexisting)(actor,data)
    if name=='session.version.prepare':
        from cab_platform.package_versions import prepare
        return prepare(actor,data)
    if name.startswith('session.effect.'):
        from cab_platform import requested_effects as effects
        actions={'authorize':effects.authorize,'inspect':effects.inspect,'request':effects.request,'status':effects.status,'open_recovery':effects.open_recovery,'diagnose':effects.diagnose,'remediate':effects.remediate}
        action=name.removeprefix('session.effect.')
        commands.require(action in actions,'session-effect-action-invalid',400)
        return actions[action](actor,data)
    if name=='session.git.adopt':
        from cab_platform.session_git import adopt_files
        return adopt_files(actor,data)
    if name in ('session.git.stage_adopted','session.git.reserve_adopted'):
        from cab_platform.session_git import administrative_stage
        return administrative_stage(actor,data,reserve=name=='session.git.reserve_adopted')
    if name in ('session.delivery.start_adopted','session.delivery.full_start_adopted','session.delivery.status_adopted'):
        from cab_platform.session_git import administrative_run
        from cab_platform.session_delivery import start_delivery,delivery_status
        commands.require(set(data)=={'project_id','run_id','version'},'session-delivery-fields-invalid',400)
        if name=='session.delivery.status_adopted':
            commands.require(actor.active and actor.role=='admin','session-git-administrator-required',403)
            current=commands.run_scope(actor,data['run_id'],data['project_id'],owner=False)
            return delivery_status(current.actor,current,data['version'],None,administrator=actor)
        current,connector_id=administrative_run(actor,data)
        return start_delivery(current.actor,current,data['version'],connector_id,complete=name=='session.delivery.full_start_adopted')
    if name in ('session.git.preview_unborn_recovery', 'session.git.apply_unborn_recovery'):
        principal(request, admin=True)
        from cab_platform.unborn_index_recovery import dispatch

        return dispatch(actor, data, apply=name == 'session.git.apply_unborn_recovery')
    if name == 'run.recover_delivery_contract':
        principal(request, admin=True)
        from cab_platform.host_completion import recover_delivery_contract
        return recover_delivery_contract(actor, data)
    if name in ('run.reframe_prequalification','finalization.host_completion','session.git.cancel_unpublished_stage'):
        principal(request,admin=True)
        from cab_platform.host_completion import reframe_prequalification,declare_host_completion,cancel_unpublished_stage
        return {'run.reframe_prequalification':reframe_prequalification,'finalization.host_completion':declare_host_completion,'session.git.cancel_unpublished_stage':cancel_unpublished_stage}[name](actor,data)
    if name in ('terminal.git.authorize','terminal.git.status'):
        from cab_platform.closure_git import authorize,view
        if name=='terminal.git.authorize':return authorize(actor,data)
        current=commands.run_scope(actor,data['run_id'],data['project_id'],owner=False)
        return view(current)
    if name=='session.delivery.select_version':
        from cab_platform.session_delivery import select_delivery_version
        return select_delivery_version(actor,data)
    if name=='session.delivery.policy':
        from cab_platform.session_delivery import configure_delivery_policy
        return configure_delivery_policy(actor,data)
    if name in ('session.delivery.start','session.delivery.full_start','session.delivery.status'):
        from .connectors import current_worker_run,worker_connector
        from cab_platform.session_delivery import start_delivery,delivery_status
        commands.require('version' in data and set(data)<={'version','project_id','run_id'},'session-delivery-fields-invalid',400)
        peer=getattr(request,'cab_peer',None)
        current=current_worker_run(actor,peer,read_only=name=='session.delivery.status',native_thread=native_thread,
                                   project_id=data.get('project_id',''),run_id=data.get('run_id',''))
        connector=worker_connector(actor,peer)
        commands.require(connector is not None,'session-connector-unbound',409)
        if name=='session.delivery.status':
            return delivery_status(actor,current,data['version'],connector.pk)
        return start_delivery(actor,current,data['version'],connector.pk,complete=name=='session.delivery.full_start')
    if name=='session.git.context':
        commands.require(set(data)<={'project_id','run_id'},'session-git-fields-invalid',400)
        from .connectors import current_worker_run
        current=current_worker_run(actor,getattr(request,'cab_peer',None),read_only=True,native_thread=native_thread,**data)
        from cab_platform.git_workspaces import worktree_required
        from cab_platform.session_delivery import version_policy
        from cab_platform.version_skill import status as version_skill_status
        return {'project_id':current.project_id,'run_id':current.run_id,'change':current.change,
                'session_id':current.session_id,'cycle_steps':current.cycle_steps,
                'version_policy':version_policy(current),'version_skill':version_skill_status(current),
                'worktree':current.configuration.get('git_worktree'),
                'worktree_required':worktree_required(current)}
    if name in ('session.reservations', 'session.reservations.renew'):
        from .connectors import current_worker_run, worker_connector
        from cab_platform.resource_reservations import session_reservations
        peer = getattr(request, 'cab_peer', None)
        renewal = name.endswith('.renew')
        current = current_worker_run(actor, peer, read_only=not renewal, native_thread=native_thread,
                                     project_id=data.get('project_id', ''), run_id=data.get('run_id', ''))
        connector = worker_connector(actor, peer)
        commands.require(connector is not None, 'session-connector-unbound', 409)
        return session_reservations(actor, current, connector.pk, data, renewal=renewal)
    if name in ('session.git.reserve','session.git.stage','session.git.status','session.git.inspect','session.git.release','session.git.finish_write'):
        from .connectors import current_worker_run,worker_connector
        from cab_platform.session_git import reserve_files,stage_files,effect_status,inspect_session,release_files,finish_writes
        peer=getattr(request,'cab_peer',None)
        current=current_worker_run(actor,peer,read_only=name in ('session.git.status','session.git.inspect'),native_thread=native_thread,
                                   project_id=data.get('project_id',''),run_id=data.get('run_id',''))
        connector=worker_connector(actor,peer)
        commands.require(connector is not None,'session-connector-unbound',409)
        commands.require(data.get('project_id',current.project_id)==current.project_id and data.get('run_id',current.run_id)==current.run_id,'session-connector-run-divergent',403)
        scoped={**data,'project_id':current.project_id,'run_id':current.run_id}
        if name=='session.git.finish_write':return finish_writes(actor,scoped,connector.pk)
        if name=='session.git.release':return release_files(actor,scoped,connector.pk)
        if name in ('session.git.reserve','session.git.stage'):
            return (reserve_files if name=='session.git.reserve' else stage_files)(actor,scoped,connector.pk)
        return (effect_status if name=='session.git.status' else inspect_session)(actor,scoped)
    if name=='native.locate':return commands.locate_native(actor,data)
    if name=='native.reconcile_device':return commands.reconcile_native_device(actor,data)
    if name=='native.bind':
        from .connectors import bind_worker_run
        from django.db import DatabaseError

        for attempt in range(3):
            try:
                with transaction.atomic():
                    Actor.objects.select_for_update().get(pk=actor.pk)
                    result=commands.bind_native(actor,data)
                    peer=getattr(request,'cab_peer',None)
                    connector_bound=bind_worker_run(actor,data,peer,native_thread=native_thread)
                    if not connector_bound:
                        from cab_platform.connector_process import identity,cab_process
                        process=identity(peer['pid']) if peer else None
                        run=commands.run_scope(actor,data['run_id'],data['project_id'])
                        commands.event(run,'native-connector-binding-unavailable',{'peer':peer,'process':process,'worker_agent':cab_process(peer['pid'],'mcp-worker') if peer else None,'parent_agent':cab_process(process['parent_pid'],'mcp') if process else None})
                    return {**result,'connector_bound':connector_bound}
            except DatabaseError as error:
                sqlstate = getattr(error, 'sqlstate', None) or getattr(error.__cause__, 'sqlstate', None)
                if sqlstate != '40P01':
                    raise
                if attempt == 2:
                    raise commands.Refused('native-bind-deadlock', 409) from error
    if name.startswith('change.refactoring.'):
        from .change_refactoring import command as refactoring
        return refactoring(actor, name.removeprefix('change.refactoring.'), data)
    if name.startswith('statistics.archive.'):
        from .archive_retirement import command as archive_retirement
        return archive_retirement(actor, name.removeprefix('statistics.archive.'), data)
    if name.startswith('statistics.superseded.'):
        from .statistics_supersession import dispatch
        return dispatch(actor, name.removeprefix('statistics.superseded.'), data)
    if name in ('statistics.begin','statistics.end','statistics.change'):
        from . import measurements
        if name=='statistics.change':
            from .statistics_service import read_change
            return read_change(actor,data)
        return measurements.transition(actor,data,name.rsplit('.',1)[1])
    if name in ('statistics.sync','statistics.project'):
        from . import statistics_service
        if name=='statistics.project':return statistics_service.project_status(actor,data)
        project=Project.objects.get(pk=data['project_id']);commands.scope(actor,project)
        request_id=commands.identifier(data['request_id'])
        return statistics_service.sync(project,request_id,generate=data.get('change'),full=data.get('full') is True)
    if name=='ted.active_package.authorize':
        from cab_platform.ted_host import authorize_active_package
        return authorize_active_package(principal(request, admin=True), data)
    if name=='ted.catalogue.authorize':
        principal(request,admin=True)
        from cab_platform.ted_host import authorize_catalogue
        return authorize_catalogue(actor, data)
    if name=='ted.host':
        from cab_platform.ted_host import command as ted_command, verify_caller
        commands.require(set(data)=={'project_id','run_id','action','args'}
                         and isinstance(data['args'],dict),'ted-fields-invalid',400)
        run = commands.run_scope(actor,data['run_id'],data['project_id'],owner=False)
        verify_caller(actor,run,getattr(request,'cab_peer',None),native_thread,
                      read_only=data['action']=='status')
        return ted_command(actor,run,data['action'],data['args'])
    if name=='operation.start':
        run = commands.run_scope(actor,data['run_id'],data['project_id'],owner=False)
        from cab_platform.ted_host import selected as ted_selected, state as ted_state, verify_caller
        if (ted_selected(run) and data.get('kind') != 'native'
                and ted_state(run).get('state') not in ('FALLBACK', 'RESTORED')):
            verify_caller(actor,run,getattr(request,'cab_peer',None),native_thread)
        op,created=commands.start_operation(actor,data);return {**operation_data(op),'created':created}
    if name=='finalization.host_check':
        principal(request,admin=True)
        commands.require(getattr(request,'cab_peer',None) and request.cab_peer['uid']==0,'host-check-local-root-required',403)
        from . import run_evidence
        op,created=run_evidence.host_check(actor,data)
        return {**operation_data(op),'created':created}
    if name=='external.describe':
        r=commands.run_scope(actor,data['run_id'],data['project_id']);commands.working(r)
        commands.require(data['profile']['resource_key'] in r.mandate.get('resources',[]),'external-bank-outside-mandate',403)
        from cab_platform.execution import describe
        return describe(r,data['profile'])
    if name=='external.attach':
        r=commands.run_scope(actor,data['run_id'],data['project_id'],owner=False);commands.working(r)
        profile=data['profile']
        framed=any({k:v for k,v in profile.items() if k!='connection_fingerprint'}==allowed for allowed in r.mandate.get('external_profiles',[]))
        commands.require(actor.role in ('admin','orchestrator') and (actor.role=='admin' or actor.pk==r.mandate.get('orchestrator_id')) or r.actor_id==actor.pk and (r.mode=='direct' or framed),'adapter-authority-required',403)
        from cab_platform.execution import describe
        described=describe(r,{k:v for k,v in profile.items() if k!='connection_fingerprint'})['profile']
        commands.require(described==profile,'external-profile-divergent')
        commands.require(profile['resource_key'] in r.mandate.get('resources',[]) and Lease.objects.filter(run=r,resource_id=profile['resource_key'],state='HELD',operation__isnull=True).exists(),'external-bank-required')
        with transaction.atomic():
            r=Run.objects.select_for_update().get(pk=r.pk);adapters=r.mandate.setdefault('external_adapters',{});prior=adapters.get(profile['id'])
            commands.require(prior is None or prior==profile,'adapter-conflict');adapters[profile['id']]=profile;r.save();commands.event(r,'adapter-ready',{'id':profile['id']})
        return {'state':'ADAPTER_READY','adapter_id':profile['id']}
    if name=='run.submit':return commands.submit(actor,data)
    if name=='run.freeze':
        r=commands.run_scope(actor,data['run_id'],data['project_id']);commands.require(commands.no_pending(r),'effects-unresolved')
        if r.mandate.get('native_frozen_at'):return {'frozen_at':r.mandate['native_frozen_at'],'run_id':r.run_id}
        from .measurements import end_if_open
        end_if_open(actor,r)
        from cab_platform.collectors import codex_metrics,opencode_metrics
        if actor.agent=='opencode':opencode_metrics(actor)
        else:codex_metrics(r)
        with transaction.atomic():
            r=Run.objects.select_for_update().get(pk=r.pk);r.mandate['native_frozen_at']=timezone.now().isoformat();r.save();commands.event(r,'native-source-frozen',{})
        from .measurements import run_statistics
        bounded=run_statistics(actor,r)
        return {'frozen_at':r.mandate['native_frozen_at'],'run_id':r.run_id,'metrics':bounded['streams'],'statistics':bounded}
    if name=='run.close':
        from .models import FinalizationPlan
        candidate=commands.run_scope(actor,data['run_id'],data['project_id'])
        plan=FinalizationPlan.objects.filter(run=candidate).exclude(policy={}).first()
        if plan and data.get('branch')=='TERMINÉ':
            from .run_finalization import process,view
            if plan.receipt:
                status=view(candidate,plan)
                commands.require(status['phase']=='CLOSED','change-still-open')
                return plan.receipt
            receipt=process(candidate.pk);commands.require(receipt,'finalization-proof-required');return receipt
        from .run_closure import close_normal
        return close_normal(actor,data)
    if name=='run.review':return commands.review(actor,data)
    if name=='run.suspend':return commands.suspend(actor,data)
    if name=='coordinate':return commands.coordinate(actor,data)
    if name=='bank.reserve':return commands.reserve_bank(actor,data)
    if name=='bank.release':return commands.release_bank(actor,data)
    if name=='native.grant':
        from .native_access import grant
        return grant(actor,data)
    if name=='native.grant.revoke':
        from .native_access import revoke
        return revoke(actor,data)
    if name=='exception.request':return commands.exception(actor,data)
    if name=='exception.decide':return commands.exception_decision(actor,data)
    if name=='exception.authorize_direct_paths':
        from .connectors import current_worker_run
        commands.require(set(data)=={'project_id','run_id','request_id','paths','authorization'},
                         'exception-scope-invalid',400)
        current=current_worker_run(actor,getattr(request,'cab_peer',None),native_thread=native_thread,
                                   project_id=data['project_id'],run_id=data['run_id'])
        commands.require(current.mode=='direct' and current.actor_id==actor.pk,
                         'exception-authority-required',403)
        return commands.exception_decision(actor,{
            'project_id':current.project_id,'run_id':current.run_id,'request_id':data['request_id'],
            'decision':'approved','scope':{'paths':data['paths'],'authorization':data['authorization']},
        },direct_connection=True)
    if name=='metric.record':
        commands.require(actor.role in ('collector','admin'),'collector-required',403)
        with transaction.atomic():
            r=commands.run_scope(actor,data['run_id'],data['project_id'],owner=False,lock=True)
            if r.mandate.get('terminal_cleanup_statistics'):return {'status':'retired'}
            m,created=Metric.objects.select_for_update().get_or_create(run=r,source=data['source'],stream=data['stream'],defaults={'sequence':data['sequence']})
            if not created and data['sequence']<m.sequence:return {'status':'stale'}
            values=data['values'];commands.require(all(isinstance(v,str) and len(v)<80 for v in values.values()),'metrics-invalid',400)
            m.sequence=data['sequence'];m.values=values;m.coverage=data['coverage'];m.model=data.get('model',{});m.save()
        return {'status':'recorded'}
    if name.startswith('incident.'):
        return incident_command(actor,name,data)
    if name.startswith('maintenance.'):
        principal(request,admin=True);return maintenance_command(actor,name,data)
    raise commands.Refused('command-unknown',400)

@transaction.atomic
def incident_command(actor,name,data):
    if name=='incident.report':
        project=Project.objects.get(pk=data['project_id']);commands.scope(actor,project)
        evidence=data.get('evidence',[]);commands.require(evidence and all(isinstance(e,dict) and isinstance(e.get('reference'),str) and len(e['reference'])<=1000 and __import__('re').fullmatch('[a-f0-9]{64}',e.get('sha256','')) for e in evidence),'incident-evidence-invalid',400)
        row,created=Incident.objects.get_or_create(pk=commands.identifier(data['incident_id']),defaults={'project':project,'category':data['category'],'summary':str(data['summary'])[:4000],'evidence':evidence})
        commands.require(created or row.project_id==project.pk and row.summary==data['summary'],'incident-conflict');return {'state':row.state}
    commands.require(actor.role in ('admin','orchestrator'),'incident-owner-required',403)
    if name=='incident.purge_all':
        commands.require(data.get('developer_authorized') is True,'incident-purge-authorization-required',403)
        key=commands.identifier(data['request_id'])
        rows=list(Incident.objects.select_for_update().order_by('created'))
        commands.require(all(row.state=='RESOLVED' for row in rows),'incident-unresolved')
        for row in rows:
            if row.project:commands.scope(actor,row.project)
            commands.require(row.claim.get('actor')==actor.pk and row.claim.get('until',0)>timezone.now().timestamp(),'incident-claim-expired')
        fields=('incident_id','category','summary','evidence','state','claim','resolution')
        values=[{field:getattr(row,field) for field in fields} for row in rows]
        commands.require(commands.digest(values)==data.get('expected_snapshot_digest'),'incident-snapshot-stale')
        identifiers=[row.pk for row in rows]
        Incident.objects.filter(pk__in=identifiers).delete()
        return {'request_id':key,'status':'PURGED_TREATED','purged':identifiers,'remaining':0}
    row=Incident.objects.select_for_update().get(pk=data['incident_id'])
    if row.project:commands.scope(actor,row.project)
    if name=='incident.claim':
        until=timezone.now().timestamp()+min(max(int(data.get('lease_seconds',900)),60),3600)
        commands.require(row.state in ('OPEN','CLAIMED','RESOLVED') and (row.state=='OPEN' or row.claim.get('actor')==actor.pk or row.claim.get('until',0)<timezone.now().timestamp()),'incident-claimed')
        if row.state!='RESOLVED':row.state='CLAIMED'
        row.claim={'actor':actor.pk,'until':until,'id':commands.identifier(data['claim_id'])};row.save();return {'claim':row.claim}
    commands.require(row.claim.get('actor')==actor.pk and row.claim.get('until',0)>timezone.now().timestamp(),'incident-claim-expired')
    if name=='incident.resolve':
        commands.require(data.get('reporter_verified') is True and data.get('evidence'),'incident-return-not-proven')
        row.state='RESOLVED';row.resolution={'actor':actor.pk,'method':str(data['method'])[:4000],'evidence':data['evidence']};row.save();return {'state':row.state}
    if name=='incident.purge':
        commands.require(row.state=='RESOLVED','incident-unresolved');row.delete();return {'status':'PURGED_TREATED'}
    raise commands.Refused('incident-action-invalid',400)

@transaction.atomic
def maintenance_command(actor,name,data):
    key=commands.identifier(data['transaction_id'])
    if name=='maintenance.prepare':
        # Même verrou d’admission que claim_operation : aucune course avec un worker.
        from django.db import connection
        with connection.cursor() as cursor:cursor.execute('SELECT pg_advisory_xact_lock(%s)',[300001])
        commands.require(not Operation.objects.filter(state__in=['RUNNING','INTENT']).exists(),'maintenance-boundary-busy')
        from .models import AgentUser,ProjectArtifactBuild,ProjectForgeArtifactPublication
        commands.require(not AgentUser.objects.filter(reconcile_state='RUNNING').exists(),'maintenance-boundary-busy')
        commands.require(not ProjectArtifactBuild.objects.filter(state='RUNNING').exists(),'maintenance-boundary-busy')
        commands.require(not ProjectForgeArtifactPublication.objects.filter(state='RUNNING').exists(),'maintenance-boundary-busy')
        commands.require(not Maintenance.objects.exclude(pk=key).filter(state__in=['PREPARED','INSTALLING']).exists(),'maintenance-transaction-conflict')
        row,created=Maintenance.objects.get_or_create(pk=key,defaults={'state':'PREPARED','evidence':data.get('evidence',{})})
        return {'state':row.state,'transaction_id':key}
    row=Maintenance.objects.select_for_update().get(pk=key)
    if name=='maintenance.resume':row.state='COMPLETED';row.save();return {'state':row.state,'transaction_id':key}
    if name=='maintenance.cancel':row.state='CANCELLED';row.save();return {'state':row.state}
    raise commands.Refused('maintenance-action-invalid',400)
