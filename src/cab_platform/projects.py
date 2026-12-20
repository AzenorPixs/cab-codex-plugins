"""Création d’un dossier borné et catalogue PostgreSQL, sans initialisation Git."""
import base64
import hashlib
import json
import os
from pathlib import Path
import pwd
import grp
import re
import uuid
from django.db import transaction
from django.db.models import Q
from .paths import config
from . import project_posix
from .core.commands import require,Refused
from .core.models import Project

FOLDER=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$')

PROJECT_DEFAULTS={
    'development_tools_root': '/root',
    'projects_root': '/root/projects',
    'projects_user': 'root',
    'projects_group': 'root',
    **project_posix.DEFAULTS,
}

def project_values(cfg: dict) -> dict[str, str]:
    values={key:cfg.get(key,default) for key,default in PROJECT_DEFAULTS.items()}
    require(all(isinstance(value,str) and (value.strip() or key=='projects_executable_extensions') and len(value)<=4096
                and not any(character in value for character in '\0\n\r') for key,value in values.items()),
            'projects-settings-required',400)
    tools=Path(values['development_tools_root'])
    require(tools.is_absolute() and tools!=Path('/'),'development-tools-root-invalid',400)
    try:
        values.update(project_posix.settings(values))
    except ValueError as error:
        raise Refused(str(error),400) from None
    root=Path(values['projects_root'])
    require(root.is_absolute() and root!=Path('/'),'projects-root-invalid',400)
    return values

def project_accounts(values):
    try:user=pwd.getpwnam(values['projects_user'])
    except KeyError:raise Refused('projects-user-not-found',400) from None
    try:group=grp.getgrnam(values['projects_group'])
    except KeyError:raise Refused('projects-group-not-found',400) from None
    return user,group

def project_settings(cfg=None, *, allow_missing_default=False):
    values=project_values(config() if cfg is None else cfg)
    root=Path(values['projects_root'])
    user,group=project_accounts(values)
    if allow_missing_default and root==Path(PROJECT_DEFAULTS['projects_root']) and not root.exists():
        return root,user,group
    require(root.resolve()==root and root.is_dir(),'projects-root-invalid',400)
    from .os_access import accessible
    require(accessible(root,user.pw_uid,os.X_OK),'projects-root-not-accessible',400)
    return root,user,group

def settings_view():
    cfg=config();keys=['projects_root','projects_user','projects_group']
    values={key:cfg.get(key,PROJECT_DEFAULTS[key]) for key in keys}
    try:project_settings(cfg);configured=True;error=None
    except Refused as refused:configured=False;error=refused.code
    return {**values,'configured':configured,'error':error}

def project_data(project):
    return {'identifier':project.identifier,'id':project.pk,'name':project.name or Path(project.root).name,'root':project.root,'owner_uid':project.owner_uid,'owner_gid':project.owner_gid,'creation_state':project.creation_state,'public_metadata':project.public_metadata}

def create_project(actor,name,folder,request_id,project_path=''):
    from .project_template_sync import generic_revisions, reconcile_project as reconcile_templates
    from .forge_settings import file_operation
    from .project_metadata import initialize_version_policy,public_value,synchronize
    from .project_progression import refresh_project_when_ready
    from .core.codex_web_project_access import reconcile_project

    require(actor.role=='admin','administrator-required',403)
    require(isinstance(name,str) and public_value('PROJECT_NAME',name.strip()),'project-name-invalid',400)
    require(isinstance(folder,str) and FOLDER.fullmatch(folder) and folder not in ('.','..'),'project-folder-invalid',400)
    try:request_id=str(uuid.UUID(request_id))
    except (ValueError,TypeError,AttributeError):raise Refused('project-request-invalid',400) from None
    default_root,user,group=project_settings()
    require(isinstance(project_path,str) and len(project_path)<=1500 and not any(c in project_path for c in '\r\n\0'),'project-path-invalid',400)
    path=Path(project_path) if project_path else default_root/folder
    root=path.parent
    require(path.is_absolute() and path!=Path('/') and path.name not in ('','.','..') and root.is_dir() and root.resolve()==root,'project-path-invalid',400)
    from .os_access import accessible
    require(accessible(root,user.pw_uid,os.W_OK|os.X_OK),'projects-root-not-accessible',400)
    identity=hashlib.sha256(str(path).encode()).hexdigest();name=name.strip()
    # L’intention SQL précède mkdir. Une interruption ne réémet pas l’effet.
    with transaction.atomic():
        existing=Project.objects.select_for_update().filter(pk=identity).first()
        if existing:
            require(existing.creation_request_id==request_id and existing.name==name and existing.owner_uid==user.pw_uid and existing.owner_gid==group.gr_gid,'project-already-exists')
            require(existing.creation_state=='READY','project-creation-needs-reconciliation')
            require(path.is_dir() and path.resolve()==path,'project-directory-missing')
            return existing,False
        from .project_ids import valid
        identifier=folder if valid(folder) else None
        require(identifier is None or not Project.objects.filter(Q(identifier=identifier)|Q(pk=identifier)).exists(),'project-identifier-conflict')
        project=Project.objects.create(identifier=identifier,pk=identity,name=name,root=str(path),owner_uid=user.pw_uid,owner_gid=group.gr_gid,creation_state='CREATING',creation_request_id=request_id,web_creator=actor if actor.agent=='web' else None)
    parent=None;directory=None
    try:
        parent=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        require(root.resolve()==root,'projects-root-invalid',400)
        os.mkdir(path.name,mode=0o770,dir_fd=parent)
        directory=os.open(path.name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent)
        os.fchown(directory,user.pw_uid,group.gr_gid);os.fchmod(directory,0o2770);os.fsync(parent)
        values={'PROJECT_NAME':name}
        if identifier:values={'PROJECT_ID':identifier,**values}
        content=initialize_version_policy(''.join(
            f'{key}={json.dumps(value,ensure_ascii=False)}\n' for key,value in values.items()
        ).encode('utf-8'))
        file_operation(project,{'op':'env-write','digest':'missing','content':base64.b64encode(content).decode('ascii')})
        with transaction.atomic():
            project=Project.objects.select_for_update().get(pk=identity)
            project.public_metadata=synchronize(project.pk,include_forges=False,include_git=False)
            project.creation_state='READY';project.save(update_fields=['creation_state']);actor.projects.add(project)
            if project.web_creator_id:
                reconcile_project(project.pk)
            refresh_project_when_ready(project.pk)
        try:
            reconcile_templates(project.pk, generic_revisions())
        except (OSError, ValueError, RuntimeError, Refused):
            # La surveillance réessaie si le modèle ou le dossier est provisoirement indisponible.
            pass
        return project,True
    except (OSError,Refused) as error:
        Project.objects.filter(pk=identity).update(creation_state='FAILED')
        code='project-folder-exists' if isinstance(error,FileExistsError) else error.code if isinstance(error,Refused) else 'project-directory-creation-failed'
        raise Refused(code,409) from error
    finally:
        if directory is not None:os.close(directory)
        if parent is not None:os.close(parent)


def add_existing_project(actor,project_path):
    require(actor.role=='admin','administrator-required',403)
    _,user,group=project_settings()
    require(isinstance(project_path,str) and project_path and len(project_path)<=1500 and not any(c in project_path for c in '\r\n\0'),'project-path-invalid',400)
    path=Path(project_path)
    require(path.is_absolute() and path!=Path('/') and path.is_dir() and path.resolve()==path,'project-path-invalid',400)
    from .os_access import accessible
    require(accessible(path,user.pw_uid,os.R_OK|os.X_OK),'projects-root-not-accessible',400)
    from .project_ids import identifier_for_root
    identifier=identifier_for_root(path);require(bool(identifier),'project-identifier-invalid',400)
    identity=hashlib.sha256(str(path).encode()).hexdigest()
    with transaction.atomic():
        existing=Project.objects.select_for_update().filter(root=str(path)).first()
        if existing:
            require(existing.creation_state=='READY','project-creation-needs-reconciliation')
            actor.projects.add(existing);return existing,False
        require(not Project.objects.filter(Q(identifier=identifier)|Q(pk=identifier)|Q(pk=identity)).exists(),'project-identifier-conflict',409)
        project=Project.objects.create(pk=identity,identifier=identifier,name=path.name[:120],root=str(path),owner_uid=user.pw_uid,owner_gid=group.gr_gid,creation_state='READY')
        actor.projects.add(project)
    from .project_metadata import synchronize
    from .project_progression import refresh_project_when_ready
    synchronize(project.pk)
    refresh_project_when_ready(project.pk)
    return project,True


def browse_directories(project_path=''):
    import json,subprocess,sys
    default_root,user,_=project_settings()
    require(isinstance(project_path,str) and len(project_path)<=1500 and not any(c in project_path for c in '\r\n\0'),'project-path-invalid',400)
    path=Path(project_path) if project_path else default_root
    require(path.is_absolute() and path.is_dir() and path.resolve()==path,'project-path-invalid',400)
    script='''import json,os,sys
p=sys.argv[1];items=[]
with os.scandir(p) as entries:
 for entry in entries:
  if entry.is_dir(follow_symlinks=False) and not any(ord(c)<32 for c in entry.name):items.append(entry.name)
  if len(items)>1000:break
items.sort(key=str.casefold)
print(json.dumps({'directories':items[:1000],'truncated':len(items)>1000}))
'''
    options={'user':user.pw_uid,'group':user.pw_gid,'extra_groups':os.getgrouplist(user.pw_name,user.pw_gid)} if os.geteuid()==0 else {}
    require(os.geteuid() in (0,user.pw_uid),'projects-root-not-accessible',403)
    try:result=subprocess.run([sys.executable,'-c',script,str(path)],text=True,capture_output=True,timeout=10,cwd='/',env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'},**options)
    except (OSError,subprocess.TimeoutExpired):raise Refused('project-directory-unavailable',409) from None
    require(result.returncode==0,'project-directory-unavailable',409)
    try:data=json.loads(result.stdout)
    except ValueError:raise Refused('project-directory-unavailable',409) from None
    return {'path':str(path),'parent':str(path.parent) if path!=Path('/') else '',**data}
