"""Vérifie les deux entrées de l’alignement sur une origine HTTP non locale."""
import functools
import http.server
import json
import re
import subprocess
import sys
import threading
from collections import Counter
from pathlib import Path


HTML = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>Recette HTTP CAB</title></head>
<body data-result="pending"><div id="root"></div>
<script type="module" src="/src/recette-http.tsx"></script></body></html>
"""

FIXTURE = r"""
import React from 'react'
import {createRoot} from 'react-dom/client'
import {GitBranchesOverview} from './GitBranchesOverview'

function waitFor<T>(check:()=>T|undefined):Promise<T>{
  return new Promise((resolve,reject)=>{
    let count=0
    const timer=setInterval(()=>{
      const value=check()
      if(value){clearInterval(timer);resolve(value)}
      else if(++count>150){clearInterval(timer);reject(Error('Élément attendu absent'))}
    },25)
  })
}

function button(label:string){
  return Array.from(document.querySelectorAll('button'))
    .find(node=>node.textContent===label&&!node.disabled)
}

async function run(){
  if(location.protocol!=='http:' || location.hostname!=='cab-recette.test' || window.isSecureContext)
    throw Error('L’origine doit être un HTTP non local et non sécurisé')
  if(typeof crypto.randomUUID!=='undefined' || typeof crypto.getRandomValues!=='function')
    throw Error('Le navigateur ne reproduit pas les capacités du poste distant')
  createRoot(document.querySelector('#root')!)
    .render(<GitBranchesOverview projectId="recette" branch="main" count={2}/>)
  ;(await waitFor(()=>button('main (2)'))).click()
  ;(await waitFor(()=>button('Alignement des branches'))).click()
  const dialog=await waitFor(()=>document.querySelector<HTMLDialogElement>(
    'dialog[aria-label="Alignement des branches"][open]')??undefined)
  await waitFor(()=>dialog.textContent?.includes('2 branches locales')||undefined)
  const receipt=dialog.querySelector('details')
  if(!receipt)throw Error('Reçu absent')
  receipt.querySelector('summary')?.click()
  const readId=()=>receipt.querySelector('code')?.textContent??''
  const first=readId()
  ;(await waitFor(()=>button('Nouveau parcours'))).click()
  const next=await waitFor(()=>readId()!==first?readId()||undefined:undefined)
  const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/
  if(!uuid.test(first)||!uuid.test(next))throw Error('Identifiant de reçu invalide')
  document.body.dataset.first=first
  document.body.dataset.next=next
  document.body.dataset.result='passed'
}
void run().catch(error=>{document.body.dataset.result='failed';document.body.append(String(error))})
"""


class FixtureServer(http.server.SimpleHTTPRequestHandler):
    def log_message(self, _format, *args):
        return

    def send_json(self, value):
        raw = json.dumps(value).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if not self.path.startswith('/api/v1/'):
            return super().do_GET()
        self.server.reads[self.path] += 1
        if self.path.endswith('/health'):
            self.send_json({'csrf_token': 'recette'})
        elif self.path.endswith('/git/branches'):
            self.send_json({'content': 'main', 'branch_count': 2, 'can_align': True})
        elif self.path.endswith('/git/alignment-preview'):
            self.send_json({'branch_count': 2, 'worktree_count': 1, 'inventory': []})
        elif '/git/alignment-guided/' in self.path:
            self.send_json({'receipts': []})
        else:
            self.send_error(404)

    def do_POST(self):
        self.server.mutations.append(self.path)
        self.send_error(405)


def run(root):
    frontend = root / 'frontend'
    subprocess.run(['/usr/bin/npm', '--prefix', str(frontend), 'run', 'build'], check=True)
    browser_source = root / 'browser'
    (browser_source / 'index.html').write_text(HTML, encoding='utf-8')
    (browser_source / 'src/recette-http.tsx').write_text(FIXTURE, encoding='utf-8')
    dist = root / 'http-build'
    subprocess.run(['/usr/bin/node', str(browser_source / 'node_modules/vite/bin/vite.js'), 'build',
                    '--outDir', str(dist), '--emptyOutDir'], cwd=browser_source, check=True)

    handler = functools.partial(FixtureServer, directory=dist)
    with http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        server.reads = Counter()
        server.mutations = []
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f'http://cab-recette.test:{server.server_port}/'
        try:
            browser = subprocess.run(
                ['/usr/bin/chromium', '--headless', '--no-sandbox', '--disable-gpu',
                 '--disable-dev-shm-usage', '--no-proxy-server',
                 '--host-resolver-rules=MAP cab-recette.test 127.0.0.1',
                 '--virtual-time-budget=8000', '--dump-dom', url],
                capture_output=True, text=True, timeout=40)
        finally:
            server.shutdown()
            thread.join()
    assert browser.returncode == 0 and 'data-result="passed"' in browser.stdout, (
        browser.stdout[-2500:] + browser.stderr[-1800:])
    identifiers = re.findall(r'data-(?:first|next)="([0-9a-f-]+)"', browser.stdout)
    assert len(set(identifiers)) == 2
    for request in identifiers:
        assert server.reads['/api/v1/projects/recette/git/alignment-guided/' + request]
    assert not server.mutations, server.mutations
    print(f'Chromium : {url}, contexte non sécurisé, deux UUID de reçu valides, aucune requête POST.')


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
