#!/usr/bin/env bash
set -euo pipefail

source_root=${CAB_TEST_DEPLOYMENT:?La qualification exige le worktree TED}
atelier=$(mktemp -d)
pg=/usr/lib/postgresql/17/bin
cleanup(){
  local status=$?
  if [[ $status != 0 && -f "$atelier/postgres.log" ]]; then tail -30 "$atelier/postgres.log"; fi
  "$pg/pg_ctl" -D "$atelier/pg" -m immediate stop >/dev/null 2>&1 || true
  rm -rf "$atelier"
}
trap cleanup EXIT
export PYTHONPATH="$source_root/src:/usr/lib/cab/python-vendor"
export CAB_PIN_TEST_ATELIER="$atelier"

if [[ ${1:-all} != frontend ]]; then
echo "Qualification PostgreSQL"
"$pg/initdb" -D "$atelier/pg" -A trust -U cab --no-locale --encoding=UTF8 --no-instructions
"$pg/pg_ctl" -D "$atelier/pg" -l "$atelier/postgres.log" -o "-h 127.0.0.1 -p 15432 -k $atelier -c wal_level=logical" -w start
/home/devops/python/current/bin/python3 - <<'PY'
import os
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from django.conf import settings
settings.configure(
    SECRET_KEY='recette',
    INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes', 'cab_platform.core'],
    DATABASES={'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres',
                           'USER': 'cab', 'HOST': os.environ['CAB_PIN_TEST_ATELIER'], 'PORT': 15432}},
    DEFAULT_AUTO_FIELD='django.db.models.BigAutoField',
    USE_TZ=True,
)
import django
django.setup()
from django.core.management import call_command
from django.db import connections
from django.test import RequestFactory

from cab_platform import web_views
from cab_platform.core.commands import Refused
from cab_platform.core.models import Actor, Project, Run, SessionArchive, SessionPinProjection
from cab_platform.session_pins import pinned_page, set_pin

call_command('migrate', interactive=False, verbosity=0)
from django.db.migrations.loader import MigrationLoader
migration_state = MigrationLoader(connections['default']).project_state()
assert migration_state.models['cab_core', 'run'].fields['pinned_by'].deconstruct()[1:] == (
    Run._meta.get_field('pinned_by').deconstruct()[1:]
)
pin_model = migration_state.models['cab_core', 'sessionpinprojection']
for field in SessionPinProjection._meta.local_fields:
    assert field.deconstruct()[1:] == pin_model.fields[field.name].deconstruct()[1:], field.name

project = Project.objects.create(id='visible', root='/recette/visible', owner_uid=1)
hidden = Project.objects.create(id='hidden', root='/recette/hidden', owner_uid=1)
alice = Actor.objects.create(id='alice', uid=1, token_hash='a'*64)
bob = Actor.objects.create(id='bob', uid=2, token_hash='b'*64)
alice.projects.add(project)
bob.projects.add(project, hidden)
opened = Run.objects.create(project=project, run_id='OPEN', session_id='native1', actor=bob)
archived = Run.objects.create(project=project, run_id='ARCH', session_id='native2', actor=bob)
outside = Run.objects.create(project=hidden, run_id='OTHER', session_id='native3', actor=bob)

def pin(account):
    try:
        return set_pin(account, project.pk, opened.run_id, True)
    finally:
        connections.close_all()

with ThreadPoolExecutor(max_workers=2) as pool:
    assert list(pool.map(pin, [alice, bob])) == [{'pinned': True}]*2
opened.refresh_from_db()
assert opened.pinned_by == ['alice', 'bob']
assert SessionPinProjection.objects.filter(run=opened).count() == 2
set_pin(alice, project.pk, archived.run_id, True)
SessionArchive.objects.create(run=archived, actor=bob, request_id='archive', evidence={})
set_pin(bob, hidden.pk, outside.run_id, True)

rows, page = pinned_page(alice, '', 1, 1, '')
assert len(rows) == 1 and page == {'total': 2, 'total_pages': 2, 'page': 1}
assert [run.run_id for run in pinned_page(alice, project.pk, 1, 10, 'ARCH')[0]] == ['ARCH']
assert {run.run_id for run in pinned_page(bob, '', 1, 10, '')[0]} == {'OPEN', 'OTHER'}
for check in (
    lambda: pinned_page(alice, hidden.pk, 1, 10, ''),
    lambda: set_pin(alice, hidden.pk, outside.run_id, True),
):
    try:
        check()
    except Refused:
        pass
    else:
        raise AssertionError('Un projet non autorisé aurait dû être refusé')
set_pin(alice, project.pk, archived.run_id, False)
set_pin(alice, project.pk, archived.run_id, False)
assert not SessionPinProjection.objects.filter(run=archived).exists()
assert {run.run_id for run in pinned_page(alice, '', 1, 10, '')[0]} == {'OPEN'}

request = RequestFactory().get('/api/v1/sync/session-pins', {
    'table': 'runs', 'columns': 'pinned_by', 'where': 'true', 'offset': '-1',
})
with patch.object(web_views, 'principal', return_value=alice), patch.object(
    web_views, 'config', return_value={'electric_secret': 'recette'}
), patch('httpx.get') as electric:
    electric.return_value.status_code = 200
    electric.return_value.content = b'[]'
    electric.return_value.headers = {}
    assert web_views.sync_session_pins(request).status_code == 200
    params = electric.call_args.kwargs['params']
    assert params['table'] == 'session_pin_projection'
    assert params['columns'] == 'id,project_id,run_key'
    assert params['where'] == "actor_id = 'alice' AND project_id IN ('visible')"
with patch.object(web_views, 'principal', side_effect=Refused('authentication-required', 401)), patch('httpx.get') as electric:
    assert web_views.sync_session_pins(request).status_code == 403
    electric.assert_not_called()
with connections['default'].cursor() as cursor:
    cursor.execute("SELECT relreplident FROM pg_class WHERE relname = 'session_pin_projection'")
    assert cursor.fetchone() == ('f',)
print('PostgreSQL · migration, écriture concurrente, archivage, portée et requête Electric vérifiés', flush=True)

import json
from pathlib import Path
import subprocess
import time
import httpx

with connections['default'].cursor() as cursor:
    cursor.execute('CREATE PUBLICATION electric_publication_default FOR TABLE session_pin_projection')
electric_root = Path('/usr/lib/cab/electric')
target = 'http://127.0.0.1:18791'
workshop = Path(os.environ['CAB_PIN_TEST_ATELIER'])
environment = {
    **os.environ,
    'DATABASE_URL': 'postgresql://cab:recette@127.0.0.1:15432/postgres?sslmode=disable',
    'ELECTRIC_DATABASE_URL': 'postgresql://cab:recette@127.0.0.1:15432/postgres?sslmode=disable',
    'ELECTRIC_SECRET': 'cab-recette-epingle',
    'ELECTRIC_PORT': '18791',
    'ELECTRIC_BIND_ADDRESS': '127.0.0.1',
    'ELECTRIC_STORAGE_DIR': str(workshop / 'electric-data'),
    'ELECTRIC_MANUAL_TABLE_PUBLISHING': 'true',
    'ELECTRIC_USAGE_REPORTING': 'false',
    'ELECTRIC_TELEMETRY': 'disabled',
    'ELIXIR_ERL_OPTIONS': '+S 2:2',
    'ERL_CRASH_DUMP': str(workshop / 'electric-crash.log'),
}
log = workshop / 'electric.log'
with log.open('wb') as stream:
    process = subprocess.Popen([str(electric_root / 'bin/entrypoint'), 'start'],
                               cwd=electric_root, env=environment, stdout=stream, stderr=subprocess.STDOUT)

def shape(account, params):
    with patch.object(web_views, 'principal', return_value=account), patch.object(
        web_views, 'config', return_value={'electric_secret': 'cab-recette-epingle', 'electric_port': 18791}
    ):
        return web_views.sync_session_pins(RequestFactory().get('/api/v1/sync/session-pins', params))

def changes(response, operation):
    return [message for message in json.loads(response.content)
            if message.get('headers', {}).get('operation') == operation]

def next_cursor(response):
    return {'handle': response['electric-handle'], 'offset': response['electric-offset']}

def wait_delta(params, operation, matches):
    for _ in range(80):
        response = shape(alice, params)
        assert response.status_code == 200, response.status_code
        for message in changes(response, operation):
            if matches(message):
                return response, message['key']
        params = next_cursor(response)
        time.sleep(0.1)
    raise AssertionError(f'Projection Electric absente pour {operation}')

try:
    for _ in range(100):
        if process.poll() is not None:
            raise RuntimeError('Electric de recette arrêté')
        try:
            if httpx.get(target + '/v1/health', timeout=1).status_code == 200:
                break
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    else:
        raise RuntimeError('Electric de recette indisponible')
    initial = shape(alice, {'offset': '-1', 'where': 'true'})
    assert initial.status_code == 200, initial.status_code
    assert {row['value']['run_key'] for row in changes(initial, 'insert')} == {'OPEN'}
    initial_bob = shape(bob, {'offset': '-1'})
    assert initial_bob.status_code == 200, initial_bob.status_code
    assert {row['value']['run_key'] for row in changes(initial_bob, 'insert')} == {'OPEN', 'OTHER'}
    set_pin(alice, project.pk, archived.run_id, True)
    insertion, row_key = wait_delta(next_cursor(initial), 'insert',
                                    lambda message: message['value']['run_key'] == archived.run_id)
    set_pin(alice, project.pk, archived.run_id, False)
    wait_delta(next_cursor(insertion), 'delete', lambda message: message['key'] == row_key)
    print('Electric réel · épingles filtrées, ajout et retrait répliqués', flush=True)
except Exception:
    print(log.read_text(errors='replace')[-6000:], flush=True)
    raise
finally:
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()

PY
fi

if [[ ${1:-all} == postgres ]]; then exit 0; fi
echo "Qualification frontend"
node=/home/devops/node/current/bin/node
deps=${2:-/usr/lib/cab/frontend-dev/node_modules}
mkdir "$atelier/frontend"
cp -R "$source_root/frontend/." "$atelier/frontend"
ln -s "$deps" "$atelier/frontend/node_modules"
(
  cd "$atelier/frontend"
  "$node" "$deps/typescript/bin/tsc" --noEmit
  "$node" "$deps/vite/bin/vite.js" build --outDir "$atelier/web"
)

cat > "$atelier/browser.mjs" <<'JS'
import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {mkdir,readFile} from 'node:fs/promises'
import {createServer} from 'node:http'
import {join} from 'node:path'

const workshop=process.env.CAB_PIN_TEST_ATELIER
const project={id:'fixture-db',identifier:'fixture',name:'Projet de recette',root:'/fixture',creation_state:'READY'}
const session=id=>({project_id:project.id,run_id:id,session_id:'native-'+id,mode:'direct',state:'WORKING',
  suspension:'',archived:id==='ARCH',archived_at:id==='ARCH'?'2026-01-02T00:00:00Z':null,change:'recette',
  updated:'2026-01-01T00:00:00Z',generation:1,stage:3,tasks_done:1,tasks_total:2})
const sessions=[session('OPEN'),session('ARCH')]
const page=rows=>({sessions:rows,page:1,total_pages:1,total:rows.length})
const preview=`<!doctype html><meta charset="utf-8">
<iframe width="390" height="720" src="/projects/sessions"></iframe>
<script>
const frame=document.querySelector('iframe')
const doc=()=>frame.contentDocument
const wait=async(read,label)=>{
  for(let i=0;i<240;i++){
    const value=read()
    if(value)return value
    await new Promise(resolve=>setTimeout(resolve,50))
  }
  const progress=Array.from(doc().querySelectorAll('.table-tabs a')).map(el=>el.textContent+' '+el.getAttribute('aria-current'))
  const buttons=Array.from(doc().querySelectorAll('.session-pin-button')).map(el=>[el.getAttribute('aria-label'),el.disabled,Boolean(el.closest('[hidden]'))])
  throw Error(label+' · '+doc().location.pathname+doc().location.search+' · '+JSON.stringify({progress,buttons,table:shown('.table-wrap')?.textContent?.slice(0,200),status:Array.from(doc().querySelectorAll('[role="alert"],[role="status"]')).map(el=>el.textContent).slice(0,8)}))

}
const shown=selector=>Array.from(doc().querySelectorAll(selector)).find(el=>!el.closest('[hidden]'))
const tab=label=>Array.from(doc().querySelectorAll('.table-tabs a')).find(el=>el.textContent===label)
const star=id=>shown('.session-pin-button[aria-label$=" '+id+'"]')
const check=(value,label)=>{if(!value)throw Error(label)}
const submit=result=>fetch('/result',{method:'POST',body:JSON.stringify(result)})
async function scenario(){
  await wait(()=>star('OPEN')&&!star('OPEN').disabled,'Étoile ouverte disponible')
  check(Array.from(doc().querySelectorAll('.table-tabs a')).map(el=>el.textContent).join(',')==='Ouvertes,Archivées,Épinglées','Ordre des onglets')
  const header=shown('.session-pin-column th, th.session-pin-column .session-pin-star')
  const line=star('OPEN').firstElementChild
  const css=el=>frame.contentWindow.getComputedStyle(el)
  check(parseFloat(css(header).fontSize)-parseFloat(css(line).fontSize)===1,'Taille de l’étoile de ligne')
  check(css(header).color!==css(line).color,'Couleur inactive')
  star('OPEN').focus()
  check(doc().activeElement===star('OPEN'),'Bouton accessible au clavier')
  star('OPEN').click()
  await wait(()=>star('OPEN').getAttribute('aria-pressed')==='true','Épingle ouverte synchronisée')
  check(css(header).color===css(line).color,'Couleur jaune identique')
  tab('Archivées').click()
  await wait(()=>star('ARCH')&&!star('ARCH').disabled,'Étoile archivée disponible')
  star('ARCH').click()
  await wait(()=>star('ARCH').getAttribute('aria-pressed')==='true','Épingle archivée synchronisée')
  tab('Épinglées').click()
  await wait(()=>star('ARCH')&&star('OPEN'),'Onglet global avec les deux états')
  frame.src='/projects/fixture-db/sessions?status=pinned'
  await wait(()=>doc().location.pathname==='/projects/fixture/sessions'&&star('OPEN')&&star('ARCH')&&!star('ARCH').disabled,'Épingles du projet après rechargement')
  star('ARCH').click()
  await wait(()=>!star('ARCH')&&star('OPEN'),'Retrait de l’épingle du projet')
  tab('Archivées').click()
  await wait(()=>star('ARCH')?.getAttribute('aria-pressed')==='false','Étoile de l’archive désactivée')
  tab('Ouvertes').click()
  await wait(()=>star('OPEN')?.getAttribute('aria-pressed')==='true','Étoile ouverte du projet conservée')
  await submit({ok:true})
}
scenario().catch(error=>submit({error:error.message}))
</script>`

async function checkBrowser(browser,args){
  const pins=new Set()
  let offset=0
  const deltas=[]
  const requests={}
  let report
  const result=new Promise(resolve=>{report=resolve})
  const server=createServer(async(req,res)=>{
    const url=new URL(req.url,'http://127.0.0.1')
    const json=data=>res.writeHead(200,{'content-type':'application/json','connection':'close'}).end(JSON.stringify(data))
    requests[url.pathname]=(requests[url.pathname]||0)+1
    const body=async()=>{const parts=[];for await(const part of req)parts.push(part);return JSON.parse(Buffer.concat(parts))}
    try{
      if(url.pathname==='/recette')return res.writeHead(200,{'content-type':'text/html'}).end(preview)
      if(url.pathname==='/result'){report(await body());return json({})}
      if(url.pathname==='/api/v1/health')return json({initialized:true,state:'READY',csrf_token:'recette'})
      if(url.pathname==='/api/v1/projects')return json({projects:[project]})
      if(url.pathname==='/api/v1/closures')return json({evaluations:[]})
      if(url.pathname==='/api/v1/session-archives')return json(page([sessions[1]]))
      if(url.pathname==='/api/v1/session-pins')return json(page(sessions.filter(row=>pins.has(row.run_id))))
      const match=url.pathname.match(/^\/api\/v1\/projects\/fixture-db\/runs\/(OPEN|ARCH)\/pin$/)
      if(match){
        const {pinned}=await body()
        const id=match[1]
        if(pinned)pins.add(id)
        else pins.delete(id)
        deltas.push({key:id,value:{id,project_id:project.id,run_key:id},headers:{operation:pinned?'insert':'delete'}})
        offset++
        return json({pinned})
      }
      if(url.pathname.startsWith('/api/v1/sync/')){
        const name=url.pathname.split('/').at(-1)
        if(!['session-pins','project-sessions','sessions','project-archives'].includes(name)){
          return res.writeHead(403).end()
        }
        const requested=url.searchParams.get('offset')
        const first=!requested||requested==='-1'
        const pinShape=name==='session-pins'
        if(!first)await new Promise(resolve=>setTimeout(resolve,150))
        const operation=(id,value)=>({key:id,value,headers:{operation:'insert'}})
        const relevant=name==='project-sessions'||name==='sessions'?[sessions[0]]:name==='project-archives'?[sessions[1]]:[]
        const shape=pinShape
          ? first?[...pins].map(id=>operation(id,{id,project_id:project.id,run_key:id})):deltas.slice(Number(requested.split('_')[0]))
          : first?relevant.map(row=>operation(row.run_id,row)):[]
        res.setHeader('cache-control','no-store')
        res.setHeader('electric-cursor',String(Date.now()))
        res.setHeader('electric-up-to-date','true')
        res.setHeader('electric-schema','{}')
        res.setHeader('electric-handle','fixture-'+name)
        res.setHeader('electric-offset',(pinShape?offset:0)+'_0')
        return json([...shape,{headers:{control:'up-to-date'}}])
      }
      if(url.pathname.startsWith('/api/'))return json({})
      if(url.pathname.startsWith('/assets/')){
        res.setHeader('content-type',url.pathname.endsWith('.css')?'text/css':'text/javascript')
        return res.end(await readFile(join(workshop,'web',url.pathname)))
      }
      return res.writeHead(200,{'content-type':'text/html'}).end(await readFile(join(workshop,'web/index.html')))
    }catch(error){report({error:error.message});res.writeHead(500).end()}
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  const child=spawn('/usr/bin/'+browser,[...args,'http://127.0.0.1:'+server.address().port+'/recette'],{stdio:['ignore','ignore','pipe']})
  let diagnostics=''
  child.stderr.on('data',data=>{diagnostics=(diagnostics+data).slice(-2000)})
  child.once('error',error=>report({error:error.message}))
  child.once('exit',code=>report({error:'Navigateur arrêté '+code+' · '+diagnostics}))
  const timeout=setTimeout(()=>report({error:'Recette expirée · '+diagnostics}),45000)
  try{
    const observed=await result
    assert.equal(observed.ok,true,browser+' · '+observed.error+' · '+JSON.stringify(requests))
    console.log(browser+' · les étoiles et les trois onglets fonctionnent aux deux portées')
  }finally{
    clearTimeout(timeout)
    if(child.pid&&child.exitCode===null&&child.signalCode===null){
      const stopped=once(child,'exit')
      child.kill()
      await stopped
    }
    server.closeAllConnections()
    await new Promise(resolve=>server.close(resolve))
  }
}
await mkdir(join(workshop,'firefox'))
await checkBrowser('chromium',['--headless','--disable-dev-shm-usage','--no-sandbox','--user-data-dir='+join(workshop,'chromium')])
await checkBrowser('firefox',['--headless','--profile',join(workshop,'firefox'),'--no-remote'])
JS

"$node" "$atelier/browser.mjs"
