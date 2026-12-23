"""Recette Chromium et Firefox sur une page locale de l'espace jetable."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import signal
import subprocess
import tempfile
import threading
from urllib.parse import parse_qs, urlsplit

ENGINES = {
    'chromium': ('/usr/bin/chromium', 'HeadlessChrome'),
    'firefox': ('/usr/bin/firefox-esr', 'Firefox'),
}
MARKER = 'CAB browser qualification'
seen = {engine: threading.Event() for engine in ENGINES}
done = threading.Event()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send(self, code, body, mime):
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        target = urlsplit(self.path)
        engine = parse_qs(target.query).get('engine', [''])[0]
        if target.path == '/fixture' and engine in ENGINES:
            self.send(200, f'<p id="marker">{MARKER}</p><script>'
                      f'if(document.querySelector("#marker").textContent==={json.dumps(MARKER)})'
                      f'fetch("/seen?engine={engine}");</script>', 'text/html')
        elif target.path == '/seen' and engine in ENGINES:
            if ENGINES[engine][1] in self.headers.get('User-Agent', ''):
                seen[engine].set()
            self.send(200, '', 'text/plain')
        elif target.path == '/result' and done.is_set() and all(item.is_set() for item in seen.values()):
            self.send(200, json.dumps({'both_browsers_passed': True}), 'application/json')
        else:
            self.send(503, '', 'text/plain')


def verify(engine):
    binary, _ = ENGINES[engine]
    with tempfile.TemporaryDirectory(prefix=engine + '-profile-') as profile:
        if engine == 'chromium':
            flags = ['--headless', '--no-sandbox', '--disable-dev-shm-usage', '--user-data-dir=' + profile]
        else:
            flags = ['--headless', '--no-remote', '--profile', profile]
        process = subprocess.Popen([binary, *flags, 'http://127.0.0.1:8080/fixture?engine=' + engine],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            if not seen[engine].wait(55):
                raise RuntimeError(f'{engine} n’a pas rendu la page de recette')
        finally:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()


with ThreadingHTTPServer(('0.0.0.0', 8080), Handler) as server:
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        for engine in ENGINES:
            verify(engine)
        done.set()
        worker.join()
    finally:
        server.shutdown()
