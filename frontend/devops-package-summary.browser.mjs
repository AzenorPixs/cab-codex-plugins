import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {readFile,mkdtemp,rm} from 'node:fs/promises'
import {createServer} from 'node:http'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'

const dist=resolve(process.argv[2]??'output/package/web')
const index=await readFile(join(dist,'index.html'),'utf8')
const engines=['apt','github','flatpak']
const names={apt:'APT',github:'GitHub',flatpak:'Flatpak'}
const route='/devops/system/packages'
const api='/api/v1/devops/package-updates'

async function verifyPackageFrame(engines,names,viewer,width){
  function check(condition,message){
    if(!condition) throw new Error(message)
  }
  async function wait(read,message){
    const limit=Date.now()+10000
    while(Date.now()<limit){
      const value=read()
      if(value) return value
      await new Promise(resolve=>setTimeout(resolve,30))
    }
    throw new Error(typeof message==='function'?message():message)
  }
  async function click(button){
    if(window!==parent){
      button.click()
      return
    }
    button.scrollIntoView({block:'center'})
    const {x,y,width,height}=button.getBoundingClientRect()
    const point={x:Math.floor(x+width/2),y:Math.floor(y+height/2)}
    check(button.contains(document.elementFromPoint(point.x,point.y)),
      'Le pointeur ne peut pas atteindre '+(button.ariaLabel??button.textContent))
    const result=await fetch('/recipe-click',{method:'POST',body:JSON.stringify(point)})
    check(result.ok,await result.text())
  }
  if(window===parent){
    const viewport=await fetch('/recipe-viewport',{method:'POST',body:JSON.stringify({width,height:800})})
    check(viewport.ok,await viewport.text())
  }
  await wait(()=>window.innerWidth===width,'Largeur de recette inattendue '+window.innerWidth)
  await wait(()=>document.querySelector('#devops-system-flatpak'),'Blocs Paquets absents')
  if(viewer){
    await wait(()=>document.querySelectorAll('.project-configuration-values').length===3,
      'Blocs non administrateur absents')
    check(!document.querySelector('.package-catalog-actions'),'Actions visibles sans droit')
    return
  }
  for(const engine of engines){
    const card=document.querySelector('[aria-labelledby="devops-system-'+engine+'"]')
    const heading=card.querySelector('.forge-heading')
    const refresh=await wait(()=>heading.querySelector('[aria-label="Actualiser"]'),engine+' sans icône Actualiser')
    const update=heading.querySelector('[aria-label="Mise à jour"]')
    check(update?.disabled,engine+' doit griser Mise à jour à zéro')
    const title=heading.querySelector('h2 a')
    check(title&&title.getBoundingClientRect().right<=refresh.getBoundingClientRect().left,engine+' actions mal alignées')
    check(update.getBoundingClientRect().right<=card.getBoundingClientRect().right,engine+' action hors du bloc')
    update.click()
    check(!document.querySelector('dialog[open]'),engine+' a ouvert un aperçu à zéro')
    await click(refresh)
    await wait(()=>!update.disabled,engine+' toujours grisé après le relevé')
    await click(update)
    const dialog=await wait(()=>document.querySelector('dialog[open]'),engine+' sans Overview')
    check(dialog.getAttribute('aria-label')==='Mise à jour '+names[engine],engine+' mauvais Overview')
    const confirm=await wait(()=>[...dialog.querySelectorAll('button')].find(
      button=>button.textContent==='Confirmer la mise à jour'&&!button.disabled
    ),engine+' sans confirmation')
    check(dialog.textContent.includes('1.0 → 2.0'),engine+' versions absentes')
    confirm.focus()
    await click(confirm)
    await wait(()=>dialog.textContent.includes('Terminé'),
      ()=>engine+' résultat absent. '+(dialog.querySelector('[role="alert"]')?.textContent??dialog.textContent))
    const close=[...dialog.querySelectorAll('button')].find(button=>button.textContent==='Fermer')
    await click(close)
    check(card.textContent.includes('Résultat de la dernière mise à jour'),engine+' reçu inaccessible')
  }
}

async function verifyInBrowser(route){
  for(const [width,role] of [[1440,'admin'],[390,'admin'],[390,'viewer']]){
    const frame=document.createElement('iframe')
    frame.style.width=width+'px'
    frame.style.height='800px'
    frame.src=route+'?recipe='+width+'-'+role
    const result=new Promise(resolve=>{
      function receive(event){
        if(event.origin!==location.origin||event.source!==frame.contentWindow||
          typeof event.data?.packageSummaryRecipe!=='string') return
        window.removeEventListener('message',receive)
        resolve(event.data.packageSummaryRecipe)
      }
      window.addEventListener('message',receive)
    })
    document.body.append(frame)
    const outcome=await result
    frame.remove()
    if(outcome!=='ok') throw new Error(outcome)
  }
}

async function connectFirefox(browser){
  browser.stderr.setEncoding('utf8')
  let output=''
  let address
  for await(const chunk of browser.stderr.iterator({destroyOnReturn:false})){
    output+=chunk
    address=output.match(/WebDriver BiDi listening on (ws:\/\/127\.0\.0\.1:\d+)/)?.[1]
    if(address) break
  }
  browser.stderr.resume()
  assert.ok(address,'Interface Firefox WebDriver BiDi indisponible')
  const socket=new WebSocket(address+'/session')
  await once(socket,'open')
  let sequence=0
  async function command(method,params){
    const id=++sequence
    const response=new Promise((resolve,reject)=>{
      function reply(event){
        const value=JSON.parse(event.data)
        if(value.id!==id) return
        socket.removeEventListener('message',reply)
        if(value.type==='error') reject(new Error(value.message))
        else resolve(value.result)
      }
      socket.addEventListener('message',reply)
    })
    socket.send(JSON.stringify({id,method,params}))
    return response
  }
  await command('session.new',{capabilities:{alwaysMatch:{}}})
  async function currentContext(){
    const {contexts}=await command('browsingContext.getTree',{})
    const context=contexts.find(item=>item.url.includes('?recipe='))?.context
    assert.ok(context,'Onglet Paquets Firefox absent')
    return context
  }
  return {
    async setViewport(viewport){
      await command('browsingContext.setViewport',{context:await currentContext(),viewport})
    },
    async click(point){
      await command('input.performActions',{context:await currentContext(),actions:[{
        type:'pointer',id:'mouse',parameters:{pointerType:'mouse'},actions:[
          {type:'pointerMove',origin:'viewport',duration:0,...point},
          {type:'pointerDown',button:0},{type:'pointerUp',button:0},
        ],
      }]})
    },
    close:()=>socket.close(),
  }
}

async function runBrowser(binary,args,recipeMode){
  const dir=await mkdtemp(join(tmpdir(),'paquets-'))
  const cases=new Map()
  const calls=[]
  let report, driver
  const result=new Promise(resolveReport=>{report=resolveReport})
  const server=createServer(async (req,res)=>{
    const url=new URL(req.url,'http://127.0.0.1')
    const recipe=new URL(req.headers.referer??'http://127.0.0.1').searchParams.get('recipe')
    const counts=cases.get(recipe)??Object.fromEntries(engines.map(engine=>[engine,0]))
    cases.set(recipe,counts)
    const send=(value)=>{res.setHeader('content-type','application/json');res.end(JSON.stringify(value))}
    if(url.pathname==='/recipe'){
      res.setHeader('content-type','text/html')
      res.end('<!doctype html><meta charset="utf-8"><body><script>'+
        '('+verifyInBrowser.toString()+')('+JSON.stringify(route)+').then('+
        '()=>fetch("/recipe-result",{method:"POST",body:"ok"}),'+
        'error=>fetch("/recipe-result",{method:"POST",body:error.message+"\\n"+error.stack}))</script>')
    }else if(url.pathname===route&&url.searchParams.has('recipe')){
      const [width,role]=url.searchParams.get('recipe').split('-')
      const values=[engines,names,role==='viewer',Number(width)].map(value=>JSON.stringify(value)).join(',')
      const report='value=>window===parent?fetch("/recipe-result",{method:"POST",body:value}):parent.postMessage({packageSummaryRecipe:value},location.origin)'
      const script='<script>('+verifyPackageFrame.toString()+')('+values+').then('+
        '()=>('+report+')("ok"),error=>('+report+')(error.message||String(error)))</script>'
      res.writeHead(200,{'content-type':'text/html'}).end(index.replace('</body>',script+'</body>'))
    }else if(recipeMode&&['/recipe-click','/recipe-viewport'].includes(url.pathname)){
      try{
        let body=''
        for await(const chunk of req) body+=chunk
        const connection=await driver
        const input=JSON.parse(body)
        if(url.pathname==='/recipe-viewport') await connection.setViewport(input)
        else await connection.click(input)
        res.end()
      }catch(error){
        res.writeHead(500).end(error.message)
      }
    }else if(url.pathname==='/recipe-result'){
      let value=''
      for await(const chunk of req) value+=chunk
      res.end()
      report(value)
    }else if(url.pathname==='/api/v1/health'){
      send({state:'READY',initialized:true,csrf_token:'fixture'})
    }else if(url.pathname===api){
      send({admin:!recipe?.endsWith('viewer'),counts,refresh:Object.fromEntries(
        engines.map(engine=>[engine,{state:'completed',attempted_at:null,next_at:null}])
      )})
    }else if(url.pathname.startsWith(api+'/')){
      const [engine,action]=url.pathname.slice(api.length+1).split('/')
      const receipt={id:engine,results:[{id:engine,state:'completed'}]}
      if(action==='refresh'&&req.method==='POST'){
        calls.push([recipe,engine,action])
        counts[engine]=1
        send({state:'completed',attempted_at:null,next_at:null})
      }else if(action==='plan'){
        calls.push([recipe,engine,action])
        send({digest:engine,updates:[{id:engine,name:names[engine],local:'1.0',target:'2.0'}],changes:[]})
      }else if(action==='operations'){
        if(req.method==='POST'){
          calls.push([recipe,engine,action])
          counts[engine]=0
        }
        send(receipt)
      }else{
        res.writeHead(404).end()
      }
    }else if(engines.some(engine=>url.pathname==='/api/v1/devops/'+engine+'-packages')){
      send({packages:[]})
    }else if(url.pathname.startsWith('/api/')){
      res.writeHead(404).end()
    }else if(url.pathname.startsWith('/assets/')&&!url.pathname.includes('..')){
      const contentType=url.pathname.endsWith('.css')?'text/css':'text/javascript'
      try{
        const asset=await readFile(join(dist,url.pathname))
        res.writeHead(200,{'content-type':contentType}).end(asset)
      }catch{
        res.writeHead(404).end()
      }
    }else{
      res.writeHead(200,{'content-type':'text/html'}).end(index)
    }
  })
  let browser, timeout
  try{
    server.listen(0,'127.0.0.1')
    await once(server,'listening')
    const entry=recipeMode?route+'?recipe='+recipeMode:'/recipe'
    browser=spawn(binary,[...args(dir),'http://127.0.0.1:'+server.address().port+entry],{
      stdio:recipeMode?['ignore','ignore','pipe']:'ignore',
    })
    if(recipeMode) driver=connectFirefox(browser)
    const outcome=await Promise.race([
      result,
      ...(driver?[driver.then(()=>new Promise(()=>{}))]:[]),
      once(browser,'exit').then(([code])=>'Navigateur arrêté avant le résultat ('+code+')'),
      new Promise(resolveTimeout=>{timeout=setTimeout(()=>resolveTimeout('Délai de recette dépassé'),50000)}),
    ])
    assert.equal(outcome,'ok',outcome+'\nAppels moteur observés '+JSON.stringify(calls))
    const adminCases=recipeMode?(recipeMode.endsWith('admin')?[recipeMode]:[]):['1440-admin','390-admin']
    assert.deepEqual(calls,adminCases.flatMap(recipe=>engines.flatMap(engine=>
      ['refresh','plan','operations'].map(action=>[recipe,engine,action]))))
    console.log(binary+' '+(recipeMode??'1440 et 390 px')+' : recette réussie')
  }finally{
    clearTimeout(timeout)
    driver?.then(connection=>connection.close(),()=>{})
    if(browser?.pid&&browser.exitCode===null&&browser.signalCode===null){
      const exited=once(browser,'exit')
      browser.kill()
      await exited
    }
    server.closeAllConnections()
    await new Promise(resolveClose=>server.close(resolveClose))
    await rm(dir,{recursive:true,force:true})
  }
}

await runBrowser('/usr/bin/chromium',profile=>[
  '--headless','--no-sandbox','--disable-background-networking','--user-data-dir='+profile,
])
for(const recipe of ['1440-admin','390-admin','390-viewer']){
  const [width]=recipe.split('-')
  await runBrowser('/usr/bin/firefox',profile=>[
    '--headless','--no-remote','--profile',profile,'--remote-debugging-port','0','--width',width,'--height','850',
  ],recipe)
}
