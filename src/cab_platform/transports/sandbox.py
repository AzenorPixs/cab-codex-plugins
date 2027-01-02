"""Exécutions libres de l'atelier : projet RO, espace propre RW, réseau isolé."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import time
from datetime import datetime, timezone

VERSION = "3.1.4"
LOCK = threading.RLock()
ACTIVE_PROCESSES={}
SECRET = re.compile(r"(?:\.env(?:\.|$)|\.(?:key|pem|p12|pfx|crt|cer|der)$|^(?:credentials|secrets)\.(?:json|yaml)$|^id_(?:rsa|ed25519)$|^(?:\.npmrc|\.pypirc|opencode\.password|\.netrc)$)")


class AtelierError(ValueError):
    pass


def ensure_project(workspace):
    project=Path(workspace)
    if not project.is_absolute() or project.resolve()!=project or not project.is_dir():raise AtelierError('atelier-project-invalid')
    root=project/'.cab-tests'
    if not root.exists():
        root.mkdir(mode=0o770)
        if root.stat().st_gid!=project.stat().st_gid:os.chown(root,-1,project.stat().st_gid)
        root.chmod(0o770|(project.stat().st_mode&0o2000))
    if root.resolve()!=root or not root.is_dir():raise AtelierError('atelier-root-invalid')
    return root


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def devops_resources(workspace):
    """Inventaire déclaratif seulement : aucun shell, variable ou secret hôte."""
    document=Path(workspace)/'DEVOPS.md'
    result={'source':'DEVOPS.md','sha256':None,'state':'absent','resources':[],'mounts':[],'binPaths':[]}
    try:
        fd=os.open(document,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    except FileNotFoundError:return result
    except OSError:
        result['state']='unavailable';return result
    try:
        before=os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_size>1024*1024:raise AtelierError('atelier-devops-document-invalid')
        data=os.read(fd,1024*1024+1);after=os.fstat(fd)
        if len(data)!=before.st_size or (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise AtelierError('atelier-devops-document-changed')
    finally:os.close(fd)
    try:text=data.decode('utf-8')
    except UnicodeDecodeError:raise AtelierError('atelier-devops-document-invalid') from None
    result.update(state='observed',sha256=hashlib.sha256(data).hexdigest())
    seen=set();mounts=set();bins=[];section=''
    private={'.ssh','.gnupg','.codex','.config','.git','.cab-tests','secrets','credentials'}
    def protected(path):
        if any(part in private or SECRET.search(part) for part in path.parts):return True
        if '.opencode' in path.parts:
            at=path.parts.index('.opencode')
            return len(path.parts)<=at+1 or path.parts[at+1]!='bin'
        return False
    broad={Path('/'),Path('/home'),Path('/root'),Path('/tmp'),Path('/var'),Path('/etc'),Path('/run'),Path('/proc'),Path('/sys'),Path('/dev')}
    def add_mount(source,destination):
        if source in broad or destination in broad or protected(source) or protected(destination):return False
        if source.is_dir() and source.parent==Path('/home'):return False
        if source==Path(workspace) or Path(workspace).is_relative_to(source):return False
        if destination.is_relative_to(Path('/usr')) or destination in (Path('/bin'),Path('/lib'),Path('/lib64')):return True
        pair=(str(source),str(destination))
        if pair not in mounts:
            mounts.add(pair);result['mounts'].append({'source':pair[0],'destination':pair[1]})
        return True
    for line in text.splitlines():
        heading=re.match(r'^#{1,6}\s+(.+)$',line)
        if heading:
            section=heading[1].strip()
            external=next((kind for pattern,kind in ((r'\bDocker\b','docker'),(r'\bLXC\b','lxc'),(r'PostgreSQL Serveur','database'),(r'\bTPM\b','device')) if re.search(pattern,section,re.I)),None)
            if external and ('external',external) not in seen:
                seen.add(('external',external));result['resources'].append({'kind':external,'state':'cab-access-required','route':'existing-cab-reservation-and-validation'})
            continue
        match=re.fullmatch(r'\s*[*-]\s+(?:(Interpréteur|Installation|Chemin)\s*:\s*)?(`?)(/[^`\r\n]+)\2\s*',line)
        if not match:continue
        literal=match[3].strip().replace('\\_','_')
        if len(literal)>4096 or '\x00' in literal or literal in seen:continue
        seen.add(literal)
        if len(seen)>256:raise AtelierError('atelier-devops-resource-limit')
        path=Path(literal)
        # Les titres/paragraphes ne sont pas des commandes ; les chemins privés
        # et les espaces qui permettraient de remonter à l'hôte restent exclus.
        if path in broad or protected(path) or re.search(r'Prompts|Configuration locale',section,re.I):
            result['resources'].append({'kind':'protected','state':'not-mounted'});continue
        try:
            target=path.resolve(strict=True);info=target.stat()
            if stat.S_ISSOCK(info.st_mode) or stat.S_ISCHR(info.st_mode) or stat.S_ISBLK(info.st_mode):
                result['resources'].append({'path':literal,'kind':'external','state':'cab-access-required','route':'existing-cab-reservation-and-validation'});continue
            if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)) or not os.access(target,os.R_OK):raise OSError()
        except (OSError,RuntimeError):
            result['resources'].append({'path':literal,'kind':'local','state':'unavailable'});continue
        if protected(target):
            result['resources'].append({'kind':'protected','state':'not-mounted'});continue
        if target.is_file() and not os.access(target,os.X_OK) and target.suffix not in {'.so','.a','.dll','.dylib'}:
            result['resources'].append({'path':literal,'kind':'data','state':'cab-access-required','route':'existing-cab-reservation-and-validation'});continue
        if target.is_dir() and not ((target/'bin').is_dir() or any(part in {'lib','lib64','include','site-packages','node_modules'} for part in target.parts)):
            result['resources'].append({'path':literal,'kind':'data','state':'cab-access-required','route':'existing-cab-reservation-and-validation'});continue
        roots=[]
        # bin et lib restent ensemble : CPython/Go/npm utilisent leurs voisins.
        for item in (path,target):
            if 'node_modules' in item.parts:
                prefix=Path(*item.parts[:item.parts.index('node_modules')+1])
            elif 'bin' in item.parts:
                at=item.parts.index('bin');prefix=Path(*item.parts[:at])
                if prefix.name in {'.opencode','.local'}:prefix=item.parent
            else:prefix=item
            roots.append((prefix.resolve(),prefix))
        previous_mounts=list(result['mounts']);previous_seen=set(mounts)
        accepted=all(add_mount(source,destination) for source,destination in roots)
        if not accepted:result['mounts']=previous_mounts;mounts=previous_seen
        if accepted and stat.S_ISREG(info.st_mode) and os.access(target,os.X_OK) and str(path.parent) not in bins:bins.append(str(path.parent))
        result['resources'].append({'path':literal,'kind':'local','state':'read-only' if accepted else 'not-mounted'})
    result['binPaths']=sorted(bins,key=lambda value:not Path(value).is_relative_to(Path(workspace)))
    return result


def mask_runtime(command,root):
    """Inspecte les noms et types seulement, jamais le contenu des secrets."""
    root=Path(root)
    if root.is_file():return
    for directory,dirs,files in os.walk(root,followlinks=False):
        for name in list(dirs):
            if name in {'.ssh','.gnupg','.config','.git','.codex','state','share','credentials','secrets'}:
                dirs.remove(name);path=str(Path(directory)/name)
                command += ['--tmpfs',path,'--remount-ro',path]
        for name in files:
            path=Path(directory)/name
            try:info=path.lstat()
            except FileNotFoundError:continue
            if SECRET.search(name) or stat.S_ISSOCK(info.st_mode):command += ['--ro-bind','/dev/null',str(path)]


def mask_workspace(command, workspace, view):
    """Masque les répertoires privés aux deux emplacements de lecture."""
    for directory,dirs,files in os.walk(workspace,followlinks=False):
        source=Path(directory)
        destination=view/source.relative_to(workspace)
        for name in list(dirs):
            if name in {".cab-tests",".git",".opencode",".codex",".cache","node_modules",".venv","venv","env","logs"}:
                dirs.remove(name)
                if name in {".git",".opencode",".codex"}:
                    path=str(destination/name)
                    command.extend(("--tmpfs",path,"--remount-ro",path))
        for name in files:
            if SECRET.search(name) or stat.S_ISSOCK((source/name).lstat().st_mode):
                command.extend(("--ro-bind","/dev/null",str(destination/name)))


def sandbox_identity(command,home):
    """Identité minimale synthétique, sans exposer les comptes/configs hôte."""
    files={'passwd':f'cab:x:{os.getuid()}:{os.getgid()}:atelier:{home}:/bin/sh\n',
           'group':f'cab:x:{os.getgid()}:\n','nsswitch.conf':'passwd: files\ngroup: files\nhosts: files\n',
           'hosts':'127.0.0.1 localhost\n::1 localhost\n','chromium-empty':''}
    for name,content in files.items():
        destination=home/('.cab-'+name)
        fd,candidate=tempfile.mkstemp(prefix='.cab-identity-',dir=home)
        try:
            with os.fdopen(fd,'w') as stream:stream.write(content);stream.flush();os.fchmod(stream.fileno(),0o770)
            os.replace(candidate,destination)
        finally:
            if os.path.exists(candidate):os.unlink(candidate)
        target='/etc/'+name if name!='chromium-empty' else '/etc/chromium.d/00-cab'
        command += ['--ro-bind',str(destination),target]


def validate_args(args):
    expected={"request_id","run_id","reservation_version","session_id","change_id","directory","argv"}
    if not isinstance(args,dict) or set(args)-{"timeout_ms","expected_revision"}!=expected:
        raise AtelierError("atelier-input-invalid")
    for key in ("request_id","run_id","session_id","change_id"):
        if not isinstance(args[key],str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,199}",args[key]):
            raise AtelierError("atelier-identity-invalid")
    if type(args["reservation_version"]) is not int or args["reservation_version"]<1:
        raise AtelierError("atelier-version-invalid")
    if not isinstance(args["directory"],str) or not Path(args["directory"]).is_absolute() or str(Path(args["directory"]).resolve())!=args["directory"]:
        raise AtelierError("atelier-project-invalid")
    if not isinstance(args["argv"],list) or not args["argv"] or any(not isinstance(v,str) or "\0" in v for v in args["argv"]):
        raise AtelierError("atelier-argv-invalid")
    if "expected_revision" in args and (not isinstance(args["expected_revision"],str) or not re.fullmatch(r"[a-f0-9]{64}",args["expected_revision"])):raise AtelierError("atelier-revision-invalid")
    timeout=args.get("timeout_ms",60000)
    if type(timeout) is not int or not 1<=timeout<=2147483647:raise AtelierError("atelier-timeout-invalid")


def canonical_runtime_roots(paths):
    if not isinstance(paths, list):
        raise AtelierError('atelier-runtime-root-invalid')
    try:
        if any(not isinstance(path, str) or '\0' in path or not Path(path).is_absolute() for path in paths):
            raise AtelierError('atelier-runtime-root-invalid')
        return [str(Path(path).resolve()) for path in paths]
    except (OSError, RuntimeError) as error:
        raise AtelierError('atelier-runtime-root-invalid') from error


def validate_runtime_roots(paths):
    if canonical_runtime_roots(paths) != paths:
        raise AtelierError('atelier-runtime-root-invalid')


def sandbox_command(args,grant):
    validate_args(args)
    workspace=Path(args["directory"])
    expected=Path(grant["atelier"])
    if set(grant)-{"autonomy","projectReadOnly","testWorkspace","testDeployment"}!={"status","directory","atelier","runtimeRoots"} or grant["status"]!="AUTHORIZED_ATELIER" or grant["directory"]!=str(workspace) or grant["atelier"]!=str(expected):
        raise AtelierError("atelier-grant-divergent")
    read_only=grant.get('projectReadOnly',False)
    testing=grant.get('testWorkspace',False)
    deployment=grant.get('testDeployment')
    if (type(read_only) is not bool or type(testing) is not bool
            or read_only and 'autonomy' in grant or testing and not read_only
            or deployment is not None and not testing):
        raise AtelierError('atelier-grant-divergent')
    if expected.resolve()!=expected or not expected.is_dir() or not (expected.is_relative_to(workspace/".cab-tests") or expected.is_relative_to(Path("/tmp/cab"))):raise AtelierError("atelier-path-unsafe")
    if testing and not expected.is_relative_to('/tmp/cab'):
        raise AtelierError('test-workshop-legacy-location')
    private_deployment = False
    if deployment is not None:
        target=Path(deployment)
        from ..ted_package import CANDIDATE
        renewed = re.fullmatch(re.escape(CANDIDATE) + r'-refresh-[a-f0-9]{32}', target.name)
        private_deployment = target.parent == expected and (target.name == CANDIDATE or renewed is not None)
        if (not target.is_absolute() or target==Path('/') or target.resolve()!=target
                or not target.is_dir() or expected.is_relative_to(target)
                or target.is_relative_to(expected) and not private_deployment):
            raise AtelierError('ted-test-deployment-unsafe')
    for name in (".tmp",".home"):
        path=expected/name
        path.mkdir(mode=0o770,exist_ok=True)
        if path.resolve()!=path or not path.is_dir():raise AtelierError("atelier-scratch-unsafe")
    binary=Path("/usr/bin/bwrap")
    if not binary.is_file() or not os.access(binary,os.X_OK):
        raise AtelierError("atelier-isolation-unavailable")
    command=[str(binary),"--unshare-all","--die-with-parent","--new-session","--clearenv"]
    for source in ("/usr","/bin","/lib","/lib64"):
        if Path(source).exists():command += ["--ro-bind",source,source]
    command += ["--proc","/proc","--dev","/dev","--dir","/etc"]
    command += ['--bind',str(expected/'.tmp'),'/tmp'] if testing else ['--tmpfs','/tmp']
    if Path('/etc/ld.so.cache').is_file():command += ["--ro-bind","/etc/ld.so.cache","/etc/ld.so.cache"]
    if Path('/etc/alternatives').is_dir():command += ['--ro-bind','/etc/alternatives','/etc/alternatives']
    runtime_roots=grant["runtimeRoots"]
    validate_runtime_roots(runtime_roots)
    for source in runtime_roots:
        if not os.access(source,os.R_OK|os.X_OK):raise AtelierError("atelier-runtime-root-unavailable")
        command += ["--ro-bind",source,source]
    command += ["--ro-bind",str(workspace),str(workspace)]
    if deployment is not None and target != workspace and not private_deployment:
        command += ['--ro-bind',deployment,deployment]
        mask_runtime(command,deployment)
    autonomy=grant.get('autonomy')
    if autonomy is not None:
        if (not isinstance(autonomy,dict) or set(autonomy)-{'executionKnown'}!={'protocol','mandateId','paths'}
                or autonomy['protocol']!='autonomous-change-v1' or not isinstance(autonomy['paths'],list)
                or not autonomy['paths']):raise AtelierError('atelier-autonomy-grant-invalid')
        for literal in autonomy['paths']:
            path=Path(literal)
            if (not path.is_absolute() or path.resolve()!=path or path==workspace
                    or not path.is_relative_to(workspace)
                    or any(part in {'.git','.opencode','.cab-tests','.codex'} or SECRET.search(part)
                           for part in path.relative_to(workspace).parts)):
                raise AtelierError('atelier-autonomy-path-invalid')
            # Une suppression cadrée est un état réel, pas un fichier à recréer.
            if not path.exists():continue
            candidates=[path]
            if path.is_dir():
                for directory,dirs,files in os.walk(path,followlinks=False):
                    candidates.extend(Path(directory)/name for name in [*dirs,*files])
            for candidate in candidates:
                info=candidate.lstat()
                if (stat.S_ISLNK(info.st_mode) or not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode))
                        or stat.S_ISREG(info.st_mode) and info.st_nlink!=1
                        or SECRET.search(candidate.name)):
                    raise AtelierError('atelier-autonomy-source-unsafe')
            command += ['--bind',literal,literal]
    resources=devops_resources(workspace)
    for mount in resources['mounts']:
        command += ['--ro-bind',mount['source'],mount['destination']]
    for mount in resources['mounts']:mask_runtime(command,mount['destination'])
    # Masquage par noms uniquement ; aucun secret n'est lu ou copié.
    mask_workspace(command,workspace,workspace)
    if deployment is not None and target == workspace and (workspace / '.git').is_file():
        command += ['--ro-bind', '/dev/null', str(workspace / '.git')]
    test_root=workspace/".cab-tests"
    if test_root.is_dir():command += ["--tmpfs",str(test_root)]
    if test_root.is_dir() and not expected.is_relative_to(test_root):command += ['--remount-ro',str(test_root)]
    command += ["--dir",str(expected),"--bind",str(expected),str(expected)]
    if private_deployment:
        command += ['--ro-bind',deployment,deployment]
        mask_runtime(command,deployment)
    if test_root.is_dir() and expected.is_relative_to(test_root):command += ['--remount-ro',str(test_root)]
    source_view=workspace
    if testing and deployment is None:
        source_view=expected/'sources'
        source_view.mkdir(mode=0o700,exist_ok=True)
        if source_view.resolve()!=source_view or not source_view.is_dir():
            raise AtelierError('atelier-test-source-view-unsafe')
        command.extend(('--ro-bind',str(workspace),str(source_view)))
        mask_workspace(command,workspace,source_view)
        if test_root.is_dir():
            target=str(source_view/'.cab-tests')
            command.extend(('--tmpfs',target,'--remount-ro',target))
    # Un alias dur vers un fichier hors atelier ne doit pas rendre son inode RW.
    links={}
    for directory,_dirs,files in os.walk(expected,followlinks=False):
        for name in files:
            path=Path(directory)/name
            try:info=path.lstat()
            except FileNotFoundError:continue
            if stat.S_ISREG(info.st_mode) and info.st_nlink>1:
                links.setdefault((info.st_dev,info.st_ino),[]).append((path,info.st_nlink))
    masked=[]
    for aliases in links.values():
        if max(count for _,count in aliases)>len(aliases):
            for path,_count in aliases:
                command += ['--ro-bind','/dev/null',str(path)];masked.append(str(path.relative_to(expected)))
    sandbox_identity(command,expected/'.home')
    # Les sockets Unix des navigateurs ont une limite de chemin courte. Cette
    # vue privée pointe uniquement vers le temporaire du RUN, jamais l'hôte.
    command += ['--bind',str(expected/'.tmp'),'/cab-tmp']
    fonts=Path('/etc/fonts')
    if fonts.is_dir() and os.access(fonts,os.R_OK|os.X_OK):
        command += ['--ro-bind',str(fonts),str(fonts)]
    search=":".join(dict.fromkeys([*resources['binPaths'],*(str(Path(root).parent if Path(root).is_file() else Path(root)/"bin") for root in runtime_roots)]))
    if deployment is not None:
        command += ['--setenv','CAB_TEST_DEPLOYMENT',deployment]
    cwd=source_view if deployment is None and (autonomy or read_only) else expected
    command += ["--setenv","PATH",(search+":" if search else "")+"/usr/bin:/bin",
                "--setenv","HOME",str(expected/".home"),"--setenv","TMPDIR","/cab-tmp",
                "--setenv","PYTHONDONTWRITEBYTECODE","1","--setenv","LANG","C.UTF-8","--setenv","USER","cab","--chdir",str(cwd),"--",*args["argv"]]
    return {'argv':command,'masked_shared_links':masked,'devops_resources':resources}


