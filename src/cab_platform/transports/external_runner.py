"""Fixed remote RPC runner. Stdin is data; the host never executes a caller shell."""
from __future__ import annotations
import base64
from contextlib import contextmanager, nullcontext
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import socket
import stat
import subprocess
import sys
import time
from datetime import datetime,timezone

VERSION='3.0.0'
PROTOCOL='cab-external-exec-v1'
LIMIT=1024*1024


def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def scrub(value):
    value=re.sub(r'-----BEGIN [^-]*PRIVATE KEY-----.*?-----END [^-]*PRIVATE KEY-----','[REDACTED]',value,flags=re.S)
    value=re.sub(r'(?i)((?:password|api[_-]?key|access[_-]?token|refresh[_-]?token|token|secret)\s*[=:]\s*)[^\s,;]+',r'\1[REDACTED]',value)
    return re.sub(r'(?:gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{24,})','[REDACTED]',value)
def target_identity():
    kind='docker' if Path('/.dockerenv').is_file() else ''
    try:
        declared=Path('/run/systemd/container').read_text().strip()
        if declared:kind=declared
    except FileNotFoundError:pass
    machine=Path('/etc/machine-id').read_text().strip() if Path('/etc/machine-id').is_file() else ''
    return {'container':kind,'fingerprint':digest([kind,socket.gethostname(),os.getuid(),machine])}
def set_new_directory_mode(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fchmod(fd,0o770)
    finally:os.close(fd)

def private_directory(path):
    path=Path(path)
    try:path.mkdir(mode=0o770);set_new_directory_mode(path)
    except FileExistsError:pass
    info=path.lstat()
    if not stat.S_ISDIR(info.st_mode) or path.resolve()!=path:raise ValueError('REMOTE_STATE_UNSAFE')
    return path

def atomic(path,value):
    candidate=path.with_name(path.name+'.candidate')
    fd=os.open(candidate,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o770)
    try:
        os.fchmod(fd,0o770)
        with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False);f.flush();os.fsync(f.fileno())
        os.replace(candidate,path)
    finally:
        if candidate.exists():candidate.unlink()
def load(path):
    try:fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    except FileNotFoundError:return None
    with os.fdopen(fd,'r',encoding='utf-8') as f:
        info=os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_size>2*LIMIT:raise ValueError('REMOTE_RECEIPT_UNSAFE')
        return json.load(f)

def test_command(argv, work):
    wrapper=Path('/usr/bin/bwrap')
    if not wrapper.is_file() or not os.access(wrapper,os.X_OK):
        raise ValueError('REMOTE_TEST_ISOLATION_UNAVAILABLE')
    command=[str(wrapper),'--unshare-all','--die-with-parent','--new-session','--clearenv']
    for path in ('/usr','/bin','/lib','/lib64','/etc/ld.so.cache'):
        if Path(path).exists():
            command.extend(('--ro-bind',path,path))
    command.extend(('--proc','/proc','--dev','/dev','--bind',str(work),'/tmp',
                    '--setenv','TMPDIR','/tmp','--setenv','HOME','/tmp',
                    '--setenv','PATH','/usr/local/bin:/usr/bin:/bin',
                    '--setenv','LANG','C.UTF-8','--chdir','/tmp','--'))
    return [*command,*argv]

def clean_test_workspace(scope, receipts):
    for record in receipts.glob('*.json'):
        if load(record).get('status') in ('INTENT','RUNNING','UNKNOWN'):
            raise ValueError('REMOTE_TEST_CLEANUP_UNCONFIRMED')
    if not shutil.rmtree.avoids_symlink_attacks:
        raise ValueError('REMOTE_TEST_CLEANUP_UNCONFIRMED')
    for entry in scope.iterdir():
        if (re.fullmatch(r'[0-9a-f]{64}\.work',entry.name) is None or entry.is_symlink()
                or not entry.is_dir() or entry.stat().st_uid!=os.getuid()):
            raise ValueError('REMOTE_TEST_CLEANUP_UNCONFIRMED')
        shutil.rmtree(entry)
    if any(scope.iterdir()):
        raise ValueError('REMOTE_TEST_CLEANUP_UNCONFIRMED')

@contextmanager
def execution_lock(scope):
    fd=os.open(scope/'.execution.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        info=os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_uid!=os.getuid():
            raise ValueError('REMOTE_STATE_UNSAFE')
        fcntl.flock(fd,fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)

def handle(p,*,state_root=None,identity=None,qualifier=None,scratch_root=None,engine_locks=None):
    if not isinstance(p,dict) or p.get('protocol')!=PROTOCOL or p.get('action') not in ('execute','status'):raise ValueError('REMOTE_INPUT_INVALID')
    for name in ('job_id','input_digest','scope_digest'):
        if not isinstance(p.get(name),str) or not re.fullmatch('[a-f0-9]{64}',p[name]):raise ValueError('REMOTE_IDENTITY_INVALID')
    identity=identity or target_identity()
    if identity['container']!=p.get('container') or p.get('target_fingerprint') not in (None,identity['fingerprint']):raise ValueError('REMOTE_TARGET_DIVERGENT')
    root=Path(state_root) if state_root else Path('/var/tmp')/('cab-external-'+str(os.getuid()))
    if p['action']=='status' and not root.exists():return {'found':False,'target_fingerprint':identity['fingerprint']}
    root=private_directory(root);scope=private_directory(root/p['scope_digest']);receipt=scope/(p['job_id']+'.json')
    with (execution_lock(scope) if p['action']=='execute' else nullcontext()):
        return handle_scoped(p,scope,receipt,identity,qualifier=qualifier,scratch_root=scratch_root,
                             engine_locks=engine_locks)

def handle_scoped(p,scope,receipt,identity,*,qualifier=None,scratch_root=None,engine_locks=None):
    previous=load(receipt)
    if previous:
        if previous['input_digest']!=p['input_digest']:raise ValueError('REMOTE_REQUEST_CONFLICT')
        return {'found':True,**previous}
    if p['action']=='status':return {'found':False,'target_fingerprint':identity['fingerprint']}
    argv=p.get('argv');timeout=p.get('timeout_ms',120000)
    if not isinstance(argv,list) or not argv or any(not isinstance(a,str) or '\0' in a for a in argv) or type(timeout) is not int or not 1<=timeout<=2147483647:raise ValueError('REMOTE_COMMAND_INVALID')
    phase=p.get('phase')
    docker_bank=p.get('docker_bank')
    if docker_bank and (qualifier is None or phase != 'test'):
        raise ValueError('REMOTE_DOCKER_QUALIFICATION_UNAVAILABLE')
    if phase is None:
        work=private_directory(scope/(p['job_id']+'.work'))
    else:
        scratch=private_directory(scratch_root or Path('/tmp')/('cab-external-test-'+str(os.getuid())))
        if scratch.stat().st_uid!=os.getuid() or scratch.stat().st_mode & 0o007:
            raise ValueError('REMOTE_STATE_UNSAFE')
        namespace=('docker-'+p['job_id']) if docker_bank else p['scope_digest']
        test_scope=private_directory(scratch/namespace)
        work=private_directory(test_scope/(p['job_id']+'.work'))
        if not docker_bank:
            argv=test_command(argv,work)
    files=p.get('files',[])
    if not isinstance(files,list) or len(files)>128:raise ValueError('REMOTE_ARTIFACT_INVALID')
    artifacts=[];size=0
    for item in files:
        path=Path(item['path']);data=base64.b64decode(item['data'],validate=True);size+=len(data)
        if path.is_absolute() or str(path)!=item['path'] or any(x in ('.','..') for x in path.parts) or size>16*LIMIT or hashlib.sha256(data).hexdigest()!=item['sha256']:raise ValueError('REMOTE_ARTIFACT_INVALID')
        target=work/path
        parent=work
        for component in path.parts[:-1]:
            parent=parent/component
            try:parent.mkdir(mode=0o770);set_new_directory_mode(parent)
            except FileExistsError:pass
        if target.parent.resolve()!=target.parent or target.exists() or target.is_symlink():raise ValueError('REMOTE_ARTIFACT_UNSAFE')
        fd=os.open(target,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o770)
        os.fchmod(fd,0o770)
        with os.fdopen(fd,'wb') as f:f.write(data)
        artifacts.append({'path':str(path),'sha256':item['sha256']})
    value={'protocol':PROTOCOL,'job_id':p['job_id'],'input_digest':p['input_digest'],'status':'INTENT','target_fingerprint':identity['fingerprint'],
           'startedAt':datetime.now(timezone.utc).isoformat(),'artifacts':artifacts,'workdir':str(work)}
    atomic(receipt,value)
    if docker_bank:
        client = private_directory(scope/(p['job_id']+'.docker'))
        result = qualifier(docker_bank, p['job_id'], argv, work, timeout, client,
                           engine_locks or scope.parent/'docker-engine-locks')
        if result.get('dockerClean') is True:
            try:
                shutil.rmtree(client)
                shutil.rmtree(work)
                test_scope.rmdir()
            except OSError:
                result.update(status='UNKNOWN', dockerClean=False,
                              errorCode='docker-bank-workspace-cleanup-unverified')
        value.update(result, finishedAt=datetime.now(timezone.utc).isoformat())
        atomic(receipt,value)
        return {'found':True,**value}
    output=bytearray();status='COMPLETED';exit_code=None;process=None
    try:
        process=subprocess.Popen(argv,cwd=work,env={'PATH':'/usr/local/bin:/usr/bin:/bin','HOME':str(work),'LANG':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1'},
          stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,start_new_session=True)
        value.update(status='RUNNING',pid=process.pid);atomic(receipt,value)
        deadline=time.monotonic()+timeout/1000
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout,selectors.EVENT_READ)
            while selector.get_map():
                if time.monotonic()>deadline or len(output)>LIMIT:
                    try:os.killpg(process.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    status='TIMED_OUT' if len(output)<=LIMIT else 'OUTPUT_LIMIT';break
                for key,_ in selector.select(min(0.2,max(0,deadline-time.monotonic()))):
                    chunk=os.read(key.fileobj.fileno(),65536)
                    if not chunk:selector.unregister(key.fileobj)
                    else:output.extend(chunk)
        process.stdout.close();exit_code=process.wait(timeout=5)
    except OSError:status='UNKNOWN' if process is not None else 'FAILED_TO_START'
    value.update(status=status,exitCode=exit_code,output=scrub(bytes(output[:LIMIT]).decode('utf-8',errors='replace')),outputTruncated=len(output)>LIMIT,
                 finishedAt=datetime.now(timezone.utc).isoformat())
    atomic(receipt,value)
    if phase in ('cleanup','verify-cleanup') and status=='COMPLETED' and exit_code==0:
        try:
            if phase=='cleanup':
                clean_test_workspace(test_scope,scope)
            else:
                # La vérification crée sa propre aire temporaire et la retire.
                shutil.rmtree(work)
                if any(test_scope.iterdir()):
                    raise ValueError('REMOTE_TEST_CLEANUP_UNCONFIRMED')
                test_scope.rmdir()
            value['workspaceClean']=True
        except (OSError,ValueError):
            value.update(status='COMPLETED',exitCode=1,workspaceClean=False)
        atomic(receipt,value)
    return {'found':True,**value}

def main():
    os.umask(0o007)
    p=None
    try:
        p=json.loads(sys.stdin.read(24*LIMIT));result=handle(p,qualifier=globals().get('docker_qualifier'))
    except (ValueError,KeyError,TypeError,OSError) as error:
        code=str(error);closed={'REMOTE_INPUT_INVALID','REMOTE_IDENTITY_INVALID','REMOTE_TARGET_DIVERGENT','REMOTE_STATE_UNSAFE','REMOTE_RECEIPT_UNSAFE','REMOTE_REQUEST_CONFLICT','REMOTE_COMMAND_INVALID','REMOTE_ARTIFACT_INVALID','REMOTE_ARTIFACT_UNSAFE','REMOTE_TEST_ISOLATION_UNAVAILABLE','REMOTE_DOCKER_QUALIFICATION_UNAVAILABLE'}
        result={'status':'REFUSED','errorCode':code if code in closed else 'REMOTE_EXECUTION_REFUSED'}
        if isinstance(p,dict):result.update(job_id=p.get('job_id'),input_digest=p.get('input_digest'),noEffect=code in closed)
    sys.stdout.write(json.dumps(result,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
