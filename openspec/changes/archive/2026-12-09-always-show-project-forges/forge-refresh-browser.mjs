import assert from 'node:assert/strict'
import {execFileSync, spawn} from 'node:child_process'
import {once} from 'node:events'
import {cp, mkdir, mkdtemp, readFile, rm, symlink} from 'node:fs/promises'
import {createServer} from 'node:http'
import {tmpdir} from 'node:os'
import {join, resolve} from 'node:path'

const args=process.argv.slice(2)
const typesOnly=args[0]==='--types'
const dependencies=resolve(args[typesOnly?1:0]||'frontend/node_modules')
const workspace=await mkdtemp(join(tmpdir(),'cab-forges-'))
const frontend=join(workspace,'frontend')
const web=join(workspace,'web')
const preview=`<!doctype html><meta charset="utf-8">
<iframe width="1100" height="800" src="/projects/fixture/forges"></iframe>
<script>
const frame=document.querySelector('iframe')
const doc=()=>frame.contentDocument
const card=()=>doc().querySelector('.forge-card-github')
const wait=async(read,label)=>{
  for(let attempt=0;attempt<200;attempt++){
    const value=await read()
    if(value)return value
    await new Promise(resolve=>setTimeout(resolve,50))
  }
  throw Error(label)
}
const check=(condition,label)=>{if(!condition)throw Error(label)}
const put=(path,data)=>fetch(path,{method:'POST',body:JSON.stringify(data)})
const edit=async(fields)=>{
  card().querySelector('button[aria-label="Modifier GitHub"]').click()
  const editor=await wait(()=>doc().querySelector('dialog[open] form input')?.closest('form'),'Éditeur GitHub')
  for(const [name,value] of Object.entries(fields)){
    const label=Array.from(editor.querySelectorAll('label')).find(field=>field.firstChild.textContent===name)
    const input=label.querySelector('input')
    const window=frame.contentWindow
    Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set.call(input,value)
    input.dispatchEvent(new window.Event('input',{bubbles:true}))
  }
  await wait(()=>!editor.querySelector('button[type="submit"]').disabled,'Enregistrement disponible')
  editor.querySelector('button[type="submit"]').click()
  await wait(()=>!doc().querySelector('dialog[open]'),'Éditeur fermé après enregistrement')
}
const order=()=>Array.from(doc().querySelectorAll('.project-forges > .forge-card > .forge-heading > .forge-heading-main > h2'),heading=>heading.textContent.trim()).join(',')
const empty=element=>element.textContent.includes('Non configurée')&&!element.querySelector('.forge-actions, h2 a')
const counts=()=>fetch('/refreshes').then(response=>response.json())
async function scenario(){
  await wait(()=>card(),'Page Forges')
  check(order()==='Git,Forgejo,GitHub,GitLab','Ordre des cartes')
  for(const name of ['forgejo','github','gitlab'])check(empty(doc().querySelector('.forge-card-'+name)),'Forge vide '+name)
  check(Object.keys(await counts()).length===0,'Aucun rafraîchissement distant à l’ouverture')
  await edit({REMOTE_GITHUB_OWNER:'groupe'})
  await wait(()=>card().textContent.includes('groupe'),'Métadonnée partielle affichée')
  check(empty(card()),'Carte partielle sans action distante')
  check(Object.keys(await counts()).length===0,'Aucun rafraîchissement pour une cible partielle')
  await edit({REMOTE_GITHUB_BASE_URL:'https://example.org',REMOTE_GITHUB_REPOSITORY:'projet'})
  await wait(()=>card().querySelector('h2 a')?.href==='https://example.org/groupe/projet','Lien du dépôt configuré')
  await wait(async()=>(await counts()).GITHUB===1,'Rafraîchissement GitHub')
  check(card().querySelector('.forge-actions'),'Actions de la forge configurée')
  check(card().textContent.includes('État distant indisponible'),'Diagnostic de la forge configurée')
  await edit({REMOTE_GITHUB_REPOSITORY:''})
  await wait(()=>empty(card()),'Retour à Non configurée')
  check(!card().textContent.includes('État distant indisponible'),'Masquage des anciennes données distantes')
  check(order()==='Git,Forgejo,GitHub,GitLab','Ordre après retrait')
  const observed=await counts()
  check(Object.keys(observed).length===1&&observed.GITHUB===1,'Seule la cible complète a été rafraîchie')
  await put('/result',{ok:true})
}
scenario().catch(error=>put('/result',{error:error.message}))
</script>`

async function browser(browserName, profileArgs) {
  let values={}
  let revision=1
  const refreshes={}
  let report
  const result=new Promise(resolveResult=>{report=resolveResult})
  const server=createServer(async(request,response)=>{
    const url=new URL(request.url,'http://127.0.0.1')
    try{
      const respond=value=>response.writeHead(200,{'content-type':'application/json'}).end(JSON.stringify(value))
      const readBody=async()=>{
        const chunks=[]
        for await(const chunk of request)chunks.push(chunk)
        return JSON.parse(Buffer.concat(chunks).toString())
      }
      switch(url.pathname){
        case '/recette':return response.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end(preview)
        case '/result':report(await readBody());return respond({})
        case '/refreshes':return respond(refreshes)
        case '/api/v1/health':return respond({initialized:true,state:'READY',csrf_token:'recette',authenticated:true})
        case '/api/v1/projects':return respond({projects:[{
          id:'fixture',identifier:'fixture',name:'Projet de recette',root:'/projet',creation_state:'READY',
          public_metadata:{values,revision,state:'ready',forge_repositories:{GITHUB:{available:false,commit:'a'.repeat(40)}}},
        }]})
        case '/api/v1/projects/fixture/forges/GITHUB':
          if(request.method==='POST'){
            const body=await readBody()
            values=Object.fromEntries(Object.entries(body.fields).filter(([key,value])=>key.startsWith('REMOTE_GITHUB_')&&value))
            revision+=1
          }
          return respond({fields:values,token:'',revision:String(revision)})
        case '/api/v1/projects/fixture/published-artifacts':return respond({rows:[],jobs:{}})
        default:
          if(url.pathname.startsWith('/api/v1/')){
            const match=url.pathname.match(/\/forges\/([A-Z]+)\/refresh$/)
            if(match){
              const key=match[1]
              refreshes[key]=(refreshes[key]||0)+1
              return respond({available:false})
            }
            if(url.pathname.includes('/sync/'))return response.writeHead(403).end()
            return respond({})
          }
          if(url.pathname.startsWith('/assets/')){
            const contentType=url.pathname.endsWith('.css')?'text/css':'text/javascript'
            return response.writeHead(200,{'content-type':contentType}).end(await readFile(join(web,url.pathname)))
          }
          return response.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end(await readFile(join(web,'index.html')))
      }
    }catch(error){
      report({error:error.message})
      response.writeHead(500).end()
    }
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  const url=`http://127.0.0.1:${server.address().port}/recette`
  const child=spawn('/usr/bin/'+browserName,[...profileArgs,url],{stdio:['ignore','ignore','pipe']})
  let diagnostics=''
  child.stderr.on('data',chunk=>{diagnostics=(diagnostics+chunk).slice(-2000)})
  child.once('error',error=>report({error:error.message}))
  child.once('exit',code=>report({error:'Navigateur arrêté (code '+code+') '+diagnostics}))
  const timeout=setTimeout(()=>report({error:'Recette expirée '+diagnostics}),45000)
  try{
    const observation=await result
    assert.equal(observation.ok,true,browserName+' · '+observation.error)
    console.log(browserName+' · quatre scénarios Forges vérifiés')
  }finally{
    clearTimeout(timeout)
    if(child.pid&&child.exitCode===null&&child.signalCode===null){
      const stopped=once(child,'exit')
      child.kill()
      await stopped
    }
    server.closeAllConnections()
    await new Promise(close=>server.close(close))
  }
}

try{
  await cp('frontend',frontend,{recursive:true,filter:path=>!path.endsWith('/node_modules')})
  await symlink(dependencies,join(frontend,'node_modules'),'dir')
  const entry=typesOnly?'typescript/bin/tsc':'vite/bin/vite.js'
  const options=typesOnly?['--noEmit']:['build','--outDir',web]
  execFileSync(process.execPath,[join(dependencies,entry),...options],{cwd:frontend,stdio:'inherit'})
  if(!typesOnly){
    await browser('chromium',['--headless','--disable-dev-shm-usage','--no-sandbox','--user-data-dir='+join(workspace,'chromium')])
    await mkdir(join(workspace,'firefox'))
    await browser('firefox',['--headless','--profile',join(workspace,'firefox'),'--no-remote'])
  }
}finally{
  await rm(workspace,{recursive:true,force:true})
}
