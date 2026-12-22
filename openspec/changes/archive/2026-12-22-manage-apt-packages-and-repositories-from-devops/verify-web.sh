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
const packageName='chatgpt'
const stamp='2026-12-22T10:00:00Z'
let operated=false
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
const button=(text,root=doc())=>[...root.querySelectorAll('button')].find(item=>item.textContent===text)
function input(selector,value){
  const field=doc().querySelector(selector)
  Object.getOwnPropertyDescriptor(frame.contentWindow.HTMLInputElement.prototype,'value').set.call(field,value)
  field.dispatchEvent(new frame.contentWindow.Event('input',{bubbles:true}))
}
async function scenario(){
  frame.src='${apt}'
  await wait(()=>button('Codex'),'Codex dans le catalogue APT')
  const rows=()=>doc().querySelector('table[aria-label="Paquets APT gérés"]')?.querySelectorAll('tbody tr')
  check(rows().length===3,'Taille du tableau')
  doc().querySelector('[aria-label="Désinstaller"]').click()
  const modal=await wait(()=>doc().querySelector('dialog[open]'),'Fiche Codex')
  button('Préparer · Désinstaller',modal).click()
  await wait(()=>modal.textContent.includes('Utilisé par une autre application CAB'),'Lien partagé conservé')
  check(modal.textContent.includes('Retirer chatgpt'),'Plan de retrait')
  button('Confirmer · Désinstaller',modal).click()
  await wait(()=>modal.textContent.includes('Terminé'),'Reçu APT')
  button('Fermer',modal).click()
  button('Dépôts').click()
  await wait(()=>button('OpenAI'),'Onglet Dépôts')
  button('OpenAI').click()
  const repo=await wait(()=>doc().querySelector('dialog[open]'),'Fiche dépôt')
  await wait(()=>repo.querySelectorAll('tbody tr').length===10,'Dix paquets par page')
  button('Suivant',repo).click()
  await wait(()=>repo.textContent.includes('test-10'),'Page suivante')
  input('dialog input[type="search"]','chatgpt')
  await wait(()=>repo.textContent.includes('1 résultat'),'Recherche dans le dépôt')
  button('Fermer',repo).click()
  doc().querySelector('[aria-label="Ajouter un dépôt"]').click()
  const create=await wait(()=>doc().querySelector('dialog[open]'),'Formulaire dépôt')
  check(create.textContent.includes('URL de la clé GPG')&&create.textContent.includes('Architectures'),'Champs du dépôt')
  button('Fermer',create).click()
  const add=doc().querySelector('[aria-label="Ajouter un paquet APT"]')
  check(add.querySelectorAll('input').length===3,'Trois champs')
  input('[aria-label="Ajouter un paquet APT"] input:nth-of-type(1)','Example')
  const entries=[...add.querySelectorAll('input')]
  for(const [index,value] of [[1,'example'],[2,'support, shared']]){
    Object.getOwnPropertyDescriptor(frame.contentWindow.HTMLInputElement.prototype,'value').set.call(entries[index],value)
    entries[index].dispatchEvent(new frame.contentWindow.Event('input',{bubbles:true}))
  }
  button('Vérifier',add).click()
  await wait(()=>button('Ajouter',add),'Validation du catalogue')
  button('Ajouter',add).click()
  await wait(()=>add.textContent.includes('Paquet ajouté'),'Ajout de l’application et de ses liens')
  await result({ok:true})
}
scenario().catch(error=>result({error:error.message}))
</script>`

function packages(){
  return [{
    package:packageName,name:'Codex',repository:'openai',repository_name:'OpenAI',links:['shared'],local:operated?null:'1.0',
    candidate:'1.0',checked_at:stamp,actions:operated?['install']:['uninstall'],
    operations:operated?[{id:'one',action:'uninstall',state:'completed',at:stamp,error:null}]:[],
  }]
}

function repositories(){
  return [{id:'openai',name:'OpenAI',uri:'https://example.org/deb',suite:'stable',active:true,configurable:true,
           components:'main',architectures:'amd64',checked_at:stamp,error:null,key_url:'https://example.org/key',
           keys:[{fingerprint:'CAB-PUBLIC-KEY',expires:stamp}],operations:[]}]
}
async function verify(executable,args){
  operated=false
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
        return json({admin:true,busy:false,error:null,packages:packages(),repositories:repositories()})
      }
      const payload=async()=>{const chunks=[];for await(const chunk of request)chunks.push(chunk);return JSON.parse(Buffer.concat(chunks).toString())}
      const aptAction='/api/v1/devops/apt-actions/package/chatgpt'
      if(url.pathname===aptAction+'/plan'){
        assert.equal((await payload()).action,'uninstall')
        return json({digest:'checked',plan:{changes:[{action:'Remv',package:'chatgpt',version:null}],kept:{shared:'shared'}}})
      }
      if(url.pathname===aptAction+'/operations'){
        const data=await payload()
        assert.equal(data.confirmed,true)
        assert.equal(data.digest,'checked')
        operated=true
        return json({state:'completed'})
      }
      if(url.pathname==='/api/v1/devops/apt-repositories/openai/packages'){
        const all=[{package:'chatgpt',version:'1',architecture:'amd64'},...Array.from({length:11},(_,i)=>({
          package:'test-'+(i+1),version:'1',architecture:'all',
        }))]
        const page=Number(url.searchParams.get('page')||1)
        const found=all.filter(row=>row.package.includes(url.searchParams.get('query')||''))
        return json({page,total:found.length,items:found.slice((page-1)*10,page*10)})
      }
      if(url.pathname==='/api/v1/devops/apt-packages/discover'||url.pathname==='/api/v1/devops/apt-packages'){
        const data=await payload()
        assert.equal(data.package,'example')
        assert.equal(data.linked,'support, shared')
        return json({options:{example:[{id:'openai',name:'OpenAI',version:'1'}]}})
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
    console.log(executable+' · Catalogue APT, fiches, plan confirmé, liens et dépôt vérifiés')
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
