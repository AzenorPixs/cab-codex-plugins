#!/usr/bin/env bash
set -euo pipefail

frontend=${1:-frontend}
deps=${2:-/home/devops/datas/cab/frontend/node_modules}
if [[ $# -lt 2 && -d /cab-tmp/pg2-frontend-deps ]]; then
  deps=/cab-tmp/pg2-frontend-deps/node_modules
fi
node=${3:-/usr/bin/node}
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
if [[ -n "${CAB_TEST_DEPLOYMENT:-}" && $# -eq 0 ]]; then
  node=/usr/bin/node
  ln -s "$CAB_TEST_DEPLOYMENT" "$tmp/web"
else
  mkdir "$tmp/frontend"
  cp "$frontend/index.html" "$frontend/package.json" "$frontend/tsconfig.json" "$tmp/frontend/"
  cp -r "$frontend/src" "$tmp/frontend/"
  ln -s "$deps" "$tmp/frontend/node_modules"
  "$node" "$deps/typescript/bin/tsc" --noEmit -p "$tmp/frontend/tsconfig.json"
  "$node" "$deps/vite/bin/vite.js" build "$tmp/frontend" --outDir "$tmp/web"
fi
"$node" --input-type=module - "$tmp" <<'JS'
import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import {createServer} from 'node:http'
import {join} from 'node:path'

const tmp=process.argv[2]
const recipe=`<!doctype html><meta charset="utf-8">
<iframe width="1440" height="800"></iframe>
<script>
const frame=document.querySelector('iframe')
const doc=()=>frame.contentDocument
const wait=async(read,label)=>{
  for(let i=0;i<350;i++){
    const result=read()
    if(result)return result
    await new Promise(resolve=>setTimeout(resolve,50))
  }
  throw Error(label+' · '+doc()?.body?.innerText.slice(0,350))
}
const check=(condition,label)=>{if(!condition)throw Error(label)}
const result=message=>fetch('/result',{method:'POST',body:JSON.stringify(message)})
const button=(text,root=doc())=>[...root.querySelectorAll('button')].find(item=>item.textContent===text)


const dialog=()=>doc().querySelector('dialog[open]')
const getTable=()=>doc().querySelector('table[aria-label^="Paquets"]')
const firstColumn=()=>[...getTable().querySelectorAll('tbody tr[data-label],tbody tr')].filter(row=>
  row.querySelector('td:first-child button')).map(row=>row.querySelector('td:first-child').innerText.trim())
async function visit(path,read){
  frame.src=path
  return wait(read,path)
}
async function scenario(){
  await visit('/devops/database',()=>doc()?.querySelector('#pg-title-17'))
  const cards=[...doc().querySelectorAll('article[aria-labelledby^=pg-title]')]
  check(cards.map(card=>card.getAttribute('aria-labelledby')).join(',')==='pg-title-16,pg-title-17,pg-title-18,pg-title-19','Quatre blocs dans l’ordre')
  const installed=cards[1]
  const link=installed.querySelector('h2 a')
  check(link.href==='https://www.postgresql.org/docs/17/'&&link.querySelector('svg')&&
    link.innerText.includes('PostgreSQL 17'),'Logo et titre liés à la bonne majeure')
  check(link.querySelector('span').style.background&&!cards[0].querySelector('h2 span').style.background,
    'Surbrillance des seuls titres installés')
  const type=[...installed.querySelectorAll('a')].find(item=>item.textContent==='APT')
  const license=button('PostgreSQL',installed)
  check(frame.contentWindow.getComputedStyle(type).color===frame.contentWindow.getComputedStyle(license).color,
    'Mise en évidence commune pour APT et la licence')
  const values=cards[0].querySelectorAll('dl.project-configuration-values dd')
  check(cards[0].querySelectorAll('dl.project-configuration-values').length===1&&values.length===8,
    'Une colonne de libellés et une colonne de valeurs sur huit lignes')
  check([...values].every(cell=>Math.abs(cell.getBoundingClientRect().left-values[0].getBoundingClientRect().left)<1),
    'Les valeurs partagent la même colonne')
  const code=[...cards[0].querySelectorAll('code')].find(item=>item.textContent==='/usr/lib/postgresql/16/bin/postgres')
  const pathRange=doc().createRange()
  pathRange.selectNodeContents(code)
  check(pathRange.getClientRects().length===1&&code.scrollWidth<=code.clientWidth,
    'Le chemin complet du binaire PostgreSQL 16 tient sur une ligne')
  check(installed.querySelector('[aria-label^="Source PostgreSQL 17"]'),'Bascule Debian/PGDG unique')
  await visit('/devops/system/packages/apt',()=>doc()?.querySelector('table[aria-label="Paquets APT gérés"] tbody td button'))
  let rows=[...getTable().querySelectorAll('tbody tr')].filter(row=>row.querySelector('td:first-child button'))
  check(rows.length===5&&rows[0].innerText.includes('postgresql-16')&&rows[4].innerText.includes('postgresql-19'),
    'Cinq variantes APT classées sur Application / Paquet')
  const variant=rows[2]
  check(variant.cells[1].innerText==='PostgreSQL PGDG','PGDG suit Debian à nom identique')
  variant.querySelector('button[aria-label="Éditer"]').click()
  const editor=await wait(dialog,'Fiche PGDG')
  check(editor.innerText.includes('Paquet lié obligatoire · postgresql-client-17'),'Client psql visible')
  const input=editor.querySelector('input')
  Object.getOwnPropertyDescriptor(frame.contentWindow.HTMLInputElement.prototype,'value').set.call(input,'Serveur PGDG')
  input.dispatchEvent(new frame.contentWindow.Event('input',{bubbles:true}))
  button('Enregistrer',editor).click()
  await wait(()=>!dialog()&&firstColumn().at(-1).includes('Serveur PGDG'),'Édition indépendante et reclassement')
  rows=[...getTable().querySelectorAll('tbody tr')].filter(row=>row.querySelector('td:first-child button'))
  rows[0].querySelector('button[aria-label="Actualiser"]').click()
  const refresh=await wait(dialog,'Actualisation d’un paquet absent')
  check(refresh.innerText.includes('est inactif'),'Dépôt inactif explicite')
  button('Confirmer · Actualiser',refresh).click()
  await wait(()=>refresh.innerText.includes('Terminé'),'Reçu du relevé')
  await visit('/devops/system/packages/github',()=>doc()?.querySelector('table[aria-label="Paquets Github"] tbody td button'))
  check(firstColumn().map(row=>row.split('\\n')[0]).join(',')==='Alpha,Alpha,Zoulou','Tri des applications Github')
  check(firstColumn()[0].includes('test/a2'),'Tri naturel du paquet Github à nom égal')
  await visit('/devops/flatpak/packages/flatpak',()=>doc()?.querySelector('table[aria-label="Paquets Flatpak"] tbody td button'))
  check(firstColumn().map(row=>row.split('\\n')[0]).join(',')==='Alpha,Alpha,Zoulou','Tri des applications Flatpak')
  check(firstColumn()[0].includes('org.test.App2'),'Tri naturel du paquet Flatpak à nom égal')
  await result({ok:true})
}
scenario().catch(error=>result({error:error.message}))
</script>`
let renamed=false
let refreshed=false
const stamp='2026-12-27T16:00:00Z'
function entry(major,source){
  const packageName='postgresql-'+major
  const localSource='debian'
  const is17=major==='17'
  const local=is17?'17.12-0+deb13u1':null
  const candidate=source==='debian'?'17.12-0+deb13u1':major+'.12-1.pgdg13+1'
  return {
    id:packageName+'--'+source,package:packageName,name:renamed&&is17&&source==='pgdg'?'Serveur PGDG':'PostgreSQL '+major,repository:source,
    repository_name:source==='debian'?'Debian':'PostgreSQL PGDG',local,candidate,outdated:false,
    links:['postgresql-client-'+major],link_repositories:{['postgresql-client-'+major]:source},
    metadata_revision:renamed&&is17&&source==='pgdg'?1:0,checked_at:stamp,
    operations:refreshed&&major==='16'?[{id:'refreshed',action:'refresh-package',state:'completed',at:stamp,error:null}]:[],
    actions:['refresh-package',...(!is17?['prepare-source']:source===localSource?['uninstall']:['switch-source'])],
    postgresql:{major,source,local_source:is17?localSource:null,observed:true,supported:true,
      binary:'/usr/lib/postgresql/'+major+'/bin/postgres',checked_links:{},
      clusters:is17?[{name:'cab',size:1024,directory:'/var/lib/postgresql/17/cab',status:'online',port:'5433'}]:[]}
  }
}
function repositories(){
  return ['debian','pgdg'].map(id=>({id,name:id==='debian'?'Debian':'PostgreSQL PGDG',
    uri:id==='debian'?'https://deb.debian.org/debian':'https://apt.postgresql.org/pub/repos/apt',
    suite:id==='debian'?'trixie':'trixie-pgdg',active:id==='debian',operations:[],keys:[]}))
}
async function verify(executable,args){
  renamed=false
  refreshed=false
  let report
  const result=new Promise(resolve=>{report=resolve})
  const server=createServer(async(request,response)=>{
    const url=new URL(request.url,'http://127.0.0.1')
    try{
      const json=value=>response.writeHead(200,{'content-type':'application/json'}).end(JSON.stringify(value))
      if(url.pathname==='/result'){
        const chunks=[]
        for await(const chunk of request)chunks.push(chunk)
        report(JSON.parse(Buffer.concat(chunks).toString()))
        return json({})
      }
      if(url.pathname==='/recette')return response.writeHead(200,{'content-type':'text/html'}).end(recipe)
      if(url.pathname==='/api/v1/health')return json({initialized:true,state:'READY',csrf_token:'test'})
      if(url.pathname==='/api/v1/devops/apt-packages'&&request.method==='GET'){
        return json({admin:true,busy:false,error:null,repositories:repositories(),
          packages:[entry('19','pgdg'),entry('17','pgdg'),entry('18','pgdg'),entry('17','debian'),entry('16','pgdg')]})
      }
      const payload=async()=>{const chunks=[];for await(const chunk of request)chunks.push(chunk);return JSON.parse(Buffer.concat(chunks).toString())}
      if(url.pathname==='/api/v1/devops/apt-packages/postgresql-17--pgdg/metadata'){
        const data=await payload()
        assert.equal(data.name,'Serveur PGDG')
        assert.equal(data.linked,'postgresql-client-17')
        assert.equal(data.expected_revision,0)
        renamed=true
        return json({id:'postgresql-17--pgdg'})
      }
      if(url.pathname==='/api/v1/devops/apt-actions/postgresql/postgresql-16--pgdg/operations'){
        const data=await payload()
        assert.equal(data.action,'refresh-package')
        assert.equal(data.confirmed,true)
        refreshed=true
        return json({state:'completed'})
      }
      if(url.pathname==='/api/v1/devops/github-packages'){
        return json({admin:false,packages:[[3,'Zoulou'],[10,'Alpha'],[2,'Alpha']].map(([id,name])=>{
          const repository='test/a'+id
          return {repository,name,url:'https://github.com/'+repository,major:null,asset:'tool',member:null,
            metadata_revision:0,outdated:false,operations:[],local:null,remote:null,error:null,checked_at:null}
        })})
      }
      if(url.pathname==='/api/v1/devops/flatpak-packages'){
        return json({admin:false,packages:[[3,'Zoulou'],[10,'Alpha'],[2,'Alpha']].map(([id,name])=>({
          application:'org.test.App'+id,name,metadata_revision:0,local:null,remote:null,error:null,checked_at:null,
          actions:[],refresh_pending:false,operations:[]
        }))})
      }
      if(url.pathname.startsWith('/api/v1/'))return json({})
      if(url.pathname.startsWith('/assets/')){
        const type=url.pathname.endsWith('.css')?'text/css':'text/javascript'
        return response.writeHead(200,{'content-type':type}).end(await readFile(join(tmp,'web',url.pathname)))
      }
      response.writeHead(200,{'content-type':'text/html'}).end(await readFile(join(tmp,'web','index.html')))
    }catch(error){report({error:error.message});response.writeHead(500).end()}
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  const browser=spawn(executable,[...args,`http://127.0.0.1:${server.address().port}/recette`],{stdio:['ignore','ignore','pipe']})
  browser.once('error',error=>report({error:error.message}))
  let diagnostics=''
  browser.stderr.on('data',chunk=>{diagnostics=(diagnostics+chunk).slice(-2000)})
  browser.once('exit',(code,signal)=>report({error:'Navigateur arrêté ('+(signal??code)+') '+diagnostics}))
  const timeout=setTimeout(()=>report({error:'Délai de recette dépassé'}),50000)
  try{
    const observed=await result
    assert.equal(observed.ok,true,executable+' · '+observed.error)
    console.log(executable+' · Quatre blocs, liens et surbrillance, édition et actualisation des variantes, tri des trois moteurs vérifiés')
  }finally{
    clearTimeout(timeout)
    if(browser.pid&&browser.exitCode===null&&browser.signalCode===null){
      const ended=once(browser,'exit')
      browser.kill()
      await ended
    }
    server.closeAllConnections()
    await new Promise(close=>server.close(close))
  }
}

await verify('/usr/bin/chromium',['--headless','--disable-dev-shm-usage','--no-sandbox','--user-data-dir='+join(tmp,'chromium')])
await mkdir(join(tmp,'firefox'))
await writeFile(join(tmp,'firefox','user.js'), [
  'user_pref("network.manage-offline-status", false);',
  'user_pref("network.connectivity-service.enabled", false);',
].join('\n')+'\n')
await verify('/usr/bin/firefox',['--headless','--profile',join(tmp,'firefox'),'--no-remote'])
JS
