"""Édition bornée du fichier CAB : révision, secrets conservés et sauvegarde privée."""
import fcntl
from contextlib import contextmanager
import hashlib
import json
import os
import re
import time
from urllib.parse import urlsplit
from django.db import DatabaseError, transaction
from .paths import CONFIG,STATE,atomic_json,config,private_dir,read_json,runtime_config
from .paths import WEB_LISTEN_DEFAULTS, web_listen_host, web_listen_port
from .logging import LEVELS
from .core.commands import Refused,require
from .core.database_roles import ACCOUNT, LEGACY_FIELDS
from .core.models import Administration
from .projects import PROJECT_DEFAULTS,project_accounts,project_settings,project_values

MASK='__SECRET_CONSERVE__'
PROJECT_SETTINGS=PROJECT_DEFAULTS.keys()
PROJECT_DEFAULT_LICENSE_KEY = "project-default-license"
RELEASE_SETTINGS={'opencode_release_repository','codex_release_repository'}
AGENT_SETTINGS={'codex_desktop_binary','opencode_binary','codex_binary','opencode_mcp_config','codex_mcp_config'}
EDITABLE={'mcp_reload','logging','database','database_host','database_port','database_user','database_password','electric_secret','electric_port','web_allowed_hosts','web_csrf_trusted_origins','web_public_urls'}|PROJECT_SETTINGS|AGENT_SETTINGS|RELEASE_SETTINGS|WEB_LISTEN_DEFAULTS.keys()
SENSITIVE=re.compile('password|secret|token|credential|api[_-]?key',re.I)

def revision(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def masked(value):
    if isinstance(value,dict):return {key:MASK if SENSITIVE.search(key) else masked(item) for key,item in value.items()}
    if isinstance(value,list):return [masked(item) for item in value]
    return value

def view():
    saved=config();active=runtime_config()
    configured = {**WEB_LISTEN_DEFAULTS, **saved}
    effective = {**WEB_LISTEN_DEFAULTS, **active}
    pending=sorted(key for key in EDITABLE-{'logging','mcp_reload'}-PROJECT_SETTINGS-AGENT_SETTINGS-RELEASE_SETTINGS if configured.get(key)!=effective.get(key))
    return {'path':str(CONFIG),'revision':revision(saved),'configuration':masked({key:value for key,value in configured.items() if key in EDITABLE}),'read_only':masked({key:value for key,value in saved.items() if key not in EDITABLE and key not in LEGACY_FIELDS}),'restart_required':bool(pending),'pending_fields':pending,'secret_placeholder':MASK,'logging_levels':sorted(LEVELS)}

@contextmanager
def configuration_lock():
    private_dir(STATE);fd=os.open(STATE/'configuration.lock',os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX)
        yield
    finally:os.close(fd)

def project_projection():
    row=Administration.objects.filter(pk='projects').first()
    require(row is not None,'project-settings-projection-unavailable',503)
    return {'revision':row.revision,'configuration':row.settings}

def project_license_names():
    from .license_catalogue import catalogue_rows

    try:
        return [row['name'] for row in catalogue_rows()]
    except (OSError, ValueError, DatabaseError) as error:
        raise Refused('license-catalogue-unavailable', 503) from error


def project_default_license_row(*, lock=False):
    rows = Administration.objects.select_for_update() if lock else Administration.objects
    row = rows.filter(pk=PROJECT_DEFAULT_LICENSE_KEY).first()
    require(row is not None, 'project-default-license-unavailable', 503)
    return row


def project_default_license():
    row = project_default_license_row()
    return {'license': row.settings['license'], 'revision': row.revision,
            'licenses': project_license_names()}


@transaction.atomic
def save_project_default_license(expected: str, license_name: str):
    require(license_name in project_license_names(), 'project-default-license-invalid', 400)
    row = project_default_license_row(lock=True)
    require(expected == row.revision, 'configuration-revision-stale')
    if row.settings['license'] != license_name:
        row.settings = {'license': license_name}
        row.revision = revision(row.settings)
        row.save(update_fields=['settings', 'revision'])
    return {'license': row.settings['license'], 'revision': row.revision}


def project_snapshot(cfg):
    require(isinstance(cfg,dict),'configuration-file-invalid',503)
    values=project_values(cfg)
    project_accounts(values)
    return values,revision(values)

def project_projection_update(values,version):
    row,created=Administration.objects.get_or_create(pk='projects',defaults={'settings':values,'revision':version})
    if not created and (row.settings!=values or row.revision!=version):
        row.settings=values;row.revision=version
        row.save(update_fields=['settings','revision'])
    return {'revision':version,'configuration':values}

def sync_project_settings():
    with configuration_lock():
        project_projection_update(*project_snapshot(read_json(CONFIG)))

def save(expected,changes,*,projects_only=False):
    allowed=PROJECT_SETTINGS if projects_only else EDITABLE
    require(isinstance(changes,dict) and set(changes)<=allowed,'configuration-fields-invalid',400)
    with configuration_lock():
        current=read_json(CONFIG) if projects_only else config()
        current_revision=project_snapshot(current)[1] if projects_only else revision(current)
        require(expected==current_revision,'configuration-revision-stale')
        candidate={**current}
        for key,value in changes.items():
            if SENSITIVE.search(key) and value==MASK:
                require(key in current,'configuration-secret-missing',400);continue
            if key in ('web_allowed_hosts','web_csrf_trusted_origins','web_public_urls'):
                require(isinstance(value,list) and len(value)<=64 and all(isinstance(item,str) and 1<=len(item)<=512 for item in value),'configuration-web-trust-invalid',400)
                for item in value:
                    if key=='web_allowed_hosts':
                        require(bool(re.fullmatch(r'[A-Za-z0-9.-]+|\[[0-9A-Fa-f:]+\]',item)),'configuration-web-trust-invalid',400)
                    else:
                        parsed=urlsplit(item)
                        require(parsed.scheme in ('http','https') and parsed.hostname and not any(c in item for c in ('*','\n','\r',' ')) and parsed.username is None and parsed.password is None and parsed.path=='' and not parsed.query and not parsed.fragment,'configuration-web-trust-invalid',400)
                        try:parsed.port
                        except ValueError:raise Refused('configuration-web-trust-invalid',400) from None
            elif key=='mcp_reload':
                from .worker_stop import policy
                try:value=policy(value)
                except ValueError as error:raise Refused(str(error),400) from error
            elif key=='logging':
                require(isinstance(value,dict) and set(value)=={'level'} and isinstance(value['level'],str) and value['level'] in LEVELS,'configuration-log-level-invalid',400)
            elif key in WEB_LISTEN_DEFAULTS:
                validator = web_listen_host if key == 'web_listen_host' else web_listen_port
                try:
                    value = validator(value)
                except ValueError as error:
                    raise Refused(str(error), 400) from error
            elif key.endswith('_port'):
                require(type(value) is int and 1024<=value<=65535,'configuration-port-invalid',400)
            else:
                require(isinstance(value,str) and len(value)<=4096 and not any(c in value for c in ('\0','\n','\r')),'configuration-value-invalid',400)
            if key == 'database_user':
                require(value == ACCOUNT, 'configuration-database-account-invalid', 400)
            if key in RELEASE_SETTINGS:
                from .agent_releases import repository
                try:repository({key:value},key.split('_',1)[0])
                except ValueError:raise Refused('configuration-release-repository-invalid',400) from None
            if key in AGENT_SETTINGS:
                require(value=='' or os.path.isabs(value),'configuration-agent-path-invalid',400)
            candidate[key]=value
        if PROJECT_SETTINGS & set(changes):
            project_settings(candidate,allow_missing_default=True)
            normalized = project_values(candidate)
            candidate.update({key: normalized[key] for key in PROJECT_SETTINGS & changes.keys()})
        changed=sorted(key for key in EDITABLE if candidate.get(key)!=current.get(key))
        if changed:
            require(config()==current,'configuration-revision-stale')
            backup=private_dir(STATE/'configuration-backups')/(str(time.time_ns())+'.json');atomic_json(backup,current)
            atomic_json(CONFIG,candidate)
        if projects_only or PROJECT_SETTINGS & set(changes):
            try:projection=project_projection_update(*project_snapshot(read_json(CONFIG)))
            except DatabaseError as error:raise Refused('project-settings-projection-pending',503) from error
            if projects_only:return projection
        return {**view(),'changed_fields':changed,'logging_reload': 'logging' in changed}
