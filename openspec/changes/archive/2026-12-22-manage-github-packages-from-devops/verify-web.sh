#!/usr/bin/env bash
set -euo pipefail

frontend=${1:-frontend}
deps=${2:-/home/devops/datas/cab/frontend/node_modules}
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
const github='${github}'
const doc=()=>frame.contentDocument
const wait=async(read,label)=>{
  for(let i=0;i<350;i++){
    const result=read()
    if(result)return result
    await new Promise(resolve=>setTimeout(resolve,50))
  }
  throw Error(label+' · '+frame.contentWindow.location.pathname+' · réseau '+frame.contentWindow.navigator.onLine+' · '+doc()?.body?.innerText.slice(0,350))
}
const route=path=>frame.contentWindow.location.pathname.replace(/\\/$/,'')===path
const click=(path,scope='main')=>wait(()=>doc().querySelector(scope+' a[href="'+path+'"]'),path).then(link=>link.click())
const heading=name=>doc().querySelector('h1')?.textContent===name
const check=(condition,label)=>{if(!condition)throw Error(label)}
const nav=()=>doc().querySelector('nav[aria-label="Sources de paquets"]')
const result=message=>fetch('/result',{method:'POST',body:JSON.stringify(message)})
async function scenario(){
  frame.src=github
  await wait(()=>heading('Github'),'Page Github')
  const table=()=>doc().querySelector('table[aria-label="Paquets Github"]')
  const rows=()=>table()?.querySelectorAll('tbody tr')
  await wait(()=>rows()?.length===10,'Dix lignes maximum')
  check([...table().querySelectorAll('th')].map(th=>th.innerText.replace(/\\s+/g,' ')).join('|')===
    'Application Paquet|Version Locale|Version Github|État|Horodatage|Actions','Colonnes et ordre')
  check(rows()[0].querySelector('[aria-label="Désinstaller"]'),'Désinstaller pour un paquet installé')
  check(rows()[1].querySelector('[aria-label="Installer"]')&&!rows()[1].querySelector('[aria-label="Désinstaller"]'),
    'Installer pour un paquet absent')
  rows()[0].querySelector('[aria-label="Désinstaller"]').click()
  const modal=await wait(()=>doc().querySelector('dialog[open]'),'Overview Désinstaller')
  check(modal.textContent.includes('conserve la configuration et les données'),'Effets de la désinstallation')
  const confirm=[...modal.querySelectorAll('button')].find(button=>button.textContent.includes('Confirmer'))
  check(!confirm.disabled,'Confirmation accessible')
  confirm.click()
  await wait(()=>doc().querySelector('dialog[open] summary')?.textContent.includes('Terminé'),'Reçu de désinstallation')
  ;[...modal.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
  const search=doc().querySelector('input[type="search"]')
  Object.getOwnPropertyDescriptor(frame.contentWindow.HTMLInputElement.prototype,'value').set.call(search,'exemple-11')
  search.dispatchEvent(new frame.contentWindow.Event('input',{bubbles:true}))
  await wait(()=>rows()?.length===3&&rows()[0].textContent.includes('exemple-11'),'Recherche et minimum trois lignes')
  check(doc().querySelector('form[aria-label="Ajouter un paquet Github"] input[type="url"]'),'Ajout par URL')
  await result({ok:true})
}
scenario().catch(error=>result({error:error.message}))
</script>`

let available=true
function packages(){
  return Array.from({length:12},(_,i)=>({
    repository:'test/exemple-'+i,url:'https://github.com/test/exemple-'+i,name:'exemple-'+i,
    local:i===0&&available?{managed:true,version:'1.0.0',path:'/test/tool'}:null,
    remote:{name:'tool',version:'2.0.0',sha256:'test'},
    outdated:i===0&&available,error:null,checked_at:'2026-12-21T10:00:00Z',
    asset:'tool',major:null,operations:i===0&&!available?[{id:'one',intent:{action:'uninstall'},
      state:'completed',history:['pending','removing','completed']}]:[],
  }))
}
async function verify(executable,args){
  available=true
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
      if(url.pathname==='/api/v1/devops/github-packages')return json({admin:true,packages:packages()})
      if(url.pathname==='/api/v1/devops/github-packages/test/exemple-0/operations'){
        available=false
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
    console.log(executable+' · Catalogue Github, recherche et désinstallation vérifiés')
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
