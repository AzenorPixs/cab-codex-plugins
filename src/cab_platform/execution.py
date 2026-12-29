"""Workers d’exécution : intention durable, prévol, effet unique, reçu corrélé."""
import json
import logging
import os
from pathlib import Path
import pwd
import selectors
import signal
import subprocess
import sys
import tempfile
import time
import httpx
from django.db import connections,DatabaseError
from django.utils import timezone
from .core import commands
from .core.models import Lease,Operation,Run
from .logging import redact
from .paths import STATE,atomic_json,private_dir,read_json
from .workshops import workshop
log=logging.getLogger('cab.execution')

class BeforeEffect(Exception):pass

def child(packet,uid,timeout=30):
    user=pwd.getpwuid(uid);env={**os.environ,'HOME':user.pw_dir,'USER':user.pw_name,'LOGNAME':user.pw_name,'PYTHONDONTWRITEBYTECODE':'1'}
    # Aucune variable de configuration privée du service n’est transmise.
    env={k:v for k,v in env.items() if not k.startswith(('CAB_DATABASE','CAB_POSTGRES','CAB_ADMIN','ELECTRIC_'))}
    options={}
    if os.getuid()==0:options={'user':uid,'group':user.pw_gid,'extra_groups':os.getgrouplist(user.pw_name,user.pw_gid)}
    p=subprocess.run([sys.executable,'-m','cab_platform.execution_child'],input=json.dumps(packet),env=env,text=True,capture_output=True,timeout=timeout,**options)
    try:result=json.loads(p.stdout)
    except ValueError:raise BeforeEffect('execution-helper-unavailable') from None
    if p.returncode or not result.get('ok'):raise BeforeEffect(result.get('error','execution-helper-failed'))
    return result['result']

def describe(run,profile):
    if profile.get('kind') == 'unix':
        from .docker_test_bank import IDENTIFIER, QualificationError, bench_id, target
        commands.require(set(profile) == {'id', 'kind', 'resource_key', 'docker_bank'}
                         and isinstance(profile['id'], str) and IDENTIFIER.fullmatch(profile['id']),
                         'docker-bank-profile-invalid', 400)
        try:
            name = bench_id(profile['resource_key'])
            commands.require(name == profile['docker_bank'], 'docker-bank-profile-divergent', 403)
            config = target(name)
            commands.require(config['mode'] in ('rootless', 'shared'), 'docker-bank-mode-unavailable')
            try:
                info = Path(config['socket']).lstat()
            except OSError:
                raise commands.Refused('docker-bank-socket-unavailable', 409) from None
            import stat
            commands.require(stat.S_ISSOCK(info.st_mode)
                             and not info.st_mode & 0o002, 'docker-bank-socket-unsafe')
            if config['mode']=='rootless':
                commands.require(info.st_uid not in (0,run.actor.uid) and not info.st_mode & 0o020,
                                 'docker-bank-socket-unsafe')
            else:
                commands.require(info.st_uid==0,'docker-bank-socket-unsafe')
            fingerprint = commands.digest([name, config])
        except QualificationError as error:
            raise commands.Refused(str(error), 409) from None
        return {'profile': {**profile, 'connection_fingerprint': fingerprint},
                'credential_values_exposed': False}
    return child({'action':'describe','directory':run.project.root,'profile':profile},run.actor.uid)

def _local_prepare(op, *, deployment=None):
    r=op.run
    from .git_workspaces import source_project
    workspace = source_project(r).root
    writes=commands.operation_write_paths(r,op.request)
    testing=not writes
    p=workshop(r,testing=testing)
    args={'request_id':op.request_id,'run_id':r.run_id,'reservation_version':r.generation,'session_id':r.session_id,'change_id':r.change,'directory':workspace,'argv':op.request['argv'],'timeout_ms':op.request.get('timeout_ms',120000)}
    return _sandbox_for(r, args, p, writes, deployment=deployment),p


def _sandbox_for(r, args, p, writes, *, deployment=None):
    roots=r.mandate.get('runtime_roots',[])
    directory = args['directory']
    grant={'status':'AUTHORIZED_ATELIER','directory':directory,'atelier':str(p),'runtimeRoots':roots}
    if writes:
        grant['autonomy']={'protocol':'autonomous-change-v1','mandateId':r.mandate.get('mandate_id',r.run_id),
                           'paths':[str(Path(directory)/path) for path in writes]}
    else:
        grant.update(projectReadOnly=True,testWorkspace=True)
    if deployment:
        grant['testDeployment']=deployment
    result=child({'action':'sandbox','args':args,'grant':grant},r.actor.uid)
    return result['argv']


def build_ted_web(run, target, build_id):
    """Construit le frontend comme le paquet, sous l’UID et l’isolation du RUN."""
    project = Path(run.project.root)
    directory = Path(target)
    node = '/usr/bin/node'
    project_dependencies = project / 'frontend/node_modules'
    vite = project_dependencies / 'vite/bin/vite.js'
    dependencies = directory / 'frontend/node_modules'
    timeout = 120000
    commands.require(vite.is_file() and os.access(node, os.X_OK), 'ted-package-web-tool-unavailable')
    commands.require(dependencies.is_symlink() and os.readlink(dependencies) == str(project_dependencies),
                     'ted-package-frontend-dependencies-changed')
    argv = [node, str(vite), 'build', str(directory / 'frontend'), '--outDir',
            str(directory.parent / ('.ted-build-' + build_id)), '--emptyOutDir']
    args = {'request_id': 'ted-web-' + build_id, 'run_id': run.run_id,
            'reservation_version': run.generation, 'session_id': run.session_id,
            'change_id': run.change, 'directory': run.project.root, 'argv': argv,
            'timeout_ms': timeout}
    try:
        sandbox = _sandbox_for(run, args, directory.parent, [], deployment=target)
        state, exit_code, _ = _bounded_process(sandbox, run.actor.uid, timeout)
    except (BeforeEffect, OSError, subprocess.SubprocessError) as error:
        raise commands.Refused('ted-package-web-build-unavailable', 409) from error
    commands.require(state == 'COMPLETED' and exit_code == 0, 'ted-package-web-build-failed')

def _web_input_process(code, path, inputs, uid, *, archive, reading, dependencies=None):
    account = pwd.getpwuid(uid)
    identity = {}
    if os.getuid() == 0:
        identity = {'user': uid, 'group': account.pw_gid,
                    'extra_groups': os.getgrouplist(account.pw_name, account.pw_gid)}
    argv = [sys.executable, '-I', '-B', '-c', code, str(Path(__file__).parents[1]),
            str(path), json.dumps(inputs), json.dumps(dependencies or {})]
    streams = {'stdout': archive, 'stdin': subprocess.DEVNULL} if reading else {
        'stdin': archive, 'stdout': subprocess.DEVNULL}
    subprocess.run(argv, check=True, timeout=30, cwd='/', **streams,
                   stderr=subprocess.DEVNULL, env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}, **identity)


def prepare_active_web(run, source, target, inputs, dependencies):
    """Transfère les entrées publiques dans l’atelier sans changer leur accès source."""
    prologue = ("import json, sys; from pathlib import Path; "
                "sys.path.insert(0, sys.argv[1]); from cab_platform import ted_web; ")
    gather = prologue + """
try:
    ted_web.pack_inputs(Path(sys.argv[2]), json.loads(sys.argv[3]), sys.stdout.buffer)
except PermissionError:
    raise SystemExit(77)
"""
    install = prologue + ("ted_web.unpack_inputs(Path(sys.argv[2]), json.loads(sys.argv[3]), "
                          "json.loads(sys.argv[4]), sys.stdin.buffer)")
    actor_uid = run.actor.uid
    owner_uid = run.project.owner_uid
    try:
        with tempfile.TemporaryFile(dir=target.parent) as archive:
            try:
                _web_input_process(gather, source, inputs, actor_uid, archive=archive, reading=True)
            except subprocess.CalledProcessError as error:
                if error.returncode != 77 or owner_uid in (0, actor_uid):
                    raise
                archive.seek(0)
                archive.truncate()
                _web_input_process(gather, source, inputs, owner_uid, archive=archive, reading=True)
            archive.seek(0)
            _web_input_process(install, target, inputs, run.actor.uid, archive=archive,
                               reading=False, dependencies=dependencies)
    except (OSError, KeyError, subprocess.SubprocessError) as error:
        raise commands.Refused('ted-web-source-copy-failed', 409) from error


def build_active_web(run, workshop, source, output, argv):
    """Construit les ressources sous l’UID du RUN dans l’isolation existante."""
    substitutions = {'{source}': str(source), '{output}': str(output), '{project}': run.project.root}
    from .ted_web import public_input

    def substitute(argument):
        for token in ('{source}', '{project}'):
            if argument.startswith(token + '/'):
                path = argument.removeprefix(token + '/')
                if token == '{source}':
                    public_input(path)
                return str(Path(substitutions[token]) / path)
        return substitutions.get(argument, argument)

    argv = [substitute(argument) for argument in argv]
    timeout = 120000
    args = {'request_id': 'ted-web-' + output.name, 'run_id': run.run_id,
            'reservation_version': run.generation, 'session_id': run.session_id,
            'change_id': run.change, 'directory': run.project.root, 'argv': argv,
            'timeout_ms': timeout}
    try:
        sandbox = _sandbox_for(run, args, workshop, [], deployment=str(source))
        state, exit_code, _ = _bounded_process(sandbox, run.actor.uid, timeout)
    except (BeforeEffect, OSError, subprocess.SubprocessError) as error:
        raise commands.Refused('ted-web-build-unavailable', 409) from error
    commands.require(state == 'COMPLETED' and exit_code == 0, 'ted-web-build-failed')


def _bounded_process(argv,uid,timeout_ms,on_start=None,cwd=None):
    user=pwd.getpwuid(uid);options={}
    if os.getuid()==0:options={'user':uid,'group':user.pw_gid,'extra_groups':os.getgrouplist(user.pw_name,user.pw_gid)}
    env={'PATH':'/usr/bin:/bin','HOME':user.pw_dir,'LANG':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1'}
    try:
        process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,start_new_session=True,cwd=cwd,**options)
    except FileNotFoundError:
        return 'FAILED_TO_START', None, 'Exécutable introuvable ; aucun processus de contrôle démarré.'
    data=bytearray();deadline=time.monotonic()+timeout_ms/1000;state='COMPLETED';selector=selectors.DefaultSelector();selector.register(process.stdout,selectors.EVENT_READ)
    stopped=False;drain_deadline=None
    def stop_once():
        nonlocal stopped,drain_deadline
        if stopped:return
        if process.poll() is None:
            try:os.killpg(process.pid,signal.SIGKILL)
            except ProcessLookupError:
                if process.poll() is None:raise
        stopped=True;drain_deadline=time.monotonic()+5
    try:
        if on_start:on_start(process)
        while selector.get_map():
            now=time.monotonic()
            if not stopped and now>deadline:state='TIMED_OUT';stop_once()
            if stopped and now>drain_deadline:state='UNKNOWN';break
            for key,_ in selector.select(.1):
                part=os.read(key.fd,65536)
                if not part:selector.unregister(key.fileobj);continue
                if len(data)+len(part)>1024*1024:
                    data.extend(part[:max(0,1024*1024-len(data))]);state='TIMED_OUT';stop_once()
                else:data.extend(part)
        try:exit_code=process.wait(timeout=5)
        except subprocess.TimeoutExpired:state='UNKNOWN';exit_code=None
        return state,exit_code,redact(data.decode('utf-8',errors='replace'),limit=1024*1024)
    except BaseException:
        stop_once()
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:log.warning('execution stop not confirmed',extra={'code':'executor-stop-unconfirmed'})
        raise
    finally:selector.close();process.stdout.close()


def _external_prepare(op,status=False, *, docker_profile=None, docker_lease=None):
    r=op.run
    profile=dict(docker_profile or r.mandate['external_adapters'][op.request['adapter_id']])
    target=profile.pop('target_fingerprint',None)
    key=profile['resource_key']
    bank=docker_lease or Lease.objects.filter(run=r,resource_id=key,state='HELD',operation__isnull=True).first()
    commands.require(bank is not None,'external-bank-required')
    if not status and op.request.get('phase') not in ('cleanup', 'verify-cleanup'):
        from .resource_reservations import live
        commands.require(live('lease',bank.pk).exists(),'reservation-expired',409)
    packet={'protocol':'cab-external-exec-v1','action':'status' if status else 'execute','job_id':commands.digest([r.project_id,r.run_id,op.request_id] if docker_profile else [r.run_id,op.request_id]),'input_digest':op.input_digest,'scope_digest':commands.digest([r.project.root,r.run_id]),'container':profile.get('container','unix'),'target_fingerprint':target}
    directory=r.project.root
    files=op.request.get('files',[])
    if docker_profile:
        from .docker_test_bank import recipe
        from .git_workspaces import source_project
        check=recipe(op.request['argv'])
        packet.update(docker_bank=profile['docker_bank'])
        files=[{'path': path} for path in check['files']]
        if profile['kind']=='unix':
            directory=source_project(r).root
            declared={k: v for k, v in profile.items() if k != 'connection_fingerprint'}
            commands.require(describe(r, declared)['profile']==profile,'docker-bank-profile-divergent')
    if not status:
        packet.update(argv=op.request['argv'],timeout_ms=op.request.get('timeout_ms',120000),
                      phase='test' if docker_profile else op.request.get('phase') or 'test')
    read_directory=directory
    if docker_profile and profile['kind']=='ssh':
        read_directory=source_project(r).root
    envelope={'action':'prepare-external','directory':directory,'profile':profile,'packet':packet,
              'files':files if not status else [],'files_directory':read_directory,
              'read_roots':[str(Path(read_directory)/v) for v in r.mandate['paths']]}
    result=child(envelope,r.actor.uid)
    return {'action':'external','directory':directory,'profile':profile,'packet':result['packet'],'timeout_ms':op.request.get('timeout_ms',120000)},bank


def _host_authorization(op):
    auth=op.request.get('host_authorization')
    if not auth:
        return
    from .core.models import Event, FinalizationPlan
    plan=FinalizationPlan.objects.get(run=op.run)
    check=next((item for item in plan.policy.get('checks',[]) if item['id']==auth.get('check_id')),None)
    commands.require(plan.digest==auth.get('policy_digest') and plan.digest==commands.digest(plan.policy)
                     and check and check['executor']==op.request['kind'] and check['argv']==op.request['argv']
                     and plan.check_revisions.get(check['id'],1)==auth.get('check_revision'),
                     'host-check-authorization-stale')
    commands.require(Event.objects.filter(run=op.run,kind='host-check-authorized',
                     data__request_id=op.request_id,data__input_digest=op.input_digest,
                     data__administrator=auth.get('administrator')).exists(),'host-check-authorization-missing')


def _docker_result(op, bank, prepared):
    from django.db import transaction
    from .docker_test_bank import QualificationError, browser_proof, qualify, recipe
    from .transports.external_runner import handle

    profile, packet = prepared['profile'], prepared['packet']
    if profile['kind']=='unix':
        identity={'container':'unix','fingerprint':profile['connection_fingerprint']}
        # La zone privée du broker n’est pas accessible en écriture au codeur.
        scratch=private_dir(Path('/tmp/cab')/'.docker-qualification')
        result=handle(packet,state_root=STATE/'docker-banks',identity=identity,
                      qualifier=qualify,scratch_root=scratch,engine_locks=STATE/'docker-engine-locks')
    else:
        result=child(prepared,op.run.actor.uid,timeout=op.request.get('timeout_ms',120000)/1000+120)['remote']
    if result.get('job_id')!=packet['job_id'] or result.get('input_digest')!=op.input_digest:
        return {'state':'UNKNOWN','error':'remote-receipt-unverified'}
    if result.get('status')=='REFUSED':
        error=result.get('errorCode','remote-preflight-refused')
        if result.get('noEffect') is True and error in (
                'REMOTE_INPUT_INVALID','REMOTE_IDENTITY_INVALID','REMOTE_TARGET_DIVERGENT'):
            refused = {'state':'FAILED_TO_START','error':error,'docker_cleanup_verified':True}
            cleaned = browser_proof({'status': 'FAILED_TO_START', 'dockerClean': True},
                                    recipe(op.request['argv']), 'cab-qual-' + packet['job_id'])
            if cleaned is not None:
                refused['browser_cleanup'] = cleaned
            return refused
        return {'state':'UNKNOWN','error':error}
    status=result.get('status')
    try:
        cleaned = browser_proof(result, recipe(op.request['argv']), 'cab-qual-' + packet['job_id'])
    except QualificationError as error:
        return {'state': 'UNKNOWN', 'error': str(error)}
    expected=[{'path': item['path'], 'sha256': item['sha256']} for item in packet['files']]
    if result.get('artifacts') != expected:
        return {'state':'UNKNOWN','error':'docker-bank-source-artifacts-divergent'}
    fields={'exit_code':result.get('exitCode'),'error':result.get('errorCode'),
            'target_fingerprint':result.get('target_fingerprint'),'platform':result.get('platform'),
            'artifacts':result.get('artifacts',[]),'workdir':result.get('workdir')}
    if status not in ('COMPLETED','FAILED_TO_START') or result.get('dockerClean') is not True:
        return {**fields,'state':'UNKNOWN','error':fields['error'] or 'docker-bank-result-unavailable'}
    with transaction.atomic():
        run=Run.objects.select_for_update().get(pk=op.run_id)
        adapter=run.mandate['external_adapters'][profile['id']]
        commands.require(adapter.get('target_fingerprint') in (None,fields['target_fingerprint']),
                         'external-target-divergent')
        adapter['target_fingerprint']=fields['target_fingerprint']
        run.save(update_fields=['mandate'])
    if cleaned is not None:
        fields['browser_cleanup'] = cleaned
    return {**fields,'state':status,'docker_cleanup_verified':True}

def execute_operation(operation_id):
    op=commands.claim_operation(operation_id)
    if op is None:return
    # Toujours recharger les relations dans ce thread.
    op=Operation.objects.select_related('run__project','run__actor').get(pk=op.pk)
    receipt={'request_id':op.request_id,'input_digest':op.input_digest,'source_revision':op.source_revision,'state':'FAILED_TO_START','exit_code':None,'output':'','started':timezone.now().isoformat(),'dispatched':False}
    issued=False
    ted_environment = op.request.get('ted_environment')
    ted_candidate = op.request.get('ted_candidate') is True
    docker_profile = None
    try:
        docker_profile=commands.docker_operation_profile(op.run,op.request)
        if docker_profile:
            bank=Lease.objects.filter(run=op.run,resource_id=docker_profile['resource_key'],
                                      state='HELD',operation__isnull=True).first()
            commands.require(bank is not None,'docker-bank-reservation-required')
            receipt.update(run_id=op.run.run_id,attempt=bank.stage_attempt or op.request_id,
                           generation=op.run.generation,resource=bank.resource_id,
                           fencing=bank.fencing,lease_id=bank.pk,
                           execution_environment='docker-bank')
            _host_authorization(op)
            prepared,_=_external_prepare(op,docker_profile=docker_profile,docker_lease=bank)
        elif op.request['kind']=='local':
            authorization=op.request.get('host_authorization')
            if ted_environment:
                from .ted_host import execution_target
                deployed=execution_target(op.run, ted_environment, candidate=ted_candidate)
                prepared,_=_local_prepare(op,deployment=deployed)
                receipt['execution_environment'] = 'ted-candidate' if ted_candidate else 'ted-host'
            else:
                _host_authorization(op)
                prepared,_=_local_prepare(op)
                if authorization:
                    receipt['execution_environment']='host-authorized'
        elif op.request['kind']=='external':prepared,bank=_external_prepare(op)
        elif op.request['kind']=='native':
            from .opencode import connection,session
            with connection(op.run.actor):pass
            if op.request['native_action']!='create':session(op.run)
        commands.require(commands.revision(op.run)==op.source_revision,'source-changed-before-effect')
        commands.dispatched(op.pk,op.dispatch_nonce);issued=True;receipt['dispatched']=True
        if docker_profile:
            receipt.update(_docker_result(op,bank,prepared))
        elif op.request['kind']=='local':
            def process_started(process):
                from .connector_process import identity
                receipt['executor']=identity(process.pid) or {'pid':process.pid,'exited_before_identity':True}
                receipt.setdefault('execution_environment','sandbox')
                try:
                    commands.event(op.run,'operation-process-started',{'operation_id':op.pk,'request_id':op.request_id,'executor':receipt['executor'],'environment':receipt['execution_environment']})
                except DatabaseError as error:
                    # Le processus est déjà lancé. Le reçu final reste la source de son résultat.
                    receipt['start_tracking_error'] = type(error).__name__
                    log.warning('local execution start tracking failed', extra={
                        'request_id':op.request_id, 'run_id':op.run.run_id, 'code':receipt['start_tracking_error'],
                    })
            state,exit_code,output=_bounded_process(prepared,op.run.actor.uid,op.request.get('timeout_ms',120000),on_start=process_started)
            receipt.update(state=state,exit_code=exit_code,output=output)
            if ted_environment:
                execution_target(op.run, ted_environment, candidate=ted_candidate)
                receipt['ted_environment'] = ted_environment
        elif op.request['kind']=='native':
            from .opencode import control
            result=control(op.run,op.request);receipt.update(state='COMPLETED',exit_code=0,native=result)
        else:
            result=child(prepared,op.run.actor.uid,timeout=op.request.get('timeout_ms',120000)/1000+40)['remote']
            receipt.update(resource=bank.resource_id,fencing=bank.fencing,lease_id=bank.pk)
            if result.get('job_id')!=prepared['packet']['job_id'] or result.get('input_digest')!=op.input_digest:
                receipt.update(state='UNKNOWN',error='remote-receipt-unverified')
            elif result.get('status')=='REFUSED' and result.get('noEffect') is True:
                receipt.update(state='FAILED_TO_START',error=result.get('errorCode','remote-preflight-refused'))
            elif result.get('status') in ['COMPLETED','TIMED_OUT','FAILED_TO_START','OUTPUT_LIMIT']:
                receipt.update(state='TIMED_OUT' if result['status']=='OUTPUT_LIMIT' else result['status'],exit_code=result.get('exitCode'),output=result.get('output',''),target_fingerprint=result.get('target_fingerprint'),artifacts=result.get('artifacts',[]),workdir=result.get('workdir'))
                if op.request.get('phase') in ('cleanup','verify-cleanup'):
                    receipt['workspace_clean'] = result.get('workspaceClean') is True
                with __import__('django.db',fromlist=['transaction']).transaction.atomic():
                    r=Run.objects.select_for_update().get(pk=op.run_id);adapter=r.mandate['external_adapters'][op.request['adapter_id']]
                    old=adapter.get('target_fingerprint');commands.require(old in (None,result.get('target_fingerprint')),'external-target-divergent')
                    adapter['target_fingerprint']=result.get('target_fingerprint');r.save()
            else:receipt.update(state='UNKNOWN',error='remote-result-unavailable')
    except (BeforeEffect,commands.Refused,DatabaseError,OSError,subprocess.SubprocessError,ValueError,httpx.HTTPError) as error:
        code=error.code if isinstance(error,commands.Refused) else str(error) if isinstance(error,BeforeEffect) else type(error).__name__
        receipt.update(state='UNKNOWN' if issued else 'FAILED_TO_START',error=code)
        if not issued and docker_profile and receipt.get('lease_id'):
            receipt['docker_cleanup_verified']=True
        log.warning('execution stopped',extra={'request_id':op.request_id,'run_id':op.run.run_id,'code':code})
    receipt['finished']=timezone.now().isoformat()
    spool=private_dir(STATE/'receipts')/(str(op.pk)+'.json')
    # Le reçu est d’abord fsync côté service ; une panne SQL après l’effet ne
    # perd pas sa preuve et ne déclenche jamais une seconde exécution.
    atomic_json(spool,{'operation_id':op.pk,'nonce':op.dispatch_nonce,'receipt':receipt})
    try:
        commands.complete(op.pk,op.dispatch_nonce,receipt);spool.unlink()
    finally:connections.close_all()

def recover_receipts():
    for path in sorted(private_dir(STATE/'receipts').glob('*.json')):
        saved=read_json(path)
        commands.require(path.name==str(saved['operation_id'])+'.json','receipt-spool-identity-invalid')
        commands.complete(saved['operation_id'],saved['nonce'],saved['receipt'])
        path.unlink()
