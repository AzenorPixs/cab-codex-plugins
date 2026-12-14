"""Point d’entrée installé et outils d’administration explicitement demandés."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import subprocess
import sys
from . import __version__
from .client import Client,ClientError

DESKTOP_SETUP = Path('/usr/lib/cab/plugins/cabd/skills/cabd/scripts/desktop_daemon.py')


def codex_desktop(step, username):
    """Réapplique CABD au compte déclaré ou vérifie le chat courant."""
    if not DESKTOP_SETUP.is_file():
        raise ClientError('codex-desktop-setup-missing')
    argv = ['/usr/bin/python3', '-B', str(DESKTOP_SETUP), step]
    if os.getuid() != 0:
        if username is not None:
            raise ClientError('codex-desktop-user-selection-requires-root')
        return subprocess.run(argv).returncode
    if step != 'install':
        raise ClientError('codex-desktop-check-requires-desktop-session')
    accounts = Client(admin=True).get('administration/agent-users', agent='codex_desktop')['users']
    eligible = []
    for account in accounts:
        if username is not None and username != account['username']:
            continue
        user = pwd.getpwnam(account['username'])
        if user.pw_uid > 0 and user.pw_dir == account['home']:
            eligible.append(user)
    if len(eligible) != 1:
        raise ClientError('codex-desktop-declared-user-required')
    user = eligible[0]
    return subprocess.run(
        argv,
        cwd='/',
        user=user.pw_uid,
        group=user.pw_gid,
        extra_groups=os.getgrouplist(user.pw_name, user.pw_gid),
        env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'},
    ).returncode


def open_export_folder(uri):
    """Ouvre le dossier autorisé dans la session graphique du compte courant."""
    match = re.fullmatch(r'cab-export-folder://open/([0-9a-f]{64})', uri)
    if not match or os.geteuid() == 0:
        raise ClientError('action-export-local-desktop-required')
    nautilus = Path('/usr/bin/nautilus')
    if not nautilus.is_file():
        raise ClientError('nautilus-unavailable')
    ticket = Client().call('actions/export/folder/redeem', {'token': match[1]})
    destination = Path(ticket['destination'])
    location = destination.as_uri()
    if ticket['private'] and not os.access(destination, os.R_OK | os.X_OK):
        location = 'admin' + location[4:]
    return subprocess.run([str(nautilus), '--new-window', location]).returncode


def main(argv=None):
    parser=argparse.ArgumentParser(prog='cab');parser.add_argument('--version',action='version',version=__version__)
    sub=parser.add_subparsers(dest='action',required=True)
    sub.add_parser('status')
    open_folder=sub.add_parser('open-export-folder')
    open_folder.add_argument('uri')
    sub.add_parser('finalize')
    sub.add_parser('update-worker')
    sub.add_parser('daemon-recovery')
    serve=sub.add_parser('serve');serve.add_argument('--port', type=int)
    mcp=sub.add_parser('mcp');mcp.add_argument('--agent',choices=['codex','codex-cli','opencode'],default='codex')
    worker=sub.add_parser('mcp-worker');worker.add_argument('--agent',choices=['codex','codex-cli','opencode'],default='codex')
    sub.add_parser('bootstrap-token')
    update_parser=sub.add_parser('update')
    update_parser.add_argument('--version',default='')
    update_parser.add_argument('--request-id')
    update_parser.add_argument('--timeout-ms',type=int,default=1800000)
    update_status=sub.add_parser('update-status')
    update_status.add_argument('--request-id',required=True)
    enroll=sub.add_parser('enroll');enroll.add_argument('--user',required=True);enroll.add_argument('--agent',required=True);enroll.add_argument('--role',choices=['coder','orchestrator','collector'],default='coder')
    call=sub.add_parser('call');call.add_argument('name');call.add_argument('--admin',action='store_true')
    prompt=sub.add_parser('prompt',help='Consulter un prompt du catalogue CAB')
    prompt.add_argument('code');prompt.add_argument('--project-root',type=Path,default=Path.cwd())
    prompt.add_argument('--change',help='Identifiant du change pour RCF ou RCFP.')
    native=sub.add_parser('native-source');native.add_argument('--project-id',required=True);native.add_argument('--session-id',default=os.environ.get('CODEX_THREAD_ID',''));native.add_argument('--codex-home',default=os.environ.get('CODEX_HOME',''))
    prepare=sub.add_parser('native-prepare');prepare.add_argument('--agent',choices=['codex','codex-cli'],required=True);prepare.add_argument('--user',required=True);prepare.add_argument('--binary',required=True)
    integrate=sub.add_parser('integrate');integrate.add_argument('agent',choices=['codex','codex-cli','opencode']);integrate.add_argument('--user',required=True);integrate.add_argument('--workspace')
    desktop=sub.add_parser('codex-desktop')
    desktop.add_argument('step',choices=['install','check'],nargs='?',default='install')
    desktop.add_argument('--user',help='Compte déclaré de Codex Desktop, pour une installation depuis root.')
    maintenance=sub.add_parser('maintenance');maintenance.add_argument('step',choices=['prepare','resume','cancel','verify']);maintenance.add_argument('--transaction',required=True)
    imp=sub.add_parser('import-legacy');imp.add_argument('manifest')
    backup=sub.add_parser('backup');backup.add_argument('--destination',required=True)
    sgs=sub.add_parser('sgs');sgs.add_argument('arguments',nargs=argparse.REMAINDER)
    statistics=sub.add_parser('statistics');statistics.add_argument('arguments',nargs=argparse.REMAINDER)
    args=parser.parse_args(argv)
    try:
        if args.action=='status':result=Client().get('health')
        elif args.action=='open-export-folder':return open_export_folder(args.uri)
        elif args.action=='serve':
            from .service import run
            run(args.port);return 0
        elif args.action=='mcp':
            os.environ['CAB_AGENT']=args.agent
            from .mcp_bridge import run
            run(args.agent);return 0
        elif args.action=='mcp-worker':
            from .mcp import run
            os.environ['CAB_AGENT']=args.agent
            startup=os.environ.pop('CAB_MCP_WORKER_STARTUP', '')
            if startup:
                print(json.dumps({'cab_worker_startup':startup,'version':__version__}),flush=True)
            run();return 0
        elif args.action=='bootstrap-token':
            if os.getuid()!=0:raise ClientError('root-administration-required')
            from .paths import secret
            print(secret('bootstrap-token'));return 0
        elif args.action in ('update','update-status'):
            from uuid import uuid4
            from .host_update_cli import request as request_update, status as update_status
            client=Client()
            if args.action=='update':
                result=request_update(client,args.request_id or 'CABU-'+uuid4().hex,args.version,args.timeout_ms)
            else:
                result=update_status(client,args.request_id)
            print(json.dumps(result,ensure_ascii=False,default=str))
            return 0 if result['state']=='OK' else 1 if result['state']=='FAILED' else 2
        elif args.action=='finalize':
            from .finalization import finalize
            result=finalize()
        elif args.action=='daemon-recovery':
            os.environ.setdefault('DJANGO_SETTINGS_MODULE','cab_platform.settings')
            import django;django.setup()
            from .component_recovery import recover_daemon
            recover_daemon();return 0
        elif args.action=='update-worker':
            os.environ.setdefault('DJANGO_SETTINGS_MODULE','cab_platform.settings')
            import django;django.setup()
            from .system_updates import worker
            result=worker()
        elif args.action=='enroll':
            if os.getuid()!=0:raise ClientError('root-administration-required')
            user=pwd.getpwnam(args.user);actor_id=args.agent+'-'+str(user.pw_uid)+'-'+args.role
            result=Client(admin=True).command('actor.enroll',{'id':actor_id,'uid':user.pw_uid,'agent':args.agent,'role':args.role})
            from .integration import write_profile
            target=write_profile(user,args.agent,{'actor_id':result['actor_id'],'token':result['token']})
            result={'actor_id':result['actor_id'],'profile':str(target),'token_exposed':False}
        elif args.action=='prompt':
            result=Client().get('prompts/resolve',code=args.code,project_root=str(args.project_root.resolve(strict=True)),
                                session_id=os.environ.get('CODEX_THREAD_ID', ''),
                                response_limit=16*1024*1024,
                                **({'change':args.change} if args.change is not None else {}))
        elif args.action=='call':
            cli_session_id = (
                os.environ.get('CODEX_THREAD_ID') if args.name == 'project.state.observe' else None
            )
            result = Client(admin=args.admin, cli_session_id=cli_session_id).command(args.name, json.load(sys.stdin))
        elif args.action=='native-prepare':
            from .native_setup import prepare
            result=prepare(args.agent,args.user,args.binary)
        elif args.action=='native-source':result=Client().command('native.locate',{'project_id':args.project_id,'session_id':args.session_id,'codex_home':args.codex_home})
        elif args.action=='integrate':
            from .integration import integrate
            result=integrate(args.agent,args.user,args.workspace)
        elif args.action=='codex-desktop':
            return codex_desktop(args.step,args.user)
        elif args.action=='maintenance':
            if args.step=='verify':
                from .maintenance import verify
                result=verify()
            else:
                result=Client(admin=True).command('maintenance.'+args.step,{'transaction_id':args.transaction,'evidence':{'administrator_uid':os.getuid()}})
                from .paths import STATE,atomic_json
                atomic_json(STATE/'maintenance-receipt.json',result)
        elif args.action=='import-legacy':
            if os.getuid()!=0:raise ClientError('root-administration-required')
            os.environ.setdefault('DJANGO_SETTINGS_MODULE','cab_platform.settings')
            import django;django.setup()
            from .migration import import_manifest
            result=import_manifest(Path(args.manifest))
        elif args.action=='backup':
            from .maintenance import backup
            result=backup(Path(args.destination))
        elif args.action in ('sgs','statistics'):
            from . import statistics_cli
            return statistics_cli.main(args.arguments,legacy=args.action=='sgs')
        print(json.dumps(result,ensure_ascii=False,default=str));return 0
    except (ClientError,OSError,ValueError,KeyError) as error:
        from .logging import redact
        payload = {'error': redact(str(error))}
        if isinstance(error, ClientError) and error.remediation:
            payload['remediation'] = redact(error.remediation)
        print(json.dumps(payload, ensure_ascii=False), file=sys.stderr)
        return 1

if __name__=='__main__':raise SystemExit(main())
