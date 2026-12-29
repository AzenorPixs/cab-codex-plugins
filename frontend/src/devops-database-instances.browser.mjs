import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {mkdtemp, readFile, rm} from 'node:fs/promises'
import {createServer} from 'node:http'
import {tmpdir} from 'node:os'
import {join, resolve} from 'node:path'

const dist = resolve(process.argv[2] ?? 'frontend/dist')
const index = await readFile(join(dist, 'index.html'))
const fixture = {name:'cab', id:'postgresql-17/cab', major:'17', directory:'/var/lib/postgresql/17/cab',
  status:'online', protected:true, settings:{server:'127.0.0.1',port:5433}, observed:{server:'127.0.0.1',port:5433}}
const apt = ['16','17'].map(major => ({
  id:'postgresql-'+major+'--debian', package:'postgresql-'+major, local:major==='17'?'17.12':null,
  actions:[], operations:[], postgresql:{major, source:'debian', local_source:'debian', observed:true,
    supported:true, binary:'/usr/lib/postgresql/'+major+'/bin/postgres', clusters:[], checked_links:{}},
}))

async function assertPage(instanceDirectory) {
  const iframe = document.createElement('iframe')
  document.body.append(iframe)
  const check = (condition, label) => {if (!condition) throw Error(label)}
  const wait = async (label, read) => {
    for (let attempt=0;attempt<120;attempt++) {
      const result = read()
      if (result) return result
      await new Promise(done => setTimeout(done, 50))
    }
    throw Error(label)
  }
  for (const width of [390,1440]) {
    iframe.style.cssText = 'width:'+width+'px;height:930px;border:0'
    iframe.src = '/devops/database'
    const doc = await wait('Instances', () => iframe.contentDocument.querySelector('h1')?.textContent==='Instances' && iframe.contentDocument)
    const active = await wait('Instance en ligne', () => doc.querySelector('article a[href="/devops/database/cab"]'))
    const menu = doc.querySelector('nav[aria-label="Navigation Base de données"]')
    check(menu.querySelector('a[aria-label="Accueil Base de données"]').getAttribute('href') === '/devops/database',
      'Maison de la liste')
    check(menu.querySelector('a[href="/devops/database/cab"]').textContent === 'cab', 'Onglet cab')
    const card = active.closest('article')
    const absent = [...doc.querySelectorAll('article')].find(item => item.matches('.forge-card-disabled'))
    check(absent?.textContent.includes('PostgreSQL 16'), 'Bloc non installé')
    check(iframe.contentWindow.getComputedStyle(absent).filter === 'grayscale(1)', 'Rendu Forges')
    const fields = [...card.querySelectorAll('dt')].map(item=>item.textContent)
    check(fields.at(-1) === 'Instance(s)' && !fields.includes('Serveur') && !fields.includes('Port'),
      'Ligne Instance(s) seule')
    check(active.textContent === 'cab' && !card.textContent.includes(instanceDirectory), 'Nom du cluster')
    check(card.querySelector('[aria-label="Documentation PostgreSQL 17"]').href === 'https://www.postgresql.org/docs/17/',
      'Lien du logo')
    check(!card.querySelector('button[aria-label^="Éditer l’instance"]'), 'Réglages protégés')
    check(!card.textContent.includes('Instance protégée'), 'Libellé de protection absent du bloc')
    const licence = [...card.querySelectorAll('dt')].find(field=>field.textContent==='Licence')
      ?.nextElementSibling?.querySelector('button')
    check(licence, 'Lien Licence présent')
    const linkStyle = iframe.contentWindow.getComputedStyle(active)
    const licenceStyle = iframe.contentWindow.getComputedStyle(licence)
    for (const property of ['fontFamily','fontSize','fontWeight','color']) {
      check(linkStyle[property] === licenceStyle[property], 'Style Instance(s) / Licence · '+property)
    }
    active.click()
    const details = await wait('Base de données', () => {
      const current = iframe.contentDocument
      return current.querySelector('h1')?.textContent === 'Base de données' && current
    })
    await wait('Utilisateur', () => details.body.textContent.includes('recette'))
    check(details.body.textContent.includes('/var/lib/postgresql/17/cab/base/16384'), 'Chemin de base')
    check(details.body.textContent.includes('Gio'), 'Taille de base')
    check(![...details.querySelectorAll('button')].some(button=>button.textContent==='recette'),
      'Utilisateur en lecture seule')
    check(!details.querySelector('button[aria-label^="Éditer les droits"]'), 'Droits protégés')
    const detailMenu = details.querySelector('nav[aria-label="Navigation Base de données"]')
    check(detailMenu.querySelector('a[href="/devops/database/cab"]').textContent === 'cab', 'Onglet cab sur la fiche')
    detailMenu.querySelector('a[aria-label="Accueil Base de données"]').click()
    await wait('Retour Maison', () => details.querySelector('h1')?.textContent==='Instances')
    iframe.src = '/devops/database/postgresql-17'
    await wait('Ancienne route retirée', () =>
      iframe.contentDocument.querySelector('[role="alert"]')?.textContent==='Instance PostgreSQL introuvable.')
  }
}

const cases = {
  '/api/v1/health': {state:'READY', initialized:true, csrf_token:'fixture'},
  '/api/v1/interface/preferences': {font_scale:100, component_style:{}},
  '/api/v1/devops/apt-packages': {admin:true,busy:false,repositories:[],packages:apt},
  '/api/v1/devops/database-instances': [fixture],
  '/api/v1/devops/database-instances/17': {admin:true,instance:fixture,databases:[
    {name:'cab',size:2362232013,paths:['/var/lib/postgresql/17/cab/base/16384'],users:['recette'],template:false},
  ]},
  '/api/v1/projects': {projects:[]},
}
for (const binary of ['/usr/bin/chromium','/usr/bin/firefox']) {
  let finish
  const result = new Promise(done => {finish=done})
  const server = createServer(async (req,res) => {
    const path = new URL(req.url,'http://127.0.0.1').pathname
    const send=(type,body)=>res.writeHead(200,{'content-type':type,'cache-control':'no-store'}).end(body)
    try{
      if(path==='/result'){
        let body=''
        for await(const chunk of req) body+=chunk
        finish(JSON.parse(body))
        res.writeHead(204).end()
      }else if(path==='/'){
        send('text/html','<!doctype html><meta charset="utf-8"><script defer src="/verify.js"></script>')
      }else if(path==='/verify.js'){
        send('text/javascript','('+assertPage.toString()+')('+JSON.stringify(fixture.directory)+').then(()=>({ok:true}),error=>({error:error.message})).then(value=>fetch("/result",{method:"POST",body:JSON.stringify(value)}))')
      }else if(path in cases){
        send('application/json',JSON.stringify(cases[path]))
      }else if(path.startsWith('/devops/database')){
        send('text/html',index)
      }else if(/^\/assets\/[\w.-]+\.(js|css)$/.test(path)){
        send(path.endsWith('.js')?'text/javascript':'text/css',await readFile(join(dist,path)))
      }else{
        res.writeHead(404).end()
      }
    }catch(error){
      finish({error:error.message})
      res.writeHead(500).end()
    }
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  const profile = await mkdtemp(join(tmpdir(),'cab-instances-browser-'))
  const chrome=binary.endsWith('chromium')
  const args=chrome?['--headless','--no-sandbox','--disable-gpu','--disable-background-networking',
    '--no-first-run','--user-data-dir='+profile]:['--headless','--no-remote','--profile',profile]
  const child=spawn(binary,[...args,'http://127.0.0.1:'+server.address().port],{stdio:'ignore',detached:true})
  const stopped=once(child,'exit')
  let timer
  try{
    const outcome=await Promise.race([result,new Promise(done=>{
      timer=setTimeout(()=>done({error:'Délai de recette dépassé'}),45000)
    }),stopped.then(([code])=>({error:'Sortie navigateur '+code}))])
    assert.equal(outcome.ok,true,binary+' '+(outcome.error??''))
    console.log(binary+' · Instances et bases vérifiées à 390 et 1440 px')
  }finally{
    clearTimeout(timer)
    server.closeAllConnections()
    server.close()
    if(child.exitCode===null){
      try{process.kill(-child.pid,'SIGTERM')}catch(error){if(error.code!=='ESRCH') throw error}
      await stopped
    }
    await rm(profile,{recursive:true,force:true})
  }
}
