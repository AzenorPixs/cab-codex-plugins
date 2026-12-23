"""Un seul service systemd ; API, workers et Electric supervisés ensemble."""
import asyncio
import concurrent.futures
import logging
from ipaddress import ip_address
import multiprocessing
import os
import random
from datetime import timedelta
from pathlib import Path
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import uvicorn
from uvicorn.protocols.http.h11_impl import H11Protocol
from .paths import CONFIG,RUNTIME,STATE,runtime_config as config,private_dir,read_json
from .paths import WEB_LISTEN_DEFAULTS, web_listen_host, web_listen_port
from .logging import configure,redact
log=logging.getLogger('cab.service')

class PeerProtocol(H11Protocol):
    def connection_made(self,transport):
        super().connection_made(transport)
        sock=transport.get_extra_info('socket')
        if sock and sock.family==socket.AF_UNIX:
            pid,uid,gid=struct.unpack('3i',sock.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
            app=self.app
            async def bound(scope,receive,send):
                scope={**scope,'cab.peer':{'pid':pid,'uid':uid,'gid':gid}}
                await app(scope,receive,send)
            self.app=bound

def tcp_listener(host: str, port: int) -> socket.socket:
    if host == '*':
        dual_stack = socket.has_dualstack_ipv6()
        host = '::' if dual_stack else '0.0.0.0'
    else:
        dual_stack = False
    family = socket.AF_INET6 if ip_address(host).version == 6 else socket.AF_INET
    listener = socket.socket(family, socket.SOCK_STREAM)
    try:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if family == socket.AF_INET6:
            listener.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, int(not dual_stack))
        listener.bind((host, port))
        listener.listen(128)
        listener.setblocking(False)
        return listener
    except OSError:
        listener.close()
        raise


PACKAGE_ENGINES = ('apt', 'github', 'flatpak')


def package_catalog_state(engine, *, lock=False):
    from .core.models import DevOpsInventory

    rows = DevOpsInventory.objects
    key = f'package-catalog:{engine}'
    if lock:
        row, _ = rows.select_for_update().get_or_create(category=key, defaults={'inventory': {}})
        return row
    return rows.filter(category=key).first()


def package_refresh_view(row):
    data = (row.inventory or {}) if row else {}
    return {'state': 'pending' if data.get('requested') else
            'failed' if row and row.unavailable else 'completed' if row and row.collected_at else 'idle',
            'attempted_at': row.attempted_at if row else None, 'next_at': data.get('next_at')}


def next_package_refresh(now, data):
    minimum, limit = 18 * 3600, 24 * 3600
    previous = data.get('interval')
    delay = random.randrange(minimum, limit - 1 if previous is not None else limit)
    if previous is not None and delay >= previous:
        delay += 1
    return {'interval': delay, 'next_at': (now + timedelta(seconds=delay)).isoformat()}


def cycle_package_catalog(engine, cycle):
    from django.db import close_old_connections, transaction
    from django.utils import timezone
    from django.utils.dateparse import parse_datetime

    close_old_connections()
    try:
        now = timezone.now()
        with transaction.atomic():
            row = package_catalog_state(engine, lock=True)
            data = row.inventory or {}
            due = parse_datetime(data['next_at']) if data.get('next_at') else None
            if due is None:
                row.inventory = {**data, **next_package_refresh(now, data)}
                row.save(update_fields=['inventory'])
            requested = data.get('requested')
        automatic = due is not None and due <= now
        result = cycle(refresh_all=bool(requested or automatic))
        if result is None:
            return
        with transaction.atomic():
            row = package_catalog_state(engine, lock=True)
            current = row.inventory or {}
            if requested and current.get('requested') == requested:
                current.pop('requested', None)
            if automatic:
                current.update(next_package_refresh(now, current))
            row.inventory = current
            row.attempted_at = timezone.now()
            row.unavailable = not result
            if result:
                row.collected_at = row.attempted_at
            row.save(update_fields=['inventory', 'attempted_at', 'unavailable', 'collected_at'])
    finally:
        close_old_connections()


def api_process(host, port):
    from .asgi import application
    configure()
    path = RUNTIME / 'cab.sock'
    with tcp_listener(host, port) as tcp, socket.socket(socket.AF_UNIX) as unix:
        if path.exists():
            info = path.lstat()
            if not __import__('stat').S_ISSOCK(info.st_mode) or info.st_uid != os.getuid():
                raise RuntimeError('cab-socket-unsafe')
            path.unlink()
        unix.bind(str(path))
        os.chmod(path, 0o666)
        unix.listen(128)
        unix.setblocking(False)
        cfg = uvicorn.Config(application, http=PeerProtocol, log_config=None, access_log=False,
                             timeout_graceful_shutdown=15, server_header=False)
        server = uvicorn.Server(cfg)

        def reload_logging(*_):
            try:
                configure()
            except (OSError, ValueError, RuntimeError) as error:
                log.error('API configuration reload refused', extra={'code': type(error).__name__})

        signal.signal(signal.SIGHUP, reload_logging)
        asyncio.run(server.serve(sockets=[unix, tcp]))

def refresh_database():
    from django.conf import settings
    from django.db import connections
    cfg=config()
    db={'NAME':cfg['database'],'USER':cfg['database_user'],'PASSWORD':cfg['database_password'],'HOST':cfg['database_host'],'PORT':cfg['database_port']}
    connection=connections['default']
    if any(connection.settings_dict.get(k)!=v for k,v in db.items()):connection.close();connection.settings_dict.update(db);settings.DATABASES['default'].update(db)

def electric_command():
    cfg=config();directory=Path(os.environ.get('CAB_ELECTRIC_ROOT','/usr/lib/cab/electric'))
    from urllib.parse import quote
    url='postgresql://'+quote(cfg['electric_user'],safe='')+':'+quote(cfg['electric_password'],safe='')+'@'+cfg['database_host']+':'+str(cfg['database_port'])+'/'+cfg['database']+'?sslmode=disable'
    storage=private_dir(STATE/'electric')
    env={**os.environ,'ELECTRIC_DATABASE_URL':url,'DATABASE_URL':url,'ELECTRIC_SECRET':cfg['electric_secret'],'ELECTRIC_PORT':str(cfg.get('electric_port',8791)),'ELECTRIC_BIND_ADDRESS':'127.0.0.1','ELECTRIC_STORAGE_DIR':str(storage),'ELECTRIC_MANUAL_TABLE_PUBLISHING':'true','ELECTRIC_USAGE_REPORTING':'false','ELECTRIC_TELEMETRY':'disabled','LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}
    return [str(directory/'bin/entrypoint'),'start'],env,directory

def relay(stream):
    for line in stream:
        log.info(redact(line.strip()),extra={'component':'electric'})

def background_metadata():
    from .finalization import finalize
    from .agent_releases import refresh
    if read_json(STATE/'last-finalization.json',{}).get('deferred') and config().get('initialized'):
        finalize()
    refresh()

def background_closure(historical=False):
    from django.db import close_old_connections
    from .core.run_lifecycle import sweep
    from .core.operation_recovery import sweep as recover_stopped
    from .core.session_git_cleanup import recover_pending as recover_deleted_worktrees
    from .branch_alignment import resume_publication_retirements
    try:
        if not historical:
            recover_stopped()
            recover_deleted_worktrees()
            resume_publication_retirements()
        sweep(historical=historical)
    finally:close_old_connections()

def background_native(convergence=False):
    from django.db import close_old_connections
    from .core.native_control import recover,queue_mismatched,work_one
    from .opencode_recovery import sweep as recover_opencode
    from .mcp_disconnect_recovery import sweep as recover_connections
    from .mcp_convergence import sweep as converge
    try:
        recover()
        recover_connections()
        work_one()
        if convergence:
            converge()
            queue_mismatched()
        recover_opencode()
    finally:close_old_connections()


def recover_completed_index_reconciliations():
    """Adopte des effets Git complets en passant par les gardes de reprise CAB."""
    from .core import commands
    from .core.models import Actor, GitSessionEffect
    from .git_workspaces import reconcile_interrupted_open_index

    actor = Actor.objects.filter(pk='system-admin', active=True, uid=0, role='admin').first()
    if actor is None:
        return
    candidates = GitSessionEffect.objects.filter(
        state='UNKNOWN', receipt__phase='prepared', receipt__worktree_digest__isnull=False,
        run__state__in=('WORKING', 'FINALIZATION_PENDING'), run__suspension='',
    ).select_related('run').order_by('pk')[:8]
    for effect in candidates:
        run = effect.run
        request = {'project_id': run.project_id, 'run_id': run.run_id, 'effect_id': effect.pk}
        try:
            ready = reconcile_interrupted_open_index(actor, request, preview=True)
            reconcile_interrupted_open_index(actor, {
                **request, 'expected_digest': ready['expected_digest'],
                'request_id': 'auto-open-index-' + str(effect.pk),
                'authorization': 'Parcours CAB de réconciliation des écritures Git déjà attestées.',
            }, preview=False)
        except commands.Refused:
            # La protection et le reçu restent intacts si un élément manque ou diverge.
            continue


def background_projections(collect_metrics, project_ids):
    from django.db import close_old_connections
    from .collectors import collect
    from .core.monitor import refresh_changes, refresh_worktree_tasks
    from .project_progression import refresh_projects

    try:
        if project_ids is None or project_ids:
            refresh_changes(project_ids)
            refresh_projects(project_ids)
        if collect_metrics:
            from .postcommit_delivery_recovery import recover_versioned_projections
            recover_completed_index_reconciliations()
            recover_versioned_projections()
            if project_ids is not None:
                refresh_worktree_tasks(None, active_only=True)
            collect()
    finally:close_old_connections()

def background_agents():
    from django.db import close_old_connections,transaction
    from .agent_binaries import inventory
    from .core.models import Agent
    try:
        observed=inventory()['agents']
        with transaction.atomic():
            for item in observed:
                installed=item['state']=='available'
                values={'installed':installed,'running':bool(item['runtime']['running']),'local_version':item['version'] if installed else None}
                row=Agent.objects.select_for_update().get(pk=item['agent'])
                changed=[key for key,value in values.items() if getattr(row,key)!=value]
                if changed:
                    for key in changed:setattr(row,key,values[key])
                    row.save(update_fields=changed)
    finally:close_old_connections()

def update_agent_mcp():
    from django.db import transaction
    from .core.models import Agent,McpConnectorProjection
    mapping={'codex_desktop':'codex','codex':'codex-cli','opencode':'opencode'}
    rows=list(McpConnectorProjection.objects.filter(connected=True).values_list('agent','loaded_version'))
    with transaction.atomic():
        for row in Agent.objects.select_for_update().filter(pk__in=mapping):
            connections=[version for agent,version in rows if agent==mapping[row.pk]]
            connected=bool(connections)
            versions=sorted({version for version in connections if version}) if connected else row.mcp_versions
            changed=[]
            if row.mcp_connected!=connected:row.mcp_connected=connected;changed.append('mcp_connected')
            if row.mcp_versions!=versions:row.mcp_versions=versions;changed.append('mcp_versions')
            if changed:row.save(update_fields=changed)


def background_updates():
    from .system_updates import dispatch
    from .project_artifacts import dispatch as dispatch_artifact
    from .phase_statistics import dispatch as dispatch_statistics
    from .stage_reminders import launch as launch_reminders
    from .stage_protocol import dispatch as dispatch_stage_protocol
    from .time_projection import launch as launch_time_projection
    dispatch()
    dispatch_artifact()
    dispatch_statistics()
    launch_reminders()
    dispatch_stage_protocol()
    launch_time_projection()
    from .forge_publish_artifacts import dispatch as dispatch_publication
    dispatch_publication()


def background_forge_updates():
    from .forge_version import sweep as sweep_versions
    from .forge_repository import sweep as sweep_repositories
    try:
        sweep_versions()
    finally:
        sweep_repositories()
    from .project_artifacts import sweep as sweep_artifacts
    sweep_artifacts()


def run(port=None):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE','cab_platform.settings')
    configure();private_dir(STATE)
    from .postgresql import ensure as ensure_postgresql
    pg_qualification=ensure_postgresql()
    log.info('PostgreSQL qualification: %s',pg_qualification)
    # Le parent des sockets est traversable ; les requêtes exigent ensuite
    # l’identité du pair et son jeton. Les autres états restent0700.
    created=False
    try:RUNTIME.mkdir(mode=0o711,parents=True);created=True
    except FileExistsError:pass
    if created:os.chmod(RUNTIME,0o711)
    import django;django.setup();configure()
    settings = {**WEB_LISTEN_DEFAULTS, **config()}
    host = web_listen_host(settings['web_listen_host'])
    port = web_listen_port(settings['web_listen_port'] if port is None else port)
    from django.db import DatabaseError
    from . import process_registry
    registry_initialized=bool(config().get('initialized'))
    if registry_initialized:
        retained=process_registry.initialize()
        log.info('Inventaire des binaires : %s', 'conservé pour la mise à jour' if retained else 'réinitialisé')
    stop=threading.Event();reload_requested=threading.Event()
    signal.signal(signal.SIGTERM,lambda *_:stop.set());signal.signal(signal.SIGINT,lambda *_:stop.set());signal.signal(signal.SIGHUP,lambda *_:reload_requested.set())
    from .devops_probes import initialize_environment
    try:
        initialize_environment()
    except (OSError, ValueError, RuntimeError) as error:
        log.warning('Observation de l’environnement CAB indisponible', extra={'code':type(error).__name__})
    from .component_recovery import ChildRecovery, api_ready, electric_ready, observe_daemon
    context=multiprocessing.get_context('spawn')

    def spawn_api():
        child=context.Process(target=api_process,args=(host,port))
        child.start()
        return child

    def spawn_electric():
        args,env,cwd=electric_command()
        child=subprocess.Popen(args,env=env,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,start_new_session=True)
        threading.Thread(target=relay,args=(child.stdout,),daemon=True).start()
        return child

    from .ted_stateful import SOCKET as ted_socket, serve as serve_ted

    def spawn_ted():
        child = context.Process(target=serve_ted)
        child.start()
        return child

    ted_recovery = ChildRecovery('cab-ted-stateful', 'Contrôleur TED', spawn_ted,
                                 lambda child: child.is_alive(), lambda _child: ted_socket.is_socket())
    ted = ted_recovery.tick()

    api_recovery=ChildRecovery('cab-api','API CAB',spawn_api,lambda child:child.is_alive(),
                               lambda child:api_ready(pid=child.pid))
    electric_recovery=ChildRecovery('electric','Electric',spawn_electric,lambda child:child.poll() is None,electric_ready)
    api=api_recovery.tick()
    next_daemon_report=0
    from .service_recovery import InotifyMonitor,PostgresMonitor
    postgres_monitor=PostgresMonitor(was_ready=pg_qualification.get('state') in ('QUALIFIED','MIGRATED'))
    postgres_thread=threading.Thread(target=postgres_monitor.run,args=(stop,),name='cab-postgres-watch',daemon=True)
    postgres_thread.start()
    electric=None;tasks={};recovered=False;next_collect=0;next_metadata=0;metadata=None
    statistics_watcher=None;statistics_future=None;metadata_scan=None
    projection_future=None;projection_projects=set();next_projection=0
    closure_future=None;history_future=None;next_closure=0;next_history=0;next_update=0;next_connectors=0
    update_future=None;availability_future=None;native_future=None;next_native=0;next_convergence=0
    agents_future=None;next_agents=0
    catalog_future=None;next_catalog=0
    devops_future=None;next_devops=0
    devops_system_future = None
    next_devops_system = 0
    github_packages_future = None
    next_github_packages = 0
    flatpak_packages_future = None
    next_flatpak_packages = 0
    apt_packages_future = None
    next_apt_packages = 0
    agent_config_future=None;next_agent_config=0
    forge_version_future=None;next_forge_version=0
    git_monitor_thread=None;next_git_monitor=0
    project_posix_thread=None;next_project_posix=0
    cab_version_signature=None;next_cab_version=0;next_cab_version_refresh=0;next_process_inventory=0
    project_settings_signature=None;next_project_settings_refresh=0
    from .core.models import Operation,Maintenance
    from .core import commands
    from .administration import sync_project_settings
    from django.db import DatabaseError
    from .execution import execute_operation,recover_receipts
    pool=concurrent.futures.ThreadPoolExecutor(max_workers=4,thread_name_prefix='cab-worker')
    metadata_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-metadata')
    statistics_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-statistics')
    closure_pool=concurrent.futures.ThreadPoolExecutor(max_workers=2,thread_name_prefix='cab-closure')
    projection_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-projection')
    update_pool=concurrent.futures.ThreadPoolExecutor(max_workers=2,thread_name_prefix='cab-update')
    native_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-native')
    from .agent_catalog_files import refresh as refresh_agent_catalog
    from .agent_key_health import refresh as refresh_agent_keys
    key_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-agent-keys')
    key_future=None;next_keys=0
    next_action_catalog=0
    catalog_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-agent-catalog')
    devops_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-devops-template')
    from .devops_template import refresh as refresh_devops_template
    from .devops_system import refresh as refresh_devops_system
    from .github_packages import cycle as cycle_github_packages
    github_packages_pool = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix='cab-github-packages')
    from .flatpak_packages import cycle as cycle_flatpak_packages
    flatpak_packages_pool = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix='cab-flatpak-packages')
    from .apt_packages import cycle as cycle_apt_packages
    apt_packages_pool = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix='cab-apt-packages')
    from .project_template_watch import run as watch_project_templates
    templates_thread = threading.Thread(target=watch_project_templates, args=(stop,),
                                        name='cab-project-templates', daemon=True)
    templates_thread.start()
    agents_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-agents')
    agent_config_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-agent-config')
    forge_version_pool=concurrent.futures.ThreadPoolExecutor(max_workers=1,thread_name_prefix='cab-forge-version')
    try:
        while not stop.wait(0.2):
            if native_future is not None and native_future.done():
                try:native_future.result()
                except Exception as error:log.warning('native control unavailable',extra={'code':type(error).__name__})
                native_future=None
            if native_future is None and time.monotonic()>=next_native:
                now=time.monotonic()
                convergence=now>=next_convergence
                native_future=native_pool.submit(background_native,convergence)
                next_native=now+1
                if convergence:
                    next_convergence=now+5
            if reload_requested.is_set():
                try:
                    level=configure()
                    if api_recovery.confirmed and api and api.is_alive():os.kill(api.pid,signal.SIGHUP)
                    log.info('configuration reloaded: %s',level)
                    log.debug('diagnostic logging enabled')
                except (OSError,ValueError,RuntimeError) as error:
                    log.error('configuration reload refused',extra={'code':type(error).__name__})
                finally:reload_requested.clear()
            api=api_recovery.tick()
            ted = ted_recovery.tick()
            if not config().get('initialized'):continue
            if time.monotonic() >= next_action_catalog:
                from .action_catalog import synchronize as synchronize_actions
                from .core.commands import Refused
                try:
                    synchronize_actions(refresh_counts=True)
                except (DatabaseError, OSError, RuntimeError, Refused) as error:
                    log.warning('catalogue Actions indisponible', extra={'code': type(error).__name__})
                next_action_catalog = time.monotonic() + 15
            electric=electric_recovery.tick()
            if devops_future is not None and devops_future.done():
                try:devops_future.result()
                except (OSError, ValueError, RuntimeError, commands.Refused, DatabaseError) as error:
                    log.warning('Génération du modèle DEVOPS indisponible', extra={'code':type(error).__name__})
                devops_future=None
                next_devops=time.monotonic()+60
            if devops_future is None and time.monotonic()>=next_devops:
                devops_future=devops_pool.submit(refresh_devops_template)
            if devops_system_future is not None and devops_system_future.done():
                try:devops_system_future.result()
                except (DatabaseError, OSError, RuntimeError, ValueError) as error:
                    log.warning('Collecte des paquets indisponible', extra={'code':type(error).__name__})
                devops_system_future = None
                next_devops_system = time.monotonic() + 300
            if devops_system_future is None and time.monotonic() >= next_devops_system:
                devops_system_future = devops_pool.submit(refresh_devops_system)
            if github_packages_future is not None and github_packages_future.done():
                try:
                    github_packages_future.result()
                except (DatabaseError, OSError, ValueError, RuntimeError) as error:
                    log.warning('Moteur Github indisponible', extra={'code': type(error).__name__})
                github_packages_future = None
                next_github_packages = time.monotonic() + 5
            if github_packages_future is None and time.monotonic() >= next_github_packages:
                github_packages_future = github_packages_pool.submit(cycle_package_catalog, 'github', cycle_github_packages)

            if flatpak_packages_future is not None and flatpak_packages_future.done():
                try:
                    flatpak_packages_future.result()
                except (DatabaseError, OSError, ValueError, RuntimeError) as error:
                    log.warning('Moteur Flatpak indisponible', extra={'code': type(error).__name__})
                flatpak_packages_future = None
                next_flatpak_packages = time.monotonic() + 5
            if flatpak_packages_future is None and time.monotonic() >= next_flatpak_packages:
                flatpak_packages_future = flatpak_packages_pool.submit(cycle_package_catalog, 'flatpak', cycle_flatpak_packages)

            if apt_packages_future is not None and apt_packages_future.done():
                try:
                    apt_packages_future.result()
                except (DatabaseError, OSError, ValueError, RuntimeError) as error:
                    log.warning('Moteur APT indisponible', extra={'code': type(error).__name__})
                apt_packages_future = None
                next_apt_packages = time.monotonic() + 5
            if apt_packages_future is None and time.monotonic() >= next_apt_packages:
                apt_packages_future = apt_packages_pool.submit(cycle_package_catalog, 'apt', cycle_apt_packages)
            if catalog_future is not None and catalog_future.done():
                try:catalog_future.result()
                except Exception as error:log.warning('agent catalog unavailable',extra={'code':type(error).__name__})
                catalog_future=None
            if catalog_future is None and time.monotonic()>=next_catalog:
                catalog_future=catalog_pool.submit(refresh_agent_catalog);next_catalog=time.monotonic()+5
            if key_future is not None and key_future.done():
                try:key_future.result()
                except Exception as error:log.warning('agent key check unavailable',extra={'code':type(error).__name__})
                key_future=None
            if key_future is None and time.monotonic()>=next_keys:
                key_future=key_pool.submit(refresh_agent_keys);next_keys=time.monotonic()+5
            if time.monotonic()>=next_daemon_report:
                next_daemon_report=time.monotonic()+5
                observe_daemon()
            if time.monotonic()>=next_process_inventory:
                try:
                    if not registry_initialized:
                        process_registry.initialize();registry_initialized=True
                    supervised={os.getpid():'cab'}
                    if api and api.is_alive():supervised[api.pid]='cab-api'
                    if (postgres_pid:=postgres_monitor.pid):supervised[postgres_pid]='postgresql'
                    if electric is not None and electric.poll() is None:supervised[electric.pid]='electric'
                    process_registry.refresh(supervised)
                except (DatabaseError,OSError,ValueError,RuntimeError) as error:
                    log.warning('inventaire des binaires indisponible',extra={'code':type(error).__name__})
                next_process_inventory=time.monotonic()+3
            if (git_monitor_thread is None or not git_monitor_thread.is_alive()) and time.monotonic()>=next_git_monitor:
                from .git_monitor import run as run_git_monitor
                git_monitor_thread=threading.Thread(target=run_git_monitor,args=(stop,),name='cab-git-watch',daemon=True)
                git_monitor_thread.start();next_git_monitor=time.monotonic()+10
            if (project_posix_thread is None or not project_posix_thread.is_alive()) and time.monotonic()>=next_project_posix:
                from .project_posix import run as watch_project_posix
                project_posix_thread = threading.Thread(target=watch_project_posix, args=(stop,),
                                                        name='cab-project-posix', daemon=True)
                project_posix_thread.start()
                next_project_posix = time.monotonic() + 10
            if agents_future is not None and agents_future.done():
                try:agents_future.result()
                except Exception as error:log.warning('agent observation unavailable',extra={'code':type(error).__name__})
                agents_future=None
            if agents_future is None and time.monotonic()>=next_agents:
                agents_future=agents_pool.submit(background_agents);next_agents=time.monotonic()+2
            try:
                refresh_database()
                if time.monotonic()>=next_cab_version:
                    next_cab_version=time.monotonic()+1
                    try:
                        info=CONFIG.stat();signature=(info.st_dev,info.st_ino,info.st_mtime_ns,info.st_ctime_ns,info.st_size)
                        if signature!=project_settings_signature or time.monotonic()>=next_project_settings_refresh:
                            try:
                                sync_project_settings()
                            except (OSError,ValueError,RuntimeError,commands.Refused,DatabaseError) as error:
                                log.warning('project settings observation unavailable',extra={'code':type(error).__name__})
                            else:
                                project_settings_signature=signature
                                next_project_settings_refresh=time.monotonic()+60
                        if signature!=cab_version_signature or time.monotonic()>=next_cab_version_refresh:
                            from .cab_version import sync
                            if sync():cab_version_signature=signature;next_cab_version_refresh=time.monotonic()+60
                    except (OSError,ValueError,RuntimeError) as error:
                        log.warning('CAB version observation unavailable',extra={'code':type(error).__name__})
                if forge_version_future is not None and forge_version_future.done():
                    try:forge_version_future.result()
                    except Exception as error:log.warning('forge version observation unavailable',extra={'code':type(error).__name__})
                    forge_version_future=None
                if forge_version_future is None and time.monotonic()>=next_forge_version:
                    forge_version_future=forge_version_pool.submit(background_forge_updates);next_forge_version=time.monotonic()+60
                if time.monotonic()>=next_connectors:
                    from .core.connectors import refresh_projection
                    refresh_projection();update_agent_mcp();next_connectors=time.monotonic()+1
                    from .resource_reservations import launch as launch_reservations
                    launch_reservations()
                if time.monotonic()>=next_update:
                    from .update_availability import check as check_update
                    for future in (update_future,availability_future):
                        if future is not None and future.done():
                            try:future.result()
                            except Exception as error:log.warning('update worker unavailable',extra={'code':type(error).__name__})
                    if update_future is None or update_future.done():update_future=update_pool.submit(background_updates)
                    if availability_future is None or availability_future.done():availability_future=update_pool.submit(check_update)
                    next_update=time.monotonic()+2
                recover_receipts()
                if not recovered:
                    configure()
                    # Les opérations engagées ne sont jamais réémises après crash.
                    for op in Operation.objects.filter(state__in=['INTENT','RUNNING']):
                        op.state='UNKNOWN';op.save(update_fields=['state','updated']);commands.event(op.run,'operation-recovery-protected',{'request_id':op.request_id})
                    from .agent_config_reconcile import recover_interrupted
                    recover_interrupted()
                    recovered=True
                for key,future in list(tasks.items()):
                    if future.done():
                        try:future.result()
                        except Exception as error:log.error('worker failed',extra={'code':type(error).__name__})
                        del tasks[key]
                if not Maintenance.objects.filter(state__in=['PREPARED','INSTALLING']).exists():
                    if agent_config_future is not None and agent_config_future.done():
                        try:agent_config_future.result()
                        except Exception as error:log.warning('agent configuration reconciliation unavailable',extra={'code':type(error).__name__})
                        agent_config_future=None
                    if agent_config_future is None and time.monotonic()>=next_agent_config:
                        from .action_integrations import work_one
                        agent_config_future=agent_config_pool.submit(work_one);next_agent_config=time.monotonic()+1
                    if closure_future is not None and closure_future.done():
                        try:closure_future.result()
                        except Exception as error:log.warning('closure evaluation unavailable',extra={'code':getattr(error,'code',type(error).__name__)})
                        closure_future=None
                    if closure_future is None and time.monotonic()>=next_closure:
                        closure_future=closure_pool.submit(background_closure)
                        next_closure=time.monotonic()+5
                    if history_future is not None and history_future.done():
                        try:history_future.result()
                        except Exception as error:log.warning('historical closure unavailable',extra={'code':getattr(error,'code',type(error).__name__)})
                        history_future=None
                    if history_future is None and time.monotonic()>=next_history:
                        history_future=closure_pool.submit(background_closure,True)
                        next_history=time.monotonic()+30
                    from .statistics_watch import Watcher,synchronize
                    if statistics_watcher is None:
                        statistics_watcher=InotifyMonitor(Watcher,'inotify-statistics','Surveillance inotify Statistiques')
                    if statistics_future is not None and statistics_future.done():
                        try:
                            signature=statistics_future.result()
                            if metadata_scan and signature is not None:
                                watcher,project_id=metadata_scan
                                if watcher is statistics_watcher.watcher and project_id in watcher.projects:
                                    watcher.env_signatures[project_id]=signature
                        except Exception as error:log.warning('statistics synchronization unavailable',extra={'code':getattr(error,'code',type(error).__name__)})
                        statistics_future=None
                        metadata_scan=None
                    due=statistics_watcher.tick()
                    observed=statistics_watcher.watcher
                    if due is not None and observed is not None:
                        projection_projects.update(observed.tasks_dirty)
                        observed.tasks_dirty.clear()
                        if statistics_future is None:
                            now=time.monotonic()
                            env_project=min((key for key,at in observed.env_dirty.items() if now-at>=.3),
                                            key=observed.env_dirty.get,default=None)
                            stats_project=min(due,key=observed.dirty.get,default=None)
                            if env_project is not None and (stats_project is None or observed.env_dirty[env_project]<observed.dirty[stats_project]):
                                observed.env_dirty.pop(env_project)
                                observed.env_signatures.pop(env_project,None)
                                metadata_scan=(observed,env_project)
                                statistics_future=statistics_pool.submit(observed.synchronize_metadata,env_project)
                            elif stats_project is not None:
                                observed.dirty.pop(stats_project)
                                statistics_future=statistics_pool.submit(synchronize,stats_project)
                    for op in Operation.objects.filter(state='WAITING').order_by('pk')[:4]:
                        if len(tasks)>=4:break
                        if op.pk not in tasks:tasks[op.pk]=pool.submit(execute_operation,op.pk)
                if metadata is not None and metadata.done():
                    try:metadata.result()
                    except Exception as error:log.warning('metadata refresh unavailable',extra={'code':type(error).__name__})
                    metadata=None
                if metadata is None and time.monotonic()>=next_metadata:
                    metadata=metadata_pool.submit(background_metadata);next_metadata=time.monotonic()+30
                if projection_future is not None and projection_future.done():
                    try:projection_future.result()
                    except Exception as error:
                        next_projection=0
                        log.warning('change projection unavailable',extra={'code':type(error).__name__})
                    projection_future=None
                now=time.monotonic()
                if projection_future is None and (projection_projects or now>=min(next_collect,next_projection)):
                    collect_metrics=now>=next_collect
                    full_projection=now>=next_projection
                    project_ids=None if full_projection else tuple(projection_projects)
                    projection_future=projection_pool.submit(background_projections,collect_metrics,project_ids)
                    projection_projects.clear()
                    if collect_metrics:
                        next_collect=now+5
                    if full_projection:
                        next_projection=now+60
            except Exception as error:
                # Une panneSQL n’est jamais une installation neuve ou une fin d’effet.
                log.warning('background unavailable',extra={'code':type(error).__name__});stop.wait(2)
    finally:
        stop.set()
        if git_monitor_thread is not None:git_monitor_thread.join(timeout=30)
        if project_posix_thread is not None:project_posix_thread.join(timeout=15)
        postgres_thread.join(timeout=10)
        forge_version_pool.shutdown(wait=True,cancel_futures=True)
        agent_config_pool.shutdown(wait=True,cancel_futures=True)
        key_pool.shutdown(wait=True,cancel_futures=True)
        catalog_pool.shutdown(wait=True,cancel_futures=True)
        devops_pool.shutdown(wait=True,cancel_futures=True)
        github_packages_pool.shutdown(wait=True, cancel_futures=True)
        flatpak_packages_pool.shutdown(wait=True, cancel_futures=True)
        apt_packages_pool.shutdown(wait=True, cancel_futures=True)
        templates_thread.join(timeout=10)
        agents_pool.shutdown(wait=True,cancel_futures=True)
        native_pool.shutdown(wait=True,cancel_futures=True)
        update_pool.shutdown(wait=True,cancel_futures=True)
        closure_pool.shutdown(wait=True,cancel_futures=True)
        projection_pool.shutdown(wait=True,cancel_futures=True)
        statistics_pool.shutdown(wait=True,cancel_futures=True)
        if statistics_watcher is not None:statistics_watcher.close()
        pool.shutdown(wait=True,cancel_futures=True)
        metadata_pool.shutdown(wait=True,cancel_futures=True)
        if electric and electric.poll() is None:
            os.killpg(electric.pid,signal.SIGTERM)
            try:electric.wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(electric.pid,signal.SIGKILL);electric.wait()
        if ted and ted.is_alive():
            ted.terminate()
            ted.join(10)
        if ted and ted.is_alive():
            ted.kill()
            ted.join()
        if api and api.is_alive():api.terminate();api.join(20)
        if api and api.is_alive():api.kill();api.join()
        log.info('service stopped')
