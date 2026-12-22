#!/usr/bin/env bash
set -euo pipefail

frontend=${1:-frontend}
deps=${2:-/home/devops/datas/cab/frontend/node_modules}
if [[ $# -lt 2 && -d /cab-tmp/flatpak-frontend-deps ]]; then
  deps=/cab-tmp/flatpak-frontend-deps/node_modules
fi
node=${3:-/home/devops/node/current/bin/node}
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
const apt='/devops/system/packages/apt'
const github='/devops/system/packages/github'
const flatpak='/devops/flatpak/packages/flatpak'
const recipe=`<!doctype html><meta charset="utf-8">
<iframe width="1100" height="800"></iframe>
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
async function scenario(){
  frame.src='${flatpak}'
  const table=()=>doc().querySelector('table[aria-label="Paquets Flatpak"]')
  const rows=()=>table()?.querySelectorAll('tbody tr')
  await wait(()=>rows()?.[1]?.textContent.includes('Postman'),'Catalogue Flatpak')
  check([...table().querySelectorAll('th')].map(th=>th.innerText.replace(/\\s+/g,' ')).join('|')===
    'Application Paquet|Version Locale|Version Flathub|État|Horodatage|Actions','Colonnes')
  check(rows().length===3,'Trois lignes minimum')
  check(rows()[1].querySelector('[aria-label="Installer"]')&&!rows()[1].querySelector('[aria-label="Désinstaller"]'),
    'Actions pour une application absente')
  check(rows()[0].querySelector('[aria-label="Mettre à jour"]'),'Mise à jour de la révision installée')
  rows()[0].querySelector('[aria-label="Actualiser"]').click()
  await wait(()=>rows()[0]?.querySelector('[role="status"]')?.textContent.includes('Actualisation'),'Actualisation ciblée')
  rows()[0].querySelector('[aria-label="Désinstaller"]').click()
  const modal=await wait(()=>doc().querySelector('dialog[open]'),'Fiche Flatpak')
  check(modal.textContent.includes('conserve les données utilisateur'),'Préservation des données')
  const confirm=[...modal.querySelectorAll('button')].find(button=>button.textContent.includes('Confirmer'))
  check(!confirm.disabled,'Confirmation accessible')
  confirm.click()
  await wait(()=>doc().querySelector('dialog[open] summary')?.textContent.includes('Terminé'),'Reçu de désinstallation')
  ;[...modal.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
  const search=doc().querySelector('input[type="search"]')
  Object.getOwnPropertyDescriptor(frame.contentWindow.HTMLInputElement.prototype,'value').set.call(search,'Postman')
  search.dispatchEvent(new frame.contentWindow.Event('input',{bubbles:true}))
  await wait(()=>rows()?.length===3&&rows()[0].textContent.includes('Postman'),'Recherche indépendante')
  frame.src='${github}'
  await wait(()=>doc().querySelector('table[aria-label="Paquets Github"]'),'Tableau Github')
  frame.src='${apt}'
  await wait(()=>doc().querySelector('h1')?.textContent==='APT','Inventaire APT')
  await result({ok:true})
}
scenario().catch(error=>result({error:error.message}))
</script>`

let installed=true
let requestedRefresh=false
const notepad='com.github.dail8859.NotepadNext'
const stamp='2026-12-22T10:00:00Z'
function packages(){
  const local={ref:'app/'+notepad+'/x86_64/stable',version:'v0.15',origin:'flathub',commit:'a'.repeat(64)}
  return [
    {application:notepad,name:'NotepadNext',local:installed?local:null,remote:{...local,commit:'b'.repeat(64)},
      checked_at:stamp,error:null,refresh_pending:requestedRefresh,actions:installed?['update','uninstall']:['install'],
      operations:installed?[]:[{id:'one',intent:{action:'uninstall'},state:'completed',updated_at:stamp}]},
    {application:'com.getpostman.Postman',name:'Postman',local:null,remote:{...local,version:'12.41'},
      checked_at:stamp,error:null,refresh_pending:false,actions:['install'],operations:[]},
  ]
}
async function verify(executable,args){
  installed=true
  requestedRefresh=false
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
      if(url.pathname==='/api/v1/devops/github-packages')return json({admin:true,packages:[]})
      if(url.pathname==='/api/v1/devops/flatpak-packages')return json({admin:true,packages:packages()})
      const prefix='/api/v1/devops/flatpak-packages/'+notepad
      if(url.pathname===prefix+'/refresh'){
        assert.equal(request.method,'POST')
        requestedRefresh=true
        return json({refresh_pending:true})
      }
      if(url.pathname===prefix+'/operations'){
        const chunks=[]
        for await(const chunk of request)chunks.push(chunk)
        const body=JSON.parse(Buffer.concat(chunks).toString())
        assert.equal(body.action,'uninstall')
        assert.equal(body.confirmed,true)
        assert.equal(body.expected_local,'a'.repeat(64))
        assert.equal(body.expected_remote,null)
        assert.ok(body.request_id)
        installed=false
        return json({state:'completed'})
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
    console.log(executable+' · Catalogue Flatpak, confirmation, reçu et recherche vérifiés')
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
