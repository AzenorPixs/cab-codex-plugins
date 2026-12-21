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
  frame.src='/devops'
  await click('/devops/system','aside')
  await wait(()=>heading('Système'),'Page Système')
  await click('/devops/system/packages')
  await wait(()=>heading('Paquet'),'Page Paquet')
  check([...nav().querySelectorAll('a')].slice(1).map(a=>a.textContent).join(',')==='APT,Github,Flatpak','Ordre des entrées')
  await click('${apt}')
  await wait(()=>heading('APT')&&doc().querySelector('tbody')?.textContent.includes('curl'),'APT et relevé')
  await click('${github}')
  await wait(()=>heading('Github')&&route('${github}'),'Page Github')
  await wait(()=>[...doc().querySelectorAll('p[role="status"]')].some(p=>p.textContent==='Source indisponible.'),'Diagnostic Github')
  await click('${flatpak}')
  await wait(()=>heading('Flatpak')&&route('${flatpak}'),'Lien Flatpak')
  check(doc().querySelector('aside a[href="/devops/system"]').classList.contains('selected'),'Système actif sur Flatpak')
  frame.src='/devops/flatpak'
  await wait(()=>heading('Flatpak')&&route('${flatpak}'),'Redirection Flatpak')
  for(const [path,name] of [['${apt}','APT'],['${github}','Github'],['${flatpak}','Flatpak']]){
    frame.src=path
    await wait(()=>heading(name)&&route(path),'Lien direct '+name)
    check(nav().querySelector('a[href="'+path+'"]').getAttribute('data-status')==='active','Onglet actif '+name)
  }
  await result({ok:true})
}
scenario().catch(error=>result({error:error.message}))
</script>`

async function verify(executable,args){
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
      if(url.pathname.startsWith('/api/v1/devops/system/packages/')){
        const category=url.pathname.split('/').at(-1)
        return json({source:category,items:category==='apt'?[{name:'curl',version:'8.1'}]:[],
          collected_at:'2026-12-21T10:00:00Z',unavailable:category==='github'})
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
    console.log(executable+' · Menu Paquet et accès directs vérifiés')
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
