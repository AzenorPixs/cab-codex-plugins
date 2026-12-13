"""Recette TED sur un consommateur de test et un PostgreSQL isolé."""

from contextlib import contextmanager
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from contextlib import closing
from pathlib import Path
import socket
import socketserver
import subprocess
import sys
import tempfile
from threading import Thread
import time
import urllib.error
import urllib.request
import unittest
from unittest.mock import MagicMock, patch

ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / 'src/cab_platform').is_dir())
sys.path.insert(0, str(ROOT / 'src'))

from cab_platform import ted_live_evidence, ted_stateful, ted_web


POSTGRES = Path('/usr/lib/postgresql/17/bin')
ELECTRIC = Path('/usr/lib/cab/electric/bin/entrypoint')


def digest(value):
    return sha256(value).hexdigest()


def free_port():
    with closing(socket.socket()) as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


@contextmanager
def serve(server):
    thread = Thread(target=server.serve_forever)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send(self, value):
        self.send_response(200)
        self.send_header('Content-Length', str(len(value)))
        self.end_headers()
        self.wfile.write(value)


class Driver(Handler):
    def do_POST(self):
        plan = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        fixture = self.server.fixture
        phase = self.path.rsplit('/', 1)[-1]
        changed = fixture.changed()
        if phase == 'preflight':
            phase_state = 'BASELINE'
        elif phase == 'prepare':
            if plan['baseline'] != fixture.revision(False):
                self.send_error(409)
                return
            fixture.operation = plan['operation']
            phase_state = 'PREPARED'
            changed = True
        elif plan.get('operation') != fixture.operation:
            self.send_error(409)
            return
        elif phase == 'apply':
            fixture.applies += 1
            fixture.sql('CREATE TABLE trial_pin (change_id bigint PRIMARY KEY); '
                        'ALTER TABLE trial_pin REPLICA IDENTITY FULL; '
                        'ALTER PUBLICATION electric_publication_default ADD TABLE trial_pin')
            fixture.loaded_runtime = b'runtime-2'
            phase_state = 'APPLIED'
            changed = True
        elif phase == 'restore':
            fixture.restores += 1
            fixture.sql('DROP TABLE trial_pin')
            fixture.loaded_runtime = b'runtime-1'
            phase_state = 'RESTORED'
            changed = False
        else:
            phase_state = fixture.state
            changed = phase_state in {'PREPARED', 'APPLIED'}
        fixture.state = phase_state
        self.send(json.dumps({
            'target': plan['target'], 'operation': plan.get('operation'),
            'state': phase_state, 'migration': 'postgresql-additive-reversible',
            **fixture.revision(changed),
        }).encode())


class Consumer(Handler):
    def do_GET(self):
        fixture = self.server.fixture
        if self.path == '/witness':
            self.send(json.dumps({
                'consumer': 'consumer-test', 'incarnation': 'libre-service',
                'deployment_root': str(fixture.web), 'digest': ted_web.revision(fixture.web),
                'runtime': digest(fixture.loaded_runtime),
                'schema': fixture.revision(fixture.changed())['schema'],
            }).encode())
        elif self.path == '/health':
            self.send((fixture.web / 'index.html').read_bytes())
        else:
            self.send_error(404)


class Fixture:
    def __init__(self, path):
        self.path = path
        self.web = path / 'web'
        self.web.mkdir()
        (self.web / 'index.html').write_bytes(b'baseline')
        self.operation = None
        self.state = 'BASELINE'
        self.applies = 0
        self.restores = 0
        self.pg_port = free_port()
        self.loaded_runtime = b'runtime-1'

    def sql(self, statement):
        return subprocess.check_output([
            str(POSTGRES / 'psql'), '-h', str(self.path), '-p', str(self.pg_port),
            '-d', 'postgres', '-XAtqc', statement,
        ], text=True).strip()

    def changed(self):
        return self.sql("SELECT to_regclass('trial_pin') IS NOT NULL") == 't'

    @staticmethod
    def revision(changed):
        return {
            'runtime': digest(b'runtime-2' if changed else b'runtime-1'),
            'schema': digest(b'schema-2' if changed else b'schema-1'),
        }

    @contextmanager
    def postgres(self):
        data = self.path / 'pg'
        subprocess.run([str(POSTGRES / 'initdb'), '-D', str(data), '-A', 'trust'],
                       check=True, stdout=subprocess.DEVNULL)
        command = [str(POSTGRES / 'pg_ctl'), '-D', str(data)]
        subprocess.run([*command, '-w', '-l', str(self.path / 'pg.log'), '-o',
                        f"-h 127.0.0.1 -p {self.pg_port} -k {self.path} -c wal_level=logical", 'start'],
                       check=True, stdout=subprocess.DEVNULL)
        try:
            self.sql("CREATE TABLE business (id bigint PRIMARY KEY); INSERT INTO business VALUES (1); "
                     "CREATE PUBLICATION electric_publication_default FOR TABLE business")
            yield
        finally:
            subprocess.run([*command, '-m', 'fast', '-w', 'stop'], check=True, stdout=subprocess.DEVNULL)


    @contextmanager
    def electric(self):
        port = free_port()
        role = self.sql('SELECT current_user')
        url = f'postgresql://{role}:atelier-seulement@127.0.0.1:{self.pg_port}/postgres?sslmode=disable'
        secret = 'atelier-seulement'
        environment = dict(os.environ, ELECTRIC_DATABASE_URL=url, DATABASE_URL=url,
                           ELECTRIC_SECRET=secret, ELECTRIC_PORT=str(port),
                           ELECTRIC_BIND_ADDRESS='127.0.0.1',
                           ELECTRIC_STORAGE_DIR=str(self.path / 'electric'),
                           ELECTRIC_MANUAL_TABLE_PUBLISHING='true',
                           ELECTRIC_USAGE_REPORTING='false', ELECTRIC_TELEMETRY='disabled',
                           RELEASE_DISTRIBUTION='none', RELEASE_TMP=str(self.path),
                           RELEASE_COOKIE='atelier-seulement', ERL_FLAGS='+S 2:2 +SDio 1 +SDcpu 1')
        with (self.path / 'electric.log').open('wb') as log:
            process = subprocess.Popen([str(ELECTRIC), 'start'], env=environment, cwd=self.path,
                                       stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
            try:
                base = f'http://127.0.0.1:{port}'
                deadline = time.monotonic() + 15
                while process.poll() is None and time.monotonic() < deadline:
                    try:
                        with urllib.request.urlopen(base + '/v1/health', timeout=1):
                            break
                    except (OSError, urllib.error.URLError):
                        time.sleep(0.1)
                else:
                    output = (self.path / 'electric.log').read_text()[-2000:]
                    raise RuntimeError(f'Electric indisponible dans la recette : {output}')
                yield base, secret
            finally:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


class Qualification(unittest.TestCase):
    def test_components_and_reconciliation(self):
        with tempfile.TemporaryDirectory(prefix='td-', dir='/tmp') as tmp:
            fixture = Fixture(Path(tmp))
            endpoint = fixture.path / 'driver.sock'
            # L’atelier exécute la recette sous son UID avec un socket privé
            # sous /tmp. Le contrôle des parents de production reste testé à part.
            trusted = ted_web.trusted
            def trust_fixture(path, **options):
                if path not in {Path('/'), Path('/tmp')}:
                    return trusted(path, **options)

            with fixture.postgres(), patch.object(ted_web, 'trusted', trust_fixture):
                controller = socketserver.UnixStreamServer(str(endpoint), Driver)
                endpoint.chmod(0o600)
                controller.fixture = fixture
                app = ThreadingHTTPServer(('127.0.0.1', 0), Consumer)
                app.fixture = fixture
                with serve(controller), serve(app):
                    adapter = {'socket': str(endpoint), 'target': 'project-independent'}
                    identity = ted_live_evidence.Consumer(
                        f'http://127.0.0.1:{app.server_port}', '/witness', 'consumer-test', str(fixture.web),
                    )
                    initial = ted_web.stateful_request(adapter, 'preflight')
                    before = ted_web.stateful_revision(initial)
                    baseline = ted_web.revision(fixture.web)
                    candidate_path = fixture.path / 'candidate'
                    candidate_path.mkdir()
                    (candidate_path / 'index.html').write_bytes(b'candidate')
                    slot = fixture.path / 'slot'
                    journal = ted_web.prepare(
                        fixture.web, candidate_path, slot, owner=os.geteuid(),
                        expected=baseline, definition={'routes': {'/health': 'index.html'}},
                        source_revision=digest(b'sources'),
                    )
                    journal['stateful_operation'] = digest(b'stable-operation')
                    prepared = ted_web.stateful_request(
                        adapter, 'prepare', operation=journal['stateful_operation'],
                        baseline=before, web=journal['candidate'], source=journal['source_revision'],
                        files={'migration.py': {'content': 'migration additive',
                                                'sha256': digest(b'migration additive')}},
                    )
                    journal['stateful_candidate'] = ted_web.stateful_revision(prepared)
                    transition = ted_web.stateful_request
                    def lost_reply(config, phase, **payload):
                        answer = transition(config, phase, **payload)
                        if phase == 'apply':
                            raise ted_web.WebDeploymentError('ted-stateful-controller-unavailable')
                        return answer

                    with patch.object(ted_web, 'stateful_request', lost_reply):
                        with self.assertRaisesRegex(ted_web.WebDeploymentError, 'controller-unavailable'):
                            ted_web.stateful_transition(adapter, slot, journal, 'apply', 'APPLIED',
                                                        journal['stateful_candidate'])
                    journal = ted_web.read_json(slot / 'intent.json')
                    ted_web.stateful_transition(adapter, slot, journal, 'apply', 'APPLIED',
                                                journal['stateful_candidate'])
                    self.assertEqual(fixture.applies, 1)
                    self.assertEqual(ted_web.revision(fixture.web), baseline)
                    ted_web.activate(fixture.web, slot, journal)
                    proof = ted_live_evidence.verify(
                        identity, journal['candidate'], journal['checks'], components=journal['stateful_candidate'],
                    )
                    self.assertEqual(proof['components'], fixture.revision(True))
                    with self.assertRaisesRegex(ted_live_evidence.LiveEvidenceError, 'revision-divergent'):
                        ted_live_evidence.verify(identity, journal['candidate'], journal['checks'], components=before)
                    with fixture.electric() as (base, secret):
                        fixture.sql('INSERT INTO trial_pin VALUES (42)')
                        url = base + '/v1/shape?offset=-1&table=trial_pin&secret=' + secret
                        deadline = time.monotonic() + 15
                        while True:
                            try:
                                with urllib.request.urlopen(url, timeout=5) as response:
                                    events = json.load(response)
                                break
                            except urllib.error.HTTPError as error:
                                with error:
                                    if error.code != 503 or time.monotonic() >= deadline:
                                        details = error.read(256).decode(errors='replace')
                                        log = (fixture.path / 'electric.log').read_text()[-3000:]
                                        log = log.replace('atelier-seulement', '[masqué]')
                                        raise RuntimeError(
                                            f'Projection Electric indisponible : HTTP {error.code} {details}\n{log}'
                                        ) from None
                                time.sleep(0.1)
                        self.assertTrue(any(event.get('value', {}).get('change_id') in {'42', 42}
                                            for event in events), events)
                    fixture.sql('INSERT INTO business VALUES (2)')
                    ted_web.restore(fixture.web, slot, journal)
                    ted_web.stateful_transition(adapter, slot, journal, 'restore', 'RESTORED', before)
                    ted_live_evidence.verify(identity, baseline, {'/health': digest(b'baseline')}, components=before)
                    self.assertEqual(fixture.restores, 1)
                    self.assertEqual(fixture.sql('SELECT count(*) FROM business'), '2')
                    self.assertFalse(fixture.changed())

    def test_cab_schema_witness_queries_postgresql(self):
        class Cursor:
            def __init__(self, fixture):
                self.fixture = fixture

            def execute(self, query):
                self.rows = [tuple(row.split('|')) for row in self.fixture.sql(query).splitlines()]

            def fetchall(self):
                return self.rows

        with tempfile.TemporaryDirectory(prefix='td-', dir='/tmp') as tmp:
            fixture = Fixture(Path(tmp))
            with fixture.postgres(), patch('django.db.connection', new=MagicMock()) as connection:
                connection.cursor.return_value.__enter__.return_value = Cursor(fixture)
                runtime = {'python/cab_platform/test.py': digest(b'initial')}
                baseline = ted_stateful.cab_components(runtime)
                fixture.sql('INSERT INTO business VALUES (2)')
                self.assertEqual(ted_stateful.cab_components(runtime), baseline)
                fixture.sql('CREATE TABLE trial_pin (change_id bigint PRIMARY KEY)')
                self.assertNotEqual(ted_stateful.cab_components(runtime)['schema'], baseline['schema'])
                fixture.sql('DROP TABLE trial_pin')
                self.assertEqual(ted_stateful.cab_components(runtime), baseline)
                self.assertNotEqual(ted_stateful.cab_components({'other.py': digest(b'change')})['runtime'],
                                    baseline['runtime'])

    def test_controller_preserves_receipt_after_restart(self):
        with tempfile.TemporaryDirectory(prefix='td-', dir='/tmp') as tmp:
            directory = Path(tmp)
            definitions = directory / 'definitions'
            definitions.mkdir()
            journal = directory / 'journal'
            hook = directory / 'deploy'
            hook.write_text(
                '#!' + sys.executable + '\n' +
                'import hashlib, json, pathlib, sys\n'
                'state = pathlib.Path("active")\n'
                'action = sys.argv[1]\n'
                'if action == "apply":\n'
                '    with pathlib.Path("calls").open("a") as out: out.write("apply\\n")\n'
                '    state.write_text("APPLIED")\n'
                'if action == "restore": state.write_text("RESTORED")\n'
                'phase = {"preflight": "BASELINE", "prepare": "PREPARED"}.get(action)\n'
                'if phase is None: phase = state.read_text()\n'
                'revision = b"candidate" if phase in ("PREPARED", "APPLIED") else b"baseline"\n'
                'digest = hashlib.sha256(revision).hexdigest()\n'
                'print(json.dumps(dict(state=phase, runtime=digest, schema=digest,\n'
                '                      migration="postgresql-additive-reversible")))\n'
            )
            hook.chmod(0o700)
            target = 'application-distincte'
            (definitions / (target + '.json')).write_text(json.dumps({'executable': str(hook)}))
            trusted = ted_stateful.trusted
            def trust_fixture(path, **options):
                if path not in {Path('/'), Path('/tmp')}:
                    return trusted(path, **options)

            with patch.object(ted_stateful, 'trusted', trust_fixture):
                controller = ted_stateful.Controller(definitions, journal)
                initial = controller.dispatch('preflight', {'target': target})
                operation = digest(b'controller-operation')
                request = {'target': target, 'operation': operation}
                plan = dict(request, baseline=ted_web.stateful_revision(initial),
                            web=digest(b'web'), source=digest(b'source'),
                            files={'migration.py': {'sha256': digest(b'add'), 'content': 'add'}})
                candidate = controller.dispatch('prepare', plan)
                self.assertEqual(controller.dispatch('prepare', plan), candidate)
                self.assertEqual(controller.dispatch('apply', request)['state'], 'PENDING')
                deadline = time.monotonic() + 5
                while controller.running and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertFalse(controller.running)
                # Recrée le contrôleur avant que le premier ne recueille le statut.
                resumed = ted_stateful.Controller(definitions, journal)
                self.assertEqual(resumed.dispatch('status', request)['state'], 'APPLIED')
                with self.assertRaisesRegex(ted_web.WebDeploymentError, 'effect-protected'):
                    resumed.dispatch('apply', request)
                self.assertEqual((directory / 'calls').read_text().splitlines(), ['apply'])
                self.assertEqual(resumed.dispatch('restore', request)['state'], 'PENDING')
                deadline = time.monotonic() + 5
                while resumed.running and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertEqual(resumed.dispatch('status', request)['state'], 'RESTORED')
                resumed.dispatch('complete', request)
                self.assertEqual(resumed.dispatch('preflight', {'target': target})['state'], 'BASELINE')

    def test_existing_web_witness_keeps_receipt_format(self):
        identity = ted_live_evidence.Consumer('http://127.0.0.1:8080', '/witness', 'app', '/opt/test/web')
        revision = ted_live_evidence.ActiveRevision('app', 'instance', '/opt/test/web', digest(b'web'))
        checks = {'/': digest(b'body')}
        receipt = {'consumer': 'app', 'incarnation': 'instance', 'deployment_root': '/opt/test/web',
                   'digest': revision.digest, 'checks': checks}
        ted_live_evidence.require_reportable(identity, revision, receipt, checks)
        with self.assertRaisesRegex(ted_live_evidence.LiveEvidenceError, 'evidence-required'):
            ted_live_evidence.require_reportable(identity, revision, receipt, checks,
                                                 components=Fixture.revision(False))

    def test_socket_with_group_access_is_refused(self):
        with tempfile.TemporaryDirectory(prefix='td-', dir='/tmp') as tmp:
            endpoint = Path(tmp) / 'driver.sock'
            with socketserver.UnixStreamServer(str(endpoint), Driver):
                endpoint.chmod(0o660)
                with patch.object(ted_web, 'trusted'):
                    with self.assertRaisesRegex(ted_web.WebDeploymentError, 'socket-untrusted'):
                        ted_web.stateful_config({'socket': str(endpoint), 'target': 'independent'})


if __name__ == '__main__':
    if os.environ.get('TMPDIR') != '/cab-tmp':
        sys.exit('Cette recette doit être exécutée dans l’atelier de test CAB.')
    unittest.main(verbosity=2)
