import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {mkdtemp,readFile,rm,writeFile} from 'node:fs/promises'
import {createServer} from 'node:http'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'

const bundle=resolve(process.argv[2]??'/usr/lib/cab/web')
const index=await readFile(join(bundle,'index.html'))
const packages=['containerd.io','docker-ce','docker-ce-cli','docker-buildx-plugin','docker-compose-plugin']
  .map(name=>({name,version:'1.2.3'}))

async function browserAssertions(){
  const check=(condition,label)=>{if(!condition)throw Error(label)}
  const wait=async (label,read)=>{
    for(let i=0;i<300;i++){
      const value=read()
      if(value)return value
      await new Promise(resolve=>setTimeout(resolve,50))
    }
    throw Error('Élément attendu indisponible · '+label)
  }
  const widths=[]
  async function page(path,width){
    const frame=document.createElement('iframe')
    frame.style.width=width+'px'
    frame.style.height='1600px'
    frame.src=path
    document.body.append(frame)
    await wait('titre '+path,()=>frame.contentDocument?.querySelector('h1'))
    return frame
  }
  const gap=frame=>{
    const doc=frame.contentDocument
    return doc.querySelector('h1').getBoundingClientRect().top-
      doc.querySelector('.project-content .project-tabs').getBoundingClientRect().bottom
  }
  for(const width of [390,1280,1440]){
    const docker=await page('/devops/docker',width)
    const database=await page('/devops/database',width)
    const project=await page('/projects/cab',width)
    const doc=docker.contentDocument
    const engine=await wait('bloc Docker',()=>doc.querySelector('article[aria-labelledby="docker-engine-title"]'))
    const activation=await wait('interrupteur',()=>engine.querySelector('[role="switch"][aria-checked="true"]'))
    const configuration=await wait('bloc Configuration',
      ()=>project.contentDocument.querySelector('.project-home .project-configuration-card'))
    project.contentDocument.body.style.minHeight='200vh'
    const projectRoot=project.contentDocument.documentElement
    const dockerRoot=docker.contentDocument.documentElement
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
    check(projectRoot.scrollHeight>projectRoot.clientHeight&&dockerRoot.scrollHeight===dockerRoot.clientHeight,
      'Défilement vertical asymétrique à '+width+' px')
    check(docker.contentWindow.innerWidth===width&&project.contentWindow.innerWidth===width,
      'Fenêtres comparables à '+width+' px')
    const dockerWidth=engine.getBoundingClientRect().width
    const projectWidth=configuration.getBoundingClientRect().width
    check(dockerWidth===projectWidth,
      'Largeur à '+width+' px · Docker '+dockerWidth+' px · Projet '+projectWidth+' px')
    widths.push({viewport:width,docker:dockerWidth,project:projectWidth})
    check(Math.abs(gap(docker)-gap(database))<1,'Espacement du titre à '+width+' px')
    check(activation.previousElementSibling?.textContent==='Éditer','Ordre Éditer puis switch')
    const heading=engine.querySelector('h2')
    const logo=heading.firstElementChild
    check(logo?.matches('svg.apt-repository-logo-icon')&&logo.querySelector('title')?.textContent==='Docker',
      'Logo Docker devant le titre')
    const row=[...engine.querySelectorAll('.project-configuration-values dt')]
      .find(label=>label.textContent==='docker-compose-plugin')
    const labels=[...engine.querySelectorAll('.project-configuration-values dt')].map(e=>e.textContent)
    check(labels.at(-3)==='Docker Compose'&&labels.at(-2)==='Dive'&&labels.at(-1)==='Drivers Nvidia',
      'Dernières lignes Compose, Dive et NVIDIA dans cet ordre')
    const service=[...engine.querySelectorAll('.project-configuration-values dt')]
      .find(label=>label.textContent==='Service Docker')
    const css=node=>docker.contentWindow.getComputedStyle(node)
    check(row?.nextElementSibling?.textContent==='1.2.3', 'Version dans une ligne Projet')
    check(css(row).fontSize===css(service).fontSize&&css(row.nextElementSibling).fontSize===
      css(service.nextElementSibling).fontSize, 'Typographie des versions alignée sur les valeurs Projet')
    check(!engine.textContent.includes('Opération Docker · Terminé')&&!engine.textContent.includes('docker-fixture-receipt'),
      'Reçu du moteur terminé masqué')
    const nvidia=[...engine.querySelectorAll('button')].find(item=>item.textContent==='Oui')
    nvidia.click()
    const detail=await wait('overview NVIDIA',()=>doc.querySelector('dialog[open][aria-label="Drivers Nvidia"]'))
    check(detail.textContent.includes('nvidia-driver')&&detail.textContent.includes('620.1'),'Inventaire NVIDIA')
    detail.querySelector('button').click()
    activation.previousElementSibling.click()
    const editor=await wait('éditeur',()=>doc.querySelector('dialog[open][aria-label="Éditer Docker"]'))
    check(editor.querySelector('textarea').value==='registry.example.test:5000','Configuration existante reprise')
    const removeCompose=[...editor.querySelectorAll('button')].find(button=>button.textContent==='Désinstaller Docker Compose')
    const updateCompose=[...editor.querySelectorAll('button')].find(button=>button.textContent==='Mettre à jour Docker Compose')
    check(removeCompose&&!removeCompose.disabled&&updateCompose&&!updateCompose.disabled,'Reprise Compose détecté')
    removeCompose.click()
    const composeDialog=await wait('confirmation Compose',()=>doc.querySelector('dialog[open][aria-label="Docker Compose"]'))
    const composeConfirm=await wait('retrait Compose activé',()=>composeDialog.querySelector('button[type="submit"]:enabled'))
    check(composeConfirm.textContent.includes('Désinstaller'),'Confirmation du retrait de la copie détectée')
    const composeClose=[...composeDialog.querySelectorAll('button')].find(button=>button.textContent==='Fermer')
    composeClose.click()
    await wait('fermeture du retrait Compose',()=>!composeDialog.isConnected)
    activation.click()
    const dialog=await wait('confirmation',()=>doc.querySelector('dialog[open][aria-label="Désinstaller Docker"]'))
    await wait('plan de retrait',()=>dialog.textContent.includes('Docker Compose et Dive sont conservés'))
    const cancel=[...dialog.querySelectorAll('button')].find(button=>button.textContent==='Annuler')
    cancel.click()
    await wait('fermeture du plan',()=>!dialog.isConnected)
    check(activation.getAttribute('aria-checked')==='true','Annuler laisse le moteur installé')
    docker.remove()
    database.remove()
    project.remove()
  }
  for(const [state,title] of [['running','En cours'],['failed','Échec']]){
    await fetch('/fixture/motor/'+state,{method:'POST'})
    const docker=await page('/devops/docker',390)
    const receipt=await wait('reçu '+title,()=>[...docker.contentDocument.querySelectorAll('summary')]
      .find(item=>item.textContent==='Opération Docker · '+title))
    check(receipt.parentElement.textContent.includes('docker-fixture-receipt'),'Reçu accessible pendant '+state)
    docker.remove()
  }
  await fetch('/fixture/dive/absent',{method:'POST'})
  const absent=await page('/devops/docker',390)
  const absentDoc=absent.contentDocument
  const diveIsAbsent=await wait('lecteur local Dive absent',()=>[...absentDoc.querySelectorAll('dt')]
    .find(item=>item.textContent==='Dive')?.nextElementSibling)
  check(diveIsAbsent.textContent==='Absent','État local Dive absent')
  const editDive=[...absentDoc.querySelectorAll('button')].find(item=>item.textContent==='Éditer')
  editDive.click()
  const editDialog=await wait('éditeur Dive',()=>absentDoc.querySelector('dialog[open][aria-label="Éditer Docker"]'))
  const installDive=[...editDialog.querySelectorAll('button')].find(item=>item.textContent==='Installer Dive')
  check(installDive&&!installDive.disabled,'Installation disponible pour Dive absent')
  installDive.click()
  const diveDialog=await wait('confirmation Dive',()=>absentDoc.querySelector('dialog[open][aria-label="Dive"]'))
  const diveConfirm=await wait('installation confirmable',()=>diveDialog.querySelector('button[type="submit"]:enabled'))
  check(diveConfirm.textContent.includes('Installer')&&diveDialog.textContent.includes('/usr/bin/dive'),
    'Confirmation du paquet GitHub et du chemin système')
  const closeDive=[...diveDialog.querySelectorAll('button')].find(item=>item.textContent==='Fermer')
  closeDive.click()
  await wait('fermeture du plan Dive',()=>!diveDialog.isConnected)
  absent.remove()
  return widths
}

for(const binary of ['/usr/bin/chromium','/usr/bin/firefox']){
  const profile=await mkdtemp(join(tmpdir(),'cab-docker-browser-'))
  let settle
  const report=new Promise(resolve=>{settle=resolve})
  let mutations=0
  let motorState='completed'
  let diveInstalled=true
  const server=createServer(async(req,res)=>{
    const path=new URL(req.url,'http://127.0.0.1').pathname
    const send=(type,body)=>{res.setHeader('content-type',type);res.end(body)}
    const json=value=>send('application/json',JSON.stringify(value))
    if(path==='/result'){
      let value=''
      for await(const part of req)value+=part
      res.end()
      settle(value)
    }else if(path==='/'){
      send('text/html','<!doctype html><meta charset="utf-8"><body><script>('+browserAssertions.toString()+
        ')().then(widths=>fetch("/result",{method:"POST",body:JSON.stringify(widths)}),error=>fetch("/result",{method:"POST",body:String(error)}))</script>')
    }else if(path==='/api/v1/health'){
      json({state:'READY',initialized:true,csrf_token:'docker-fixture'})
    }else if(path==='/fixture/dive/absent'&&req.method==='POST'){
      diveInstalled=false
      json({installed:false})
    }else if(path.startsWith('/fixture/motor/')&&req.method==='POST'){
      motorState=path.split('/').at(-1)
      json({state:motorState})
    }else if(path==='/api/v1/projects'){
      json({projects:[{id:'docker-card-fixture',identifier:'cab',name:'CAB',root:'/fixture/cab',
        creation_state:'READY',public_metadata:{state:'ready',revision:1,values:{PROJECT_NAME:'CAB'}}}]})
    }else if(path==='/api/v1/projects/docker-card-fixture/change-stage-metrics'){
      json({changes:[],has_more:false})
    }else if(path==='/api/v1/devops/docker'){
      json({admin:true,installed:true,busy:false,packages,service:'active',toolkit:'1.20',
        compose:{version:'5.8.1',path:'/usr/local/bin/docker-compose',can_remove:true,can_update:true,receipt:null},
        dive:{installed:diveInstalled,version:diveInstalled?'0.13.1':null,path:diveInstalled?'/usr/bin/dive':null,
          can_install:!diveInstalled,can_remove:diveInstalled,can_update:false,receipt:null},
        nvidia:{present:true,active_version:'620.1',packages:[{name:'nvidia-driver',architecture:'amd64',version:'620.1'}]},
        settings:{log_driver:'syslog',insecure_registries:['registry.example.test:5000']},
        operations:[{id:'docker-fixture-receipt',state:motorState,error:motorState==='failed'?'Erreur APT':null}]})
    }else if(path==='/api/v1/devops/github-packages'){
      json({admin:true,packages:[{repository:'docker/compose',url:'https://github.com/docker/compose',
        name:'Docker Compose',major:null,asset:'docker-compose-linux-{arch}',member:'docker-compose',
        metadata_revision:0,outdated:true,error:null,checked_at:null,operations:[],
        local:{managed:false,version:'5.8.1',path:'/usr/local/bin/docker-compose',adoption:{kind:'binary'}},
        remote:{tag:'v5.8.2',version:'5.8.2',name:'docker-compose-linux-x86_64',sha256:'fixture',size:1},
        update_digest:'fixture-update',remove_digest:'fixture-remove'},
        {repository:'wagoodman/dive',url:'https://github.com/wagoodman/dive',name:'Dive',major:null,
          asset:'dive_{version}_linux_{debian_arch}.deb',member:'dive',metadata_revision:0,outdated:false,
          error:null,checked_at:null,operations:[],local:null,
          remote:{tag:'v0.13.1',version:'0.13.1',name:'dive_0.13.1_linux_amd64.deb',sha256:'dive-fixture',size:1}}]})
    }else if(/^\/api\/v1\/devops\/github-packages\/(docker\/compose|wagoodman\/dive)\/operations$/.test(path)){
      mutations++
      json({id:'github-fixture',state:'pending'})
    }else if(path==='/api/v1/devops/docker/plan'){
      json({digest:'fixture',plan:{packages:packages.map(row=>row.name),repositories:[],containers:[],changes:[],
        daemon:null,compose:null}})
    }else if(path==='/api/v1/devops/docker/operations'){
      mutations++
      json({id:'fixture',state:'pending'})
    }else if(path==='/api/v1/devops/database-instances'){
      json([])
    }else if(path==='/api/v1/interface/preferences'){
      json({font_scale:100,component_style:{}})
    }else if(path==='/api/v1/devops/apt-packages'){
      json({admin:true,busy:false,repositories:[],packages:[]})
    }else if(path.startsWith('/api/')){
      json({})
    }else if(path.startsWith('/assets/')&&!path.includes('..')){
      const type=path.endsWith('.css')?'text/css':'text/javascript'
      try{send(type,await readFile(join(bundle,path)))}catch{res.writeHead(404);res.end()}
    }else{
      send('text/html',index)
    }
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  if(binary.endsWith('firefox'))await writeFile(join(profile,'user.js'),
    'user_pref("network.manage-offline-status", false);\n')
  const args=binary.endsWith('chromium')
    ?['--headless','--no-sandbox','--disable-dev-shm-usage','--user-data-dir='+profile]
    :['--headless','--no-remote','--profile',profile]
  const child=spawn(binary,[...args,'http://127.0.0.1:'+server.address().port],{stdio:'ignore',detached:true})
  const timeout=setTimeout(()=>settle('Délai de recette dépassé'),70000)
  child.once('error',error=>settle(error.message))
  try{
    const outcome=await report
    assert.ok(outcome.startsWith('['),binary+' · '+outcome)
    const widths=JSON.parse(outcome)
    assert.deepEqual(widths.map(item=>item.viewport),[390,1280,1440])
    for(const entry of widths)assert.equal(entry.docker,entry.project,binary+' · '+entry.viewport+' px')
    assert.equal(mutations,0,'Annulation sans écriture système')
    console.log(binary+' · '+JSON.stringify(widths))
  }finally{
    clearTimeout(timeout)
    if(child.pid){
      try{process.kill(-child.pid,'SIGKILL')}catch(error){if(error.code!=='ESRCH')throw error}
      if(child.exitCode===null&&child.signalCode===null)await once(child,'exit')
    }
    server.closeAllConnections()
    await new Promise(resolve=>server.close(resolve))
    await rm(profile,{recursive:true,force:true})
  }
}
