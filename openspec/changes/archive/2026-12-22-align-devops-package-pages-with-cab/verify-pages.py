"""Compare the five DevOps headings with the Incidents page in Chromium."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from threading import Thread
from urllib.parse import urlsplit
from urllib.request import urlopen


mode = sys.argv[1]
live = mode in {'live', 'baseline'}
origin = 'http://127.0.0.1:8790'
packages = '/devops/system/packages'
reference = '/projects/incidents'
routes = {
    '/devops/system': ('Navigation Système', 'Système'),
    packages: ('Sources de paquets', 'Paquets'),
    packages + '/apt': ('Sources de paquets', 'APT'),
    packages + '/github': ('Sources de paquets', 'Github'),
    '/devops/flatpak/packages/flatpak': ('Sources de paquets', 'Flatpak'),
}
apis = {f'/api/v1/devops/{kind}-packages': kind for kind in ('apt', 'github', 'flatpak')}
date = '2026-12-22T10:00:00Z'
keys = [{'fingerprint': digit * 40, 'expires': date} for digit in ('a', 'b', 'c')]
details = {'version': '2', 'commit': 'current', 'ref': 'app/example', 'origin': 'flathub'}
samples = {
    'apt': {
        'admin': True, 'busy': False, 'error': None, 'packages': [
            {'name': 'Codex', 'package': 'chatgpt', 'repository_name': 'OpenAI', 'local': '1',
             'candidate': '1', 'checked_at': date, 'actions': [], 'operations': [], 'links': []},
        ],
        'repositories': [
            {'id': 'debian', 'name': 'Debian', 'uri': 'https://example.org/debian', 'suite': 'trixie',
             'active': True, 'configurable': True, 'checked_at': date, 'keys': keys, 'operations': []},
        ],
    },
    'github': {'admin': True, 'packages': [
        {'repository': 'org/app', 'name': 'App', 'url': 'https://github.com/org/app', 'local': {'version': '1'},
         'remote': None, 'checked_at': date, 'operations': [], 'outdated': False, 'error': None},
    ]},
    'flatpak': {'admin': True, 'packages': [
        {'application': 'org.example.App', 'name': 'App', 'local': details, 'remote': details,
         'checked_at': date, 'error': None, 'actions': [], 'refresh_pending': False, 'operations': []},
        {'application': 'org.example.Absent', 'name': 'Absent Unit', 'local': None, 'remote': details,
         'checked_at': date, 'error': None, 'actions': [], 'refresh_pending': False, 'operations': []},
    ]},
}
if live:
    from cab_platform.client import Client

    samples = {kind: Client().get(path.removeprefix('/api/v1/')) for path, kind in apis.items()}
    keys = next(row['keys'] for row in samples['apt']['repositories'] if row['name'] == 'Debian')
counts = {kind: sum(bool(row.get('local')) for row in data['packages']) for kind, data in samples.items()}
fixture = r'''<!doctype html><meta charset="utf-8"><pre id="result">WAIT</pre><iframe height="980" style="border:0"></iframe>
<script>
const routes=ROUTES, reference=REFERENCE, expected=COUNTS, fingerprints=KEYS, baseline=BASELINE;
const frame=document.querySelector('iframe');
const doc=()=>frame.contentDocument;
const result=document.getElementById('result');
const check=(condition,label)=>{if(!condition)throw Error(label)};
async function wait(read,label){
  for(let i=0;i<200;i++){
    const found=read();
    if(found)return found;
    await new Promise(resolve=>setTimeout(resolve,30));
  }
  throw Error(label+' · '+doc()?.body?.innerText.slice(0,200));
}
async function page(path,heading,menu){
  frame.src=path;
  await wait(()=>frame.contentWindow.location.pathname===path&&doc().querySelector('h1')?.textContent===heading,'Titre '+path);
  return wait(()=>doc().querySelector('nav[aria-label="'+menu+'"]'),'Menu '+path);
}
function measure(menu){
  const title=doc().querySelector('h1');
  const css=frame.contentWindow.getComputedStyle(title);
  return {font:css.fontFamily,size:css.fontSize,weight:css.fontWeight,line:css.lineHeight,
          gap:Math.round((title.getBoundingClientRect().top-menu.getBoundingClientRect().bottom)*100)/100};
}
const results={};
async function run(){
  for(const width of [1440,390]){
    frame.width=width;
    const target=measure(await page(reference,'Incidents','Projets'));
    const measured={};
    for(const [path,[nav,title]] of Object.entries(routes)){
      const sample=measure(await page(path,title,nav));
      measured[title]=sample;
      if(!baseline){
        for(const key of ['font','size','weight','line'])check(sample[key]===target[key],title+' '+key+' '+JSON.stringify({sample,target}));
        check(Math.abs(sample.gap-target.gap)<=1,title+' espacement '+JSON.stringify({sample,target}));
      }
    }
    results[width]={target,measured};
  }
  if(baseline)return;
  frame.width=1440;
  await page('/devops/system/packages','Paquets','Sources de paquets');
  for(const kind of ['apt','github','flatpak']){
    const card=await wait(()=>doc().querySelector('article[aria-labelledby="devops-system-'+kind+'"]'),'Bloc '+kind);
    const value=label=>[...card.querySelectorAll('dt')].find(x=>x.textContent===label)?.nextElementSibling?.textContent;
    await wait(()=>value('Logiciels installés')===String(expected[kind]),'Compteur '+kind);
    check(value('Source')==='Catalogue CAB','Source '+kind);
    check(card.querySelector('h2 a')?.getAttribute('href')===(kind==='flatpak'?'/devops/flatpak/packages/flatpak':'/devops/system/packages/'+kind),'Lien du titre '+kind);
    check(![...card.querySelectorAll('a')].some(x=>x.textContent.includes('Inventaire')),'Pied '+kind);
  }
  for(const kind of ['apt','github','flatpak']){
    const path=kind==='flatpak'?'/devops/flatpak/packages/flatpak':'/devops/system/packages/'+kind;
    await page(path,routes[path][1],'Sources de paquets');
    const cells=await wait(()=>{const rows=doc().querySelectorAll('td[data-label="État"]');return rows.length&&rows},'États '+kind);
    for(const cell of cells){
      const icon=cell.querySelector('button[title][aria-label] svg');
      check(icon&&!cell.textContent.trim(),'Pictogramme '+kind);
    }
    if(kind!=='apt')continue;
    const tabs=doc().querySelector('nav[role="tablist"][aria-label="Gestion APT"]');
    check(tabs.classList.contains('table-tabs'),'Style onglets CAB');
    const first=tabs.querySelector('[aria-selected="true"]');
    first.focus();
    first.dispatchEvent(new frame.contentWindow.KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
    await wait(()=>tabs.querySelector('[aria-selected="true"]')?.textContent==='Dépôts','Navigation clavier');
    const row=await wait(()=>[...doc().querySelectorAll('tbody tr')].find(row=>row.querySelector('td button')?.textContent==='Debian'),'Dépôt Debian');
    const key=row.querySelector('td[data-label="Clé GPG"] button');
    check(key&&key.children.length<=2,'Résumé GPG');
    check((key.textContent.match(/[0-9a-f]{40}/gi)??[]).length===1,'Une seule empreinte visible');
    key.click();
    const sheet=await wait(()=>doc().querySelector('dialog[open]'),'Fiche des clés');
    for(const item of fingerprints)check(sheet.textContent.includes(item.fingerprint),'Clé complète dans la fiche');
  }
  results.catalogues=expected;
  results.keys=fingerprints.length;
}
run().then(()=>{result.textContent='PASS '+JSON.stringify(results)})
     .catch(error=>{result.textContent='FAIL '+error.message+' '+JSON.stringify(results)});
</script>'''
fixture = fixture.replace('ROUTES', json.dumps(routes)).replace('REFERENCE', json.dumps(reference))
fixture = fixture.replace('COUNTS', json.dumps(counts)).replace('KEYS', json.dumps(keys))
fixture = fixture.replace('BASELINE', json.dumps(mode == 'baseline'))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_body(self, body, mime):
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def json_body(self, value):
        self.send_body(json.dumps(value).encode(), 'application/json')

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/recette':
            return self.send_body(fixture.encode(), 'text/html; charset=utf-8')
        if path in apis:
            return self.json_body(samples[apis[path]])
        if path.startswith('/api/v1/devops/apt-repositories/') and path.endswith('/packages') and live:
            return self.json_body(Client().get(path.removeprefix('/api/v1/'), page=1))
        if path in ('/api/v1/projects', '/api/v1/project-incidents') and live:
            return self.json_body(Client().get(path.removeprefix('/api/v1/')))
        if path == '/api/v1/projects':
            return self.json_body({'projects': []})
        if path == '/api/v1/health':
            return self.json_body({'initialized': True, 'state': 'READY', 'csrf_token': 'fixture'}) if not live else self.serve_live(path)
        if path == '/api/v1/cab-version' and live:
            return self.serve_live(path)
        if path.startswith('/api/v1/'):
            return self.json_body({})
        if path in routes or path == reference or re.fullmatch(r'/assets/[A-Za-z0-9._/-]+', path):
            if live:
                return self.serve_live(path)
            web = Path(sys.argv[2])
            name = path.removeprefix('/') if path.startswith('/assets/') else 'index.html'
            mime = 'text/html' if name.endswith('.html') else 'text/css' if name.endswith('.css') else 'text/javascript'
            return self.send_body((web / name).read_bytes(), mime)
        self.send_error(404)

    def serve_live(self, path):
        with urlopen(origin + path, timeout=8) as response:
            self.send_body(response.read(), response.headers.get('Content-Type', 'application/octet-stream'))


with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        temporary = None
        if live and not os.getenv('TMPDIR'):
            temporary = Path.cwd() / 'tmp'
        with tempfile.TemporaryDirectory(prefix='cab-package-pages-', dir=temporary) as profile:
            result = subprocess.run(['/usr/bin/chromium', '--headless', '--disable-gpu', '--no-sandbox',
                                     '--disable-background-networking', '--no-first-run',
                                     '--user-data-dir=' + profile, '--dump-dom', '--virtual-time-budget=36000',
                                     f'http://127.0.0.1:{server.server_port}/recette'],
                                    check=True, capture_output=True, text=True, timeout=75)
        proof = re.search(r'<pre id="result">(.*?)</pre>', result.stdout, re.S)
        assert proof, 'Preuve Chromium absente'
        print(proof[1])
        assert proof[1].startswith('PASS '), proof[1]
    finally:
        server.shutdown()
        worker.join(timeout=3)
