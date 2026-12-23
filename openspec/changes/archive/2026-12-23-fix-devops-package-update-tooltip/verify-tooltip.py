"""Verify the shared status button in the compiled application on all three routes."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import queue
import signal
import subprocess
import sys
import tempfile
from threading import Thread
from urllib.parse import unquote

BOOTSTRAP = r"""
const engine = location.pathname.split('/').pop();
const checked = '2026-12-23T12:00:00Z';
const github = {repository:'openai/codex',url:'https://github.com/openai/codex',name:'Codex CLI',
  major:null,asset:'cli',member:null,metadata_revision:0,local:{managed:true,version:'1.0',path:'/test'},
  remote:{version:'2.0'},outdated:true,error:null,checked_at:checked,operations:[]};
const flatpak = {version:'1.0',commit:'a'.repeat(64),origin:'flathub',ref:'stable'};
const fixtures = {
  health:{initialized:true,state:'READY',version:'4.28.7',csrf_token:'fixture'},
  'devops/package-updates':{admin:true,counts:{apt:1,github:1,flatpak:1},
    refresh:{apt:{state:'idle'},github:{state:'idle'},flatpak:{state:'idle'}}},
  'devops/apt-packages':{admin:true,busy:false,error:null,repositories:[],packages:[{
    package:'chatgpt',name:'Codex',repository:'test',repository_name:'OpenAI',links:[],link_repositories:{},
    metadata_revision:0,local:'1.0',candidate:'2.0',outdated:true,checked_at:checked,operations:[],actions:['update']
  }]},
  'devops/github-packages':{admin:true,packages:[github]},
  'devops/flatpak-packages':{admin:true,packages:[{
    application:'com.getpostman.Postman',name:'Postman',metadata_revision:0,local:flatpak,
    remote:{...flatpak,commit:'b'.repeat(64)},error:null,checked_at:checked,
    operations:[],refresh_pending:false,actions:['update']
  }]}
};
const fetchReal = window.fetch;
window.fetch = async (input, options) => {
  const request = new URL(typeof input==='string'?input:input.url,location.href);
  if (!request.pathname.startsWith('/api/v1/')) return fetchReal(input,options);
  const data = fixtures[request.pathname.slice(8)];
  return new Response(JSON.stringify(data??{}),{status:data?200:404,headers:{'Content-Type':'application/json'}});
};
const assert = (condition, message) => {if (!condition) throw Error(message)};
async function waitFor(selector) {
  for (let attempt=0;attempt<200;attempt++){
    const found=document.querySelector(selector);
    if(found)return found;
    await new Promise(resolve=>setTimeout(resolve,25));
  }
  throw Error('Élément manquant '+selector);
}
window.addEventListener('load',async()=>{
  let result='OK';
  try {
    const button=await waitFor('.package-update-row .package-update-indicator');
    const statusIcons=button.parentElement;
    const label='Mise à jour disponible';
    assert(statusIcons.children.length===2,'pictogrammes Installé et Mise à jour');
    assert(button.textContent.trim()==='' && button.querySelector('svg'),'pictogramme sans texte permanent');
    assert(button.getAttribute('aria-label')===label,'nom accessible');
    assert(button.title===label,'texte de l’infobulle native');
    assert(button.getBoundingClientRect().width===statusIcons.firstElementChild.getBoundingClientRect().width,
           'largeur standard du pictogramme');
    button.click();
    await waitFor('dialog[open]');
  } catch(error) {result=String(error)}
  await fetchReal('/proof/'+engine+'/'+encodeURIComponent(result));
});
"""

ROUTES = {
    'apt': '/devops/system/packages/apt',
    'github': '/devops/system/packages/github',
    'flatpak': '/devops/flatpak/packages/flatpak',
}


def test_browser(binary, route, port, results):
    with tempfile.TemporaryDirectory() as profile:
        url = f'http://127.0.0.1:{port}{route}'
        if binary.endswith('chromium'):
            argv = [binary, '--headless', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
                    '--no-first-run', '--disable-background-networking', f'--user-data-dir={profile}', url]
        else:
            argv = [binary, '--headless', '--no-remote', '--profile', profile, url]
        with tempfile.TemporaryFile() as logs:
            process = subprocess.Popen(argv, stdout=logs, stderr=logs, start_new_session=True)
            try:
                engine, result = results.get(timeout=15)
                if route.split('/')[-1] != engine or result != 'OK':
                    raise RuntimeError(f'{binary} {route}: {result}')
            except queue.Empty as error:
                logs.seek(0)
                raise RuntimeError(f'{binary} {route}: {logs.read().decode(errors="replace")[-1400:]}') from error
            finally:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
        print(f'{Path(binary).name} {route}: pictogramme, nom, titre natif et clic vérifiés', flush=True)


def main(root):
    results = queue.Queue()
    index = (root / 'index.html').read_text(encoding='utf-8')
    (root / 'index.html').write_text(index.replace('</head>', '<script>'+BOOTSTRAP+'</script></head>'),
                                     encoding='utf-8')

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=root, **kwargs)

        def do_GET(self):
            if self.path.startswith('/proof/'):
                _, _, engine, result = self.path.split('/', 3)
                self.send_response(204)
                self.end_headers()
                results.put((engine, unquote(result)))
                return
            if self.path in ROUTES.values():
                self.path = '/index.html'
            super().do_GET()

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            for browser in ('/usr/bin/chromium', '/usr/bin/firefox'):
                for route in ROUTES.values():
                    test_browser(browser, route, server.server_port, results)
        finally:
            server.shutdown()


if __name__ == '__main__':
    main(Path(sys.argv[1]))
