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
function setInput(input,value){
  Object.getOwnPropertyDescriptor(frame.contentWindow.HTMLInputElement.prototype,'value').set.call(input,value)
  input.dispatchEvent(new frame.contentWindow.Event('input',{bubbles:true}))
}
async function scenario(){
  await visit('/devops/system/packages/apt',()=>doc()?.querySelector('table[aria-label="Paquets APT gérés"] tbody td button'))
  const rows=[...getTable().querySelectorAll('tbody tr')].filter(row=>row.querySelector('td:first-child button'))
  check(rows.length===5,'Cinq variantes PostgreSQL')
  for(const [index,row] of rows.entries()){
    row.querySelector('button[aria-label="Éditer"]').click()
    const editor=await wait(dialog,'Fiche PostgreSQL '+index)
    const input=editor.querySelectorAll('input')[1]
    check(input.closest('label').innerText.includes('Paquets liés additionnels'),'Intitulé du champ')
    check(input.value===(index===0?'psql, libpq5':'psql'),'Préremplissage de la variante '+index)
    if(index!==2){
      button('Annuler',editor).click()
      await wait(()=>!dialog(),'Fermeture de la fiche')
      continue
    }
    check(row.cells[1].innerText==='PostgreSQL PGDG','Variante PostgreSQL 17 PGDG')
    setInput(input,'libpq-dev')
    await wait(()=>button('Vérifier les dépôts',editor).disabled,'Lien psql obligatoire')
    setInput(input,'psql, libpq-dev')
    await wait(()=>!button('Vérifier les dépôts',editor).disabled,'Lien psql rétabli')
    button('Vérifier les dépôts',editor).click()
    await wait(()=>!button('Enregistrer',editor).disabled,'Vérification du lien additionnel')
    button('Enregistrer',editor).click()
    await wait(()=>!dialog(),'Enregistrement des liens')
    row.querySelector('button[aria-label="Éditer"]').click()
    const reopened=await wait(dialog,'Réouverture de la fiche PGDG')
    check(reopened.querySelectorAll('input')[1].value==='psql, libpq-dev','Liens persistés affichés avec l’alias')
    button('Annuler',reopened).click()
    await wait(()=>!dialog(),'Fermeture de la fiche PGDG')
  }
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
    id:packageName+'--'+source,package:packageName,name:'PostgreSQL '+major,repository:source,
    repository_name:source==='debian'?'Debian':'PostgreSQL PGDG',local,candidate,outdated:false,
    links:['postgresql-client-'+major,...(major==='16'?['libpq5']:renamed&&is17&&source==='pgdg'?['libpq-dev']:[])],
    link_repositories:{['postgresql-client-'+major]:source,libpq5:'debian','libpq-dev':'debian'},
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
      if(url.pathname==='/api/v1/devops/apt-packages/discover'){
        const data=await payload()
        assert.equal(data.variant,'postgresql-17--pgdg')
        assert.equal(data.linked,'postgresql-client-17, libpq-dev')
        return json({options:{'libpq-dev':[{id:'debian',name:'Debian',version:'17.12'}]}})
      }
      if(url.pathname==='/api/v1/devops/apt-packages/postgresql-17--pgdg/metadata'){
        const data=await payload()
        assert.equal(data.linked,'postgresql-client-17, libpq-dev')
        assert.equal(data.repositories['libpq-dev'],'debian')
        assert.equal(data.expected_revision,0)
        renamed=true
        return json({id:'postgresql-17--pgdg'})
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
    console.log(executable+' · psql vérifié dans les cinq fiches, lien additionnel enregistré avec le nom APT versionné')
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
