"""Qualify the Flatpak catalogue form in Chromium."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from threading import Thread
from urllib.parse import urlsplit
from urllib.request import urlopen


live = sys.argv[1] == 'live'
origin = 'http://127.0.0.1:8790'
route = '/devops/flatpak/packages/flatpak'
api = '/api/v1/devops/flatpak-packages'
repo = {'version': '2', 'commit': 'current', 'ref': 'app/org.gimp.GIMP/x86_64/stable', 'origin': 'flathub'}
entry = {'application': 'org.gimp.GIMP', 'name': 'GIMP', 'local': None, 'remote': repo,
         'checked_at': '2026-12-22T10:00:00Z', 'error': None, 'actions': ['install'],
         'refresh_pending': False, 'operations': []}

if live:
    script = (
        "import json,sys;"
        "sys.path[:0]=['/usr/lib/cab/python','/usr/lib/cab/python-vendor'];"
        "from cab_platform.client import Client;"
        "print(json.dumps(Client(admin=True).get('devops/flatpak-packages')))"
    )
    catalog = json.loads(subprocess.check_output(
        ['sudo', '-n', '/usr/bin/python3.13', '-B', '-c', script], text=True, timeout=12,
    ))
    assert catalog['admin'], 'Le relevé administrateur est requis pour la recette live'
else:
    catalog = {'admin': True, 'packages': []}

recipe = r'''<!doctype html><meta charset="utf-8"><pre id="result">WAIT</pre><iframe width="1400" height="1000"></iframe>
<script>
const frame=document.querySelector('iframe');
const result=document.getElementById('result');
const live=LIVE;
const doc=()=>frame.contentDocument;
async function wait(read,label){
  for(let i=0;i<200;i++){
    const found=read();
    if(found)return found;
    await new Promise(resolve=>setTimeout(resolve,30));
  }
  throw Error(label+' · '+doc()?.body?.innerText.slice(0,200));
}
function check(condition,label){if(!condition)throw Error(label)}
async function run(){
  frame.src='/devops/flatpak/packages/flatpak';
  const table=await wait(()=>doc()?.querySelector('table[aria-label="Paquets Flatpak"]'),'Tableau');
  const form=await wait(()=>doc().querySelector('form[aria-label="Ajouter un paquet Flatpak"]'),'Formulaire');
  check(table.compareDocumentPosition(form)&Node.DOCUMENT_POSITION_FOLLOWING,'Formulaire sous le tableau');
  const labels=[...form.querySelectorAll('label')].map(item=>item.textContent.trim());
  check(labels.join('|')==='Nom|Nom de l’application sur Flathub','Libellés '+labels.join('|'));
  check(!doc().body.textContent.includes('Inventaire Flatpak système'),'Bloc Inventaire encore affiché');
  if(!live){
    form.elements.name.value='GIMP';
    form.elements.application.value='org.gimp.GIMP';
    form.querySelector('button[type="submit"]').click();
    await wait(()=>table.textContent.includes('org.gimp.GIMP'),'Nouvelle ligne');
    check(table.querySelector('[aria-label="Installer"]'),'Ajout distinct de l’installation');
    await wait(()=>form.textContent.includes('Application ajoutée au catalogue Flatpak.'),'Confirmation');
  }
  return {route:frame.contentWindow.location.pathname,labels,inventory:false,submission:!live};
}
run().then(value=>{result.textContent='PASS '+JSON.stringify(value)})
     .catch(error=>{result.textContent='FAIL '+error.message});
</script>'''.replace('LIVE', json.dumps(live))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def output(self, body, mime):
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def json_body(self, value):
        self.output(json.dumps(value).encode(), 'application/json')

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/recette':
            return self.output(recipe.encode(), 'text/html; charset=utf-8')
        if path == api:
            return self.json_body(catalog)
        if path == '/api/v1/health':
            if not live:
                return self.json_body({'initialized': True, 'state': 'READY', 'csrf_token': 'fixture'})
        elif path == '/api/v1/cab-version' and live:
            pass
        elif path.startswith('/api/v1/'):
            return self.json_body({})
        elif path != route and not re.fullmatch(r'/assets/[A-Za-z0-9._/-]+', path):
            return self.send_error(404)
        if live:
            with urlopen(origin + path, timeout=8) as response:
                return self.output(response.read(), response.headers.get('Content-Type', 'application/octet-stream'))
        web = Path(sys.argv[2])
        name = path.removeprefix('/') if path.startswith('/assets/') else 'index.html'
        mime = 'text/html' if name.endswith('.html') else 'text/css' if name.endswith('.css') else 'text/javascript'
        return self.output((web / name).read_bytes(), mime)

    def do_POST(self):
        if live or self.path != api:
            return self.send_error(405)
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if data != {'name': 'GIMP', 'application': 'org.gimp.GIMP'}:
            return self.send_error(400)
        catalog['packages'] = [entry]
        return self.json_body(entry)


with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        with tempfile.TemporaryDirectory(prefix='cab-flatpak-registration-') as profile:
            browser = subprocess.run(
                ['/usr/bin/chromium', '--headless', '--disable-gpu', '--no-sandbox',
                 '--disable-background-networking', '--no-first-run', '--user-data-dir=' + profile,
                 '--dump-dom', '--virtual-time-budget=22000', f'http://127.0.0.1:{server.server_port}/recette'],
                check=True, capture_output=True, text=True, timeout=50,
            )
        proof = re.search(r'<pre id="result">(.*?)</pre>', browser.stdout, re.S)
        assert proof, 'Preuve Chromium absente'
        print(proof[1])
        assert proof[1].startswith('PASS '), proof[1]
    finally:
        server.shutdown()
        worker.join(timeout=3)
