"""Supervision persistante des adaptateurs TED à migration réversible."""

from functools import partial
from hashlib import sha256
from http.server import BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import socketserver
import stat
import subprocess
import threading

from .paths import CONFIG, RUNTIME, STATE, atomic_json, private_dir, read_json
from .ted_live_evidence import DIGEST, IDENTITY, MAX_PAYLOAD
from .ted_web import WebDeploymentError, trusted

SOCKET = RUNTIME / 'ted-stateful.sock'
MIGRATION = 'postgresql-additive-reversible'
FINAL = {'APPLIED', 'RESTORED'}
PUBLIC_REFUSALS = {
    'ted-stateful-adapter-invalid', 'ted-stateful-target-protected',
    'ted-stateful-controller-divergent', 'ted-stateful-baseline-divergent',
    'ted-stateful-operation-conflict', 'ted-stateful-plan-unapproved',
    'ted-stateful-plan-divergent', 'ted-stateful-plan-invalid',
    'ted-stateful-runtime-divergent', 'ted-stateful-schema-divergent',
    'ted-stateful-database-unavailable', 'ted-stateful-restore-protected',
}


def cab_components(runtime_files, connection=None):
    if connection is None:
        from django.db import connection

    if not runtime_files:
        raise WebDeploymentError('ted-stateful-runtime-unavailable')
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 'column', table_name, column_name,
                   concat_ws(' ', ordinal_position, is_nullable, udt_name, column_default)
              FROM information_schema.columns WHERE table_schema = 'public'
            UNION ALL
            SELECT 'index', tablename, indexname, indexdef
              FROM pg_indexes WHERE schemaname = 'public'
            UNION ALL
            SELECT 'constraint', c.relname, k.conname, pg_get_constraintdef(k.oid)
              FROM pg_constraint k JOIN pg_class c ON c.oid = k.conrelid
              JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public'
            UNION ALL
            SELECT 'publication', tablename, pubname, COALESCE(rowfilter, '')
              FROM pg_publication_tables WHERE schemaname = 'public'
            UNION ALL
            SELECT 'replica', c.relname, '', c.relreplident::text
              FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
             WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p')
            ORDER BY 1, 2, 3, 4
        """)
        schema = cursor.fetchall()
    if not schema:
        raise WebDeploymentError('ted-stateful-schema-unavailable')
    return {'runtime': sha256(json.dumps(runtime_files, sort_keys=True).encode()).hexdigest(),
            'schema': sha256(json.dumps(schema).encode()).hexdigest()}


class Controller:
    def __init__(self, definitions, journal, adapters=None):
        self.adapters = adapters or {}
        self.definitions = definitions
        self.journal = private_dir(journal)
        trusted(self.journal)
        self.lock = threading.RLock()
        self.running = set()

    def hook(self, target):
        trusted(self.definitions)
        path = self.definitions / (target + '.json')
        trusted(path, directory=False)
        definition = read_json(path)
        if not isinstance(definition, dict) or set(definition) != {'executable'}:
            raise WebDeploymentError('ted-stateful-controller-definition-invalid')
        if not isinstance(definition['executable'], str):
            raise WebDeploymentError('ted-stateful-controller-definition-invalid')
        hook = Path(definition['executable'])
        if not hook.is_absolute():
            raise WebDeploymentError('ted-stateful-controller-definition-invalid')
        for directory in hook.parents:
            trusted(directory)
        if not trusted(hook, directory=False).st_mode & stat.S_IXUSR:
            raise WebDeploymentError('ted-stateful-controller-not-executable')
        return hook

    def execute(self, hook, action, packet):
        if callable(hook):
            value = hook(action, packet)
        else:
            value = self.execute_external(hook, action, packet)
        if (not isinstance(value, dict)
                or set(value) != {'runtime', 'schema', 'state', 'migration'}
                or value['migration'] != MIGRATION
                or any(not isinstance(value[k], str) or not DIGEST.fullmatch(value[k])
                       for k in ('runtime', 'schema'))
                or not isinstance(value['state'], str)):
            raise WebDeploymentError('ted-stateful-receipt-invalid')
        return value

    @staticmethod
    def execute_external(hook, action, packet):
        result = subprocess.run([str(hook), action], input=json.dumps(packet).encode('utf-8'),
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                timeout=120, cwd=hook.parent,
                                env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}, check=True)
        if len(result.stdout) > MAX_PAYLOAD:
            raise WebDeploymentError('ted-stateful-receipt-too-large')
        return json.loads(result.stdout)

    def worker(self, path, operation, hook, phase, packet):
        try:
            self.execute(hook, phase, packet)
        except (OSError, ValueError, subprocess.SubprocessError):
            # Seule une observation du service permet de lever une incertitude.
            pass
        finally:
            with self.lock:
                self.running.discard((path, operation))

    def observe(self, path, current, hook, packet):
        if current['receipt']['state'] != 'PENDING' or (path, packet['operation']) in self.running:
            return current['receipt']
        expected = current['expected']
        observed = self.execute(hook, 'status', packet)
        if observed == expected:
            current['receipt'] = observed
            atomic_json(path, current)
        return current['receipt']

    def transition(self, path, current, hook, packet, action):
        origin, result, evidence = (
            ('PREPARED', 'APPLIED', 'candidate') if action == 'apply'
            else ('APPLIED', 'RESTORED', 'baseline')
        )
        if current['receipt']['state'] != origin:
            raise WebDeploymentError('ted-stateful-effect-protected')
        expected = dict(current[evidence], state=result)
        current.update(expected=expected, receipt=dict(expected, state='PENDING'))
        atomic_json(path, current)
        operation = packet['operation']
        self.running.add((path, operation))
        thread = threading.Thread(target=self.worker, args=(path, operation, hook, action, packet), daemon=True)
        thread.start()
        return current['receipt']

    @staticmethod
    def validate_plan(packet):
        from .ted_web import public_input

        keys = {'target', 'operation', 'baseline', 'web', 'source', 'files'}
        if 'adapter' in packet:
            keys |= {'adapter', 'identity'}
            if packet['adapter'] == 'cab-postgresql' and 'plan' in packet:
                keys.add('plan')
        if set(packet) != keys:
            raise WebDeploymentError('ted-stateful-plan-invalid')
        files = packet['files']
        if not isinstance(files, dict) or not 1 <= len(files) <= 64:
            raise WebDeploymentError('ted-stateful-plan-invalid')
        if any(not isinstance(packet[k], str) or not DIGEST.fullmatch(packet[k])
               for k in ('web', 'source')):
            raise WebDeploymentError('ted-stateful-plan-invalid')
        for path, entry in files.items():
            public_input(path)
            if (not isinstance(entry, dict) or set(entry) != {'sha256', 'content'}
                    or not isinstance(entry['content'], str)
                    or sha256(entry['content'].encode('utf-8')).hexdigest() != entry['sha256']):
                raise WebDeploymentError('ted-stateful-plan-divergent')

    def dispatch(self, action, packet):
        target = packet.get('target')
        operation = packet.get('operation')
        adapter = packet.get('adapter')
        scope = {'target', 'adapter'} if 'adapter' in packet else {'target'}
        if (not isinstance(target, str) or not IDENTITY.fullmatch(target)
                or (action == 'preflight' and set(packet) != scope)
                or (action != 'preflight' and
                    (not isinstance(operation, str) or not DIGEST.fullmatch(operation)))):
            raise WebDeploymentError('ted-stateful-request-invalid')
        if 'adapter' in packet:
            if not isinstance(adapter, str) or (target, adapter) not in self.adapters:
                raise WebDeploymentError('ted-stateful-adapter-invalid')
            hook, hook_digest = self.adapters[target, adapter]
        else:
            hook = self.hook(target)
            hook_digest = sha256(hook.read_bytes()).hexdigest()
        path = self.journal / (target + '.json')
        with self.lock:
            current = read_json(path, {})
            if current and not current.get('released') and current.get('hook') != hook_digest:
                raise WebDeploymentError('ted-stateful-controller-divergent')
            if action == 'preflight':
                if current and not current.get('released'):
                    raise WebDeploymentError('ted-stateful-target-protected')
                observed = self.execute(hook, action, packet)
                if observed['state'] != 'BASELINE':
                    raise WebDeploymentError('ted-stateful-baseline-unavailable')
                return dict(observed, target=target, operation=None)
            if action == 'prepare':
                self.validate_plan(packet)
                fingerprint = sha256(json.dumps(packet, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
                if current.get('operation') == operation:
                    if current['fingerprint'] != fingerprint or current['receipt']['state'] != 'PREPARED':
                        raise WebDeploymentError('ted-stateful-operation-conflict')
                else:
                    if current and not current.get('released'):
                        raise WebDeploymentError('ted-stateful-target-protected')
                    baseline = self.execute(hook, 'preflight', {key: packet[key] for key in scope})
                    if (baseline['state'] != 'BASELINE' or packet.get('baseline') !=
                        {key: baseline[key] for key in ('runtime', 'schema')}):
                        raise WebDeploymentError('ted-stateful-baseline-divergent')
                    candidate = self.execute(hook, 'prepare', packet)
                    if (candidate['state'] != 'PREPARED'
                            or all(candidate[key] == baseline[key] for key in ('schema', 'runtime'))):
                        raise WebDeploymentError('ted-stateful-plan-invalid')
                    current = {'operation': operation, 'fingerprint': fingerprint, 'hook': hook_digest,
                               'baseline': baseline, 'candidate': candidate, 'receipt': candidate}
                    atomic_json(path, current)
                return dict(current['receipt'], target=target, operation=operation)
            if set(packet) != scope | {'operation'} or current.get('operation') != operation:
                raise WebDeploymentError('ted-stateful-operation-conflict')
            if action == 'status':
                value = self.observe(path, current, hook, packet)
            elif action == 'complete':
                value = current['receipt']
                if value['state'] not in FINAL:
                    raise WebDeploymentError('ted-stateful-effect-protected')
                current['released'] = True
                atomic_json(path, current)
            elif action in {'apply', 'restore'} and not current.get('released'):
                value = self.transition(path, current, hook, packet, action)
            else:
                raise WebDeploymentError('ted-stateful-effect-protected')
            return dict(value, target=target, operation=operation)


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, controller, **kwargs):
        self.controller = controller
        super().__init__(*args, **kwargs)

    def log_message(self, *_):
        pass

    def do_POST(self):
        action = self.path.removeprefix('/v1/')
        if self.path != '/v1/' + action or action not in {
            'preflight', 'prepare', 'status', 'apply', 'restore', 'complete',
        }:
            self.send_error(404)
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= MAX_PAYLOAD:
                raise ValueError('ted-stateful-payload-size')
            packet = json.loads(self.rfile.read(length))
            if not isinstance(packet, dict):
                raise ValueError('ted-stateful-payload-invalid')
            receipt = self.controller.dispatch(action, packet)
        except WebDeploymentError as error:
            code = str(error)
            receipt = {'error': code if code in PUBLIC_REFUSALS else 'ted-stateful-controller-refused'}
            status = 409
        except (OSError, ValueError, subprocess.SubprocessError):
            receipt = {'error': 'ted-stateful-controller-refused'}
            status = 409
        else:
            status = 200
        content = json.dumps(receipt).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True


def serve():
    os.umask(0o077)
    trusted(SOCKET.parent)
    if os.path.lexists(SOCKET):
        info = SOCKET.lstat()
        if info.st_uid != os.geteuid() or not stat.S_ISSOCK(info.st_mode):
            raise WebDeploymentError('ted-stateful-socket-untrusted')
        SOCKET.unlink()
    from .ted_stateful_cab import CabAdapter

    adapter = CabAdapter()
    controller = Controller(CONFIG.parent / 'ted-stateful.d', STATE / 'ted-stateful',
                            {('cab', 'cab-postgresql'): (adapter, adapter.fingerprint())})
    with Server(str(SOCKET), partial(Handler, controller=controller)) as server:
        SOCKET.chmod(0o600)
        server.serve_forever()
