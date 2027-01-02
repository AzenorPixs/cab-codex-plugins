import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {mkdtemp, readFile, rm, writeFile} from 'node:fs/promises'
import {createServer} from 'node:http'
import {tmpdir} from 'node:os'
import {join, resolve} from 'node:path'

const dist = resolve(process.argv[2] ?? 'frontend/dist')
const switchesOnly = process.argv[3] === '--switches-only'
const index = await readFile(join(dist, 'index.html'))
const fixture = {name:'cab', id:'postgresql-17/cab', major:'17', directory:'/var/lib/postgresql/17/cab',
  status:'online', protected:true, settings:{server:'127.0.0.1',port:5433}, observed:{server:'127.0.0.1',port:5433}}
const modifiable = {...fixture,name:'recette',id:'postgresql-17/recette',protected:false}
const apt = ['16','17','18'].map(major => ({
  id:'postgresql-'+major+'--debian', package:'postgresql-'+major, local:major==='16'?null:major+'.12',
  actions:major==='16'?[]:['uninstall'], operations:[], postgresql:{major, source:'debian', local_source:'debian', observed:true,
    supported:true, binary:'/usr/lib/postgresql/'+major+'/bin/postgres', clusters:[],
    protected_clusters:major==='17'?['cab']:[], checked_links:{}},
}))
apt.push(...['17','18'].map(major=>{
  const original=apt.find(row=>row.package==='postgresql-'+major)
  return {...original,id:original.package+'--pgdg',repository_name:'PGDG',
    actions:['switch-source'],postgresql:{...original.postgresql,source:'pgdg'}}
}))
const independent={...modifiable,major:'18',name:'independante',id:'postgresql-18/independante'}

async function assertPage(instanceDirectory, switchesOnly) {
  const iframe = document.createElement('iframe')
  document.body.append(iframe)
  const check = (condition, label) => {if (!condition) throw Error(label)}
  const wait = async (label, read) => {
    for (let attempt=0;attempt<320;attempt++) {
      const result = read()
      if (result) return result
      await new Promise(done => setTimeout(done, 50))
    }
    throw Error(label)
  }
  const loadInstances = async count => {
    const previousDocument = iframe.contentDocument
    iframe.src = count === 1 ? '/devops/database?fixture=single' : '/devops/database'
    return wait('Instances', () => iframe.contentDocument !== previousDocument &&
      iframe.contentDocument?.querySelector('h1')?.textContent === 'Instances' && iframe.contentDocument)
  }
  const checkCardWidths = async (doc, count, viewport) => {
    const cards = await wait('Cartes PostgreSQL', () => {
      const visibleCards = [...doc.querySelectorAll('#instance-panel-postgresql article.devops-system-card')]
      return visibleCards.length === count && visibleCards
    })
    const grid = cards[0].parentElement
    const reference = doc.createElement('div')
    reference.className = 'agents-grid project-forges'
    reference.style.position = 'fixed'
    reference.style.inset = '0 auto auto 0'
    reference.style.visibility = 'hidden'
    reference.style.width = grid.getBoundingClientRect().width + 'px'
    for (const card of cards) reference.append(card.cloneNode(false))
    grid.after(reference)
    try {
      cards.forEach((card, index) => {
        const measured = card.getBoundingClientRect().width
        const expected = reference.children[index].getBoundingClientRect().width
        check(measured > 0 && Math.abs(measured - expected) < 1,
          'Largeur standard à '+viewport+' px avec '+count+' carte(s) : '+measured+' px, attendu '+expected+' px')
      })
    } finally {
      reference.remove()
    }
  }
  for (const width of [390,1440]) {
    iframe.style.cssText = 'width:'+width+'px;height:930px;border:0'
    await checkCardWidths(await loadInstances(1), 1, width)
    const doc = await loadInstances(3)
    await checkCardWidths(doc, 3, width)
    const tabList = doc.querySelector('[role="tablist"][aria-label="Catégories d’instances"]')
    check(tabList?.previousElementSibling?.textContent === 'Instances', 'Onglets sous le titre Instances')
    const tabs = [...tabList.querySelectorAll('[role="tab"]')]
    check(tabs.map(tab => tab.textContent).join(',') === 'Docker,MariaDB,PostgreSQL', 'Ordre des catégories')
    check(tabList.scrollWidth <= tabList.clientWidth, 'Onglets visibles à la largeur de la page')

    const checkSelected = index => {
      tabs.forEach((tab, position) => {
        const panel = doc.getElementById(tab.getAttribute('aria-controls'))
        const selected = position === index
        check(tab.getAttribute('aria-selected') === String(selected) && tab.tabIndex === (selected ? 0 : -1),
          'Sélection et accès clavier de '+tab.textContent)
        check(panel?.hidden === !selected && panel.getAttribute('aria-labelledby') === tab.id,
          'Panneau associé à '+tab.textContent)
        if (selected && position < 2) {
          check(panel.textContent === 'Inventaire non disponible', 'Message de '+tab.textContent)
        }
      })
    }
    const key = (tab, value) => tab.dispatchEvent(new iframe.contentWindow.KeyboardEvent('keydown', {
      key:value, bubbles:true, cancelable:true,
    }))
    checkSelected(2)
    tabs[0].click()
    await wait('Sélection Docker', () => tabs[0].getAttribute('aria-selected') === 'true')
    checkSelected(0)
    tabs[0].focus()
    key(tabs[0], 'ArrowRight')
    await wait('Sélection MariaDB', () => tabs[1].getAttribute('aria-selected') === 'true')
    checkSelected(1)
    check(doc.activeElement === tabs[1], 'Focus MariaDB')
    key(tabs[1], 'End')
    await wait('Retour PostgreSQL', () => tabs[2].getAttribute('aria-selected') === 'true')
    checkSelected(2)
    check(doc.activeElement === tabs[2], 'Focus PostgreSQL')

    const active = await wait('Instance en ligne', () => doc.querySelector('article a[href="/devops/database/cab"]'))
    const menu = doc.querySelector('nav[aria-label="Navigation Base de données"]')
    check(menu.querySelector('a[aria-label="Accueil Base de données"]').getAttribute('href') === '/devops/database',
      'Maison de la liste')
    check(menu.querySelector('a[href="/devops/database/cab"]').textContent === 'cab', 'Onglet cab')
    const card = active.closest('article')
    const presence = card.querySelector('button[role="switch"]')
    check(!presence.disabled && presence.getAttribute('aria-checked') === 'true','Service CAB en ligne')
    presence.click()
    const serviceProtection=await wait('Overview de protection du service',()=>doc.querySelector('dialog[open]'))
    check(serviceProtection.textContent.includes('héberge la base applicative de CAB'),'Motif du service protégé')
    serviceProtection.querySelector('button').click()
    await wait('Fermeture de la protection du service',()=>!serviceProtection.isConnected)
    const shared = doc.querySelector('article a[href="/devops/database/recette"]')?.closest('article')
    const switchService=shared?.querySelector('button[role="switch"]')
    check(switchService&&!switchService.disabled,'Une instance ordinaire partageant la majeure reste pilotable')
    switchService.click()
    await wait('Cluster arrêté et conservé',()=>switchService.getAttribute('aria-checked')==='false'&&
      doc.contains(shared))
    switchService.click()
    await wait('Cluster redémarré',()=>switchService.getAttribute('aria-checked')==='true')
    if (switchesOnly) continue
    check(![...doc.querySelectorAll('article')].some(item=>item.textContent.includes('PostgreSQL 16')),
      'Paquet sans instance masqué')
    check(card.querySelectorAll('[role="switch"]').length===1,'Bascule de source absente de la carte')
    const add=[...doc.querySelectorAll('button')].find(button=>button.textContent==='Ajouter une instance de base de donnée')
    check(add,'Commande d’ajout')
    add.click()
    const addDialog=await wait('Overview d’ajout',()=>doc.querySelector('dialog[open]'))
    const selectors=[...addDialog.querySelectorAll('select')]
    check([...selectors[0].options].map(option=>option.textContent).join(',')===
      'PostgreSQL 16,PostgreSQL 17,PostgreSQL 18,PostgreSQL 19','Liste des majeures')
    check(selectors[1].value==='APT'&&selectors[2].options.length===2,'Type et choix de la source')
    const formField=label=>[...addDialog.querySelectorAll('label')].find(node=>node.firstChild.textContent===label)
      ?.querySelector('input')
    check(formField('Paquet').value==='postgresql-17'&&formField('Serveur').value==='127.0.0.1','Paquet et IP')
    await wait('Port libre proposé',()=>formField('Port').value==='5434')
    const inputSetter=Object.getOwnPropertyDescriptor(iframe.contentWindow.HTMLInputElement.prototype,'value').set
    const nameField=formField('Nom')
    inputSetter.call(nameField,'nouvelle_'+width)
    nameField.dispatchEvent(new iframe.contentWindow.Event('input',{bubbles:true}))
    addDialog.querySelector('button[type="submit"]').click()
    const confirmAdd=await wait('Confirmation du plan',()=>[...addDialog.querySelectorAll('button')]
      .find(button=>button.textContent==='Confirmer l’ajout'))
    check(addDialog.textContent.includes('dépôt sera activé'),'Dépôt automatique annoncé')
    confirmAdd.click()
    await wait('Fin de la création',()=>addDialog.textContent.includes('Instance créée et démarrée.'))
    ;[...addDialog.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
    await wait('Fermeture de la création',()=>!addDialog.isConnected)

    const fields = [...card.querySelectorAll('dt')].map(item=>item.textContent)
    check(fields.at(-1) === 'Instance(s)' && !fields.includes('Serveur') && !fields.includes('Port'),
      'Ligne Instance(s) seule')
    check(active.textContent === 'cab' && !card.textContent.includes(instanceDirectory), 'Nom du cluster')
    check(card.querySelector('[aria-label="Documentation PostgreSQL 17"]').href === 'https://www.postgresql.org/docs/17/',
      'Lien du logo')
    const edit = card.querySelector('button[aria-label^="Éditer l’instance"]')
    check(edit && !edit.disabled, 'Éditer est disponible sur cab')
    check(!card.textContent.includes('Instance protégée'), 'Libellé de protection absent du bloc')
    const licence = [...card.querySelectorAll('dt')].find(field=>field.textContent==='Licence')
      ?.nextElementSibling?.querySelector('button')
    check(licence, 'Lien Licence présent')
    const linkStyle = iframe.contentWindow.getComputedStyle(active)
    const licenceStyle = iframe.contentWindow.getComputedStyle(licence)
    for (const property of ['fontFamily','fontSize','fontWeight','color']) {
      check(linkStyle[property] === licenceStyle[property], 'Style Instance(s) / Licence · '+property)
    }
    edit.click()
    const overview = await wait('Overview des réglages', () => doc.querySelector('dialog[open][aria-label="Éditer l’instance cab"]'))
    const server = overview.querySelector('input:not([type])')
    const port = overview.querySelector('input[type="number"]')
    const save = overview.querySelector('button[type="submit"]')
    check(server?.value === '127.0.0.1' && port?.value === '5433', 'Réglages de cab affichés')
    check(server.readOnly && port.readOnly, 'Champs de cab en lecture seule')
    check(overview.querySelector('select')?.disabled,'Source de CAB grisée')
    check(save?.textContent === 'Enregistrer' && save.disabled, 'Enregistrer grisé')
    overview.querySelector('form').dispatchEvent(new iframe.contentWindow.Event('submit',{bubbles:true,cancelable:true}))
    overview.querySelector('button[type="button"]').click()
    await wait('Fermeture de l’Overview', () => !overview.isConnected)
    const ordinary=doc.querySelector('article a[href="/devops/database/independante"]').closest('article')
    ordinary.querySelector('button[aria-label^="Éditer l’instance"]').click()
    const editor18=await wait('Édition de la source',()=>doc.querySelector('dialog[open]'))
    const source18=editor18.querySelector('select')
    check(source18&&!source18.disabled,'Source indépendante éditable')
    source18.value='postgresql-18--pgdg'
    source18.dispatchEvent(new iframe.contentWindow.Event('change',{bubbles:true}))
    editor18.querySelector('button[type="submit"]').click()
    const sourceDialog=await wait('Parcours APT',()=>doc.querySelector('dialog[open][aria-label$="PGDG"]'))
    ;[...sourceDialog.querySelectorAll('button')].find(button=>button.textContent==='Préparer · Changer de source').click()
    await wait('Plan de changement de source',()=>sourceDialog.textContent.includes('Confirmer · Changer de source'))
    ;[...sourceDialog.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
    await wait('Fermeture du changement de source',()=>!sourceDialog.isConnected)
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
    const headers = [...details.querySelectorAll('table[aria-label="Bases de données"] thead th')].map(cell=>cell.textContent)
    check(headers.join('|')==='Nom|Utilisateur(s)|Chemin|Taille|Devops|Actions', 'Colonnes du tableau')
    const protectedDelete=details.querySelector('button[aria-label="Supprimer la base cab · Base protégée"]')
    check(protectedDelete&&!protectedDelete.disabled, 'Corbeille explicative CAB')
    protectedDelete.click()
    const baseProtection=await wait('Protection de CAB',()=>details.querySelector('dialog[open][aria-label="Base protégée · cab"]'))
    check(baseProtection.textContent.includes('utilisée par CAB')&&baseProtection.textContent.includes('impossible'),
      'Motif de protection de la base applicative')
    baseProtection.querySelector('button').click()
    await wait('Fermeture de la protection',()=>!baseProtection.isConnected)
    const cabEdit=details.querySelector('button[aria-label="Éditer la base cab"]')
    check(cabEdit&&!cabEdit.disabled, 'Édition des droits sur CAB')
    cabEdit.click()
    const cabEditor=await wait('Droits de CAB',()=>details.querySelector('dialog[open]'))
    const cabGrant=await wait('Premier droit sur CAB',()=>cabEditor.querySelector('[aria-label="nouveau · Connexion directe"]'))
      .catch(error=>{throw Error(error.message+' · '+cabEditor.textContent+' · réseau '+iframe.contentWindow.navigator.onLine)})
    check(!cabGrant.disabled&&!cabEditor.querySelector('form'), 'Droits modifiables et drapeau protégé')
    check(![...cabEditor.querySelectorAll('button')].some(button=>button.textContent==='nouveau'), 'Rôle CAB en lecture seule')
    cabGrant.click()
    const cabRow=cabEdit.closest('tr')
    await wait('Utilisateur affiché après octroi',()=>cabRow.querySelector('[data-label="Utilisateur(s)"]').textContent.includes('nouveau'))
    ;[...cabEditor.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
    await wait('Édition CAB fermée',()=>!cabEditor.isConnected)
    cabEdit.click()
    const reopened=await wait('Réouverture de la base CAB',()=>details.querySelector('dialog[open]'))
    const revoke=await wait('Droit direct accordé',()=>reopened.querySelector('[aria-label="nouveau · Connexion directe"]:checked'))
    revoke.click()
    await wait('Utilisateur retiré après révocation',()=>!cabRow.querySelector('[data-label="Utilisateur(s)"]').textContent.includes('nouveau'))
    ;[...reopened.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
    await wait('Révocation CAB fermée',()=>!reopened.isConnected)
    const addDatabase=[...details.querySelectorAll('button')].find(button=>button.textContent.trim()==='Ajouter une base de données')
    check(addDatabase&&!addDatabase.disabled, 'Ajout accessible sur cab')
    addDatabase.click()
    const creation=await wait('Overview de création',()=>details.querySelector('dialog[open][aria-label="Ajouter une base de données"]'))
    const form=creation.querySelector('form')
    const submit=form.querySelector('button[type="submit"]')
    const password=creation.querySelector('#database-creation-password')
    check(submit.disabled&&password.type==='password','Champs requis et mot de passe masqué')
    const win=iframe.contentWindow
    const inputValue=Object.getOwnPropertyDescriptor(win.HTMLInputElement.prototype,'value').set
    const setInput=(input,value)=>{
      inputValue.call(input,value)
      input.dispatchEvent(new win.Event('input',{bubbles:true}))
    }
    const [databaseInput,roleInput]=form.querySelectorAll('input:not([type])')
    setInput(databaseInput,'RECETTE_'+width)
    setInput(roleInput,'role_'+width)
    const generate=[...form.querySelectorAll('button')].find(button=>button.textContent==='Générer')
    generate.click()
    await wait('Mot de passe généré',()=>password.value.length===22)
    check(/[a-z]/.test(password.value)&&/[A-Z]/.test(password.value)&&/[0-9]/.test(password.value)&&
      /[^a-zA-Z0-9]/.test(password.value),'Quatre familles de caractères')
    const show=form.querySelector('[aria-label="Afficher le mot de passe"]')
    show.click()
    await wait('Mot de passe visible',()=>password.type==='text')
    form.querySelector('[aria-label="Masquer le mot de passe"]').click()
    await wait('Mot de passe de nouveau masqué',()=>password.type==='password')
    const options=form.querySelectorAll('input[type="checkbox"]')
    check([...options].slice(0,3).every(option=>option.checked&&option.matches(':disabled')),
      'Droits du propriétaire affichés')
    check(!options[4].checked,'Protection décochée par défaut')
    options[3].click()
    if(width===1440) options[4].click()
    check(!submit.disabled,'Formulaire prêt')
    submit.click()
    await wait('Fermeture de la création',()=>!creation.isConnected)
    const created=await wait('Base créée visible',()=>details.querySelector('[aria-label="Éditer la base recette_'+width+'"]')?.closest('tr'))
    check(created.querySelector('[aria-label="Utilisable pour les tests DevOps"]'),'Drapeau Devops après création')
    const createdName='recette_'+width
    created.querySelector('[aria-label="Éditer la base '+createdName+'"]').click()
    const createdEditor=await wait('Édition de la base ordinaire de cab',()=>details.querySelector('dialog[open]'))
    const selector=await wait('Propriétaire éditable',()=>createdEditor.querySelector('select'))
    check(selector.value==='role_'+width,'Propriétaire dédié à la création')
    selector.value='autre_'+width
    selector.dispatchEvent(new win.Event('change',{bubbles:true}))
    selector.closest('form').querySelector('[type=submit]').click()
    await wait('Transfert de propriété affiché',()=>created.querySelector('[data-label="Utilisateur(s)"]').textContent.includes('autre_'+width))
    const buttonNamed=(scope,label)=>[...scope.querySelectorAll('button')].find(button=>button.textContent===label)
    const devopsSave=buttonNamed(createdEditor,'Enregistrer le drapeau Devops')
    devopsSave.closest('form').querySelector('input').click()
    devopsSave.click()
    await wait('DevOps désactivé sur le cluster cab',()=>created.querySelector('[aria-label="Indisponible pour les tests DevOps"]'))
    devopsSave.closest('form').querySelector('input').click()
    devopsSave.click()
    await wait('DevOps réactivé sur le cluster cab',()=>created.querySelector('[aria-label="Utilisable pour les tests DevOps"]'))
    const protectSave=buttonNamed(createdEditor,'Enregistrer la protection')
    const protection=protectSave.closest('form').querySelector('input')
    check(protection.checked===(width===1440),'Protection initiale affichée')
    if(!protection.checked){
      protection.click()
      protectSave.click()
    }
    const protectedLabel='Supprimer la base '+createdName+' · Base protégée'
    const protectedTrash=await wait('Corbeille reflète le drapeau',()=>created.querySelector('[aria-label="'+protectedLabel+'"]'))
    buttonNamed(createdEditor,'Fermer').click()
    await wait('Fermeture de la fiche ordinaire',()=>!createdEditor.isConnected)
    protectedTrash.click()
    const blocked=await wait('Explication de la protection manuelle',()=>details.querySelector('dialog[open]'))
    check(blocked.textContent.includes('drapeau Protégé')&&blocked.textContent.includes('impossible'),'Motif de protection manuelle')
    buttonNamed(blocked,'Fermer').click()
    await wait('Fermeture du motif manuel',()=>!blocked.isConnected)
    created.querySelector('[aria-label="Éditer la base '+createdName+'"]').click()
    const unprotect=await wait('Édition pour retirer la protection',()=>details.querySelector('dialog[open]'))
    const unprotectSave=buttonNamed(unprotect,'Enregistrer la protection')
    unprotectSave.closest('form').querySelector('input').click()
    unprotectSave.click()
    const trash=await wait('Corbeille disponible',()=>created.querySelector('[aria-label="Supprimer la base '+createdName+'"]'))
    buttonNamed(unprotect,'Fermer').click()
    await wait('Retour au tableau',()=>!unprotect.isConnected)
    trash.click()
    const confirmDeletion=await wait('Confirmation de suppression sur cab',()=>details.querySelector('dialog[open]'))
    buttonNamed(confirmDeletion,'Supprimer définitivement').click()
    await wait('Base ordinaire supprimée sur cab',()=>!created.isConnected)
    const detailMenu = details.querySelector('nav[aria-label="Navigation Base de données"]')
    check(detailMenu.querySelector('a[href="/devops/database/cab"]').textContent === 'cab', 'Onglet cab sur la fiche')
    detailMenu.querySelector('a[aria-label="Accueil Base de données"]').click()
    await wait('Retour Maison', () => details.querySelector('h1')?.textContent==='Instances')
    check(details.querySelector('[role="tab"][aria-selected="true"]')?.textContent === 'PostgreSQL',
      'PostgreSQL sélectionné au retour Maison')
    iframe.src = '/devops/database/postgresql-17'
    await wait('Ancienne route retirée', () =>
      iframe.contentDocument.querySelector('[role="alert"]')?.textContent==='Instance PostgreSQL introuvable.')
  }
  if (switchesOnly) return
  iframe.src = '/devops/database/recette'
  const doc = await wait('Tableau de l’instance de recette', () =>
    iframe.contentDocument.querySelector('button[aria-label="Éditer la base atelier"]') && iframe.contentDocument)
  const target=doc.querySelector('button[aria-label="Éditer la base atelier"]').closest('tr')
  const unavailable='[aria-label="Indisponible pour les tests DevOps"]'
  const available='[aria-label="Utilisable pour les tests DevOps"]'
  check(iframe.contentWindow.getComputedStyle(target.querySelector(unavailable)).color==='rgb(255, 255, 255)',
    'Tiret blanc')
  for(const name of ['postgres','template0','template1']){
    const edit=doc.querySelector('button[aria-label="Éditer la base '+name+'"]')
    check(edit&&!edit.disabled, 'Édition de '+name)
    const trash=doc.querySelector('button[aria-label="Supprimer la base '+name+' · Base protégée"]')
    check(trash&&!trash.disabled, 'Corbeille explicative de '+name)
    trash.click()
    const explanation=await wait('Motif de protection de '+name,()=>doc.querySelector('dialog[open]'))
    check(explanation.textContent.includes('fonctionnement de PostgreSQL'),'Motif PostgreSQL')
    explanation.querySelector('button').click()
    await wait('Fermeture du motif de '+name,()=>!explanation.isConnected)
    edit.click()
    const dialog=await wait('Édition de '+name,()=>doc.querySelector('dialog[open]'))
    await wait('Droits de '+name,()=>dialog.querySelector('[aria-label="recette · Connexion directe"]'))
    ;[...dialog.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
    await wait('Fermeture de '+name,()=>!dialog.isConnected)
  }
  target.querySelector('[aria-label="Éditer la base atelier"]').click()
  const editor=await wait('Overview d’édition',()=>doc.querySelector('dialog[open]'))
  check(editor.getAttribute('aria-label')==='Éditer la base atelier','Titre de l’éditeur')
  await wait('Droits de la base',()=>editor.querySelector('[aria-label="recette · Connexion directe"]'))
  const devopsSave=[...editor.querySelectorAll('button')].find(button=>button.textContent==='Enregistrer le drapeau Devops')
  devopsSave.closest('form').querySelector('input').click()
  devopsSave.click()
  await wait('Drapeau mis à jour',()=>target.querySelector(available))
  check(iframe.contentWindow.getComputedStyle(target.querySelector(available)).color==='rgb(37, 133, 82)', 'Coche verte')
  ;[...editor.querySelectorAll('button')].find(button=>button.textContent==='Fermer').click()
  await wait('Fermeture de l’édition',()=>!editor.isConnected)
  const openDelete=()=>target.querySelector('[aria-label="Supprimer la base atelier"]').click()
  const deleteDialog=()=>doc.querySelector('dialog[open][aria-label="Supprimer la base atelier"]')
  openDelete()
  const confirmation=await wait('Overview de suppression',deleteDialog)
  check(confirmation.textContent.includes('recette · PostgreSQL 17'), 'Instance et version dans la confirmation')
  ;[...confirmation.querySelectorAll('button')].find(button=>button.textContent==='Annuler').click()
  await wait('Fermeture après annulation',()=>!confirmation.isConnected)
  check(doc.contains(target), 'Annulation sans suppression')
  openDelete()
  const reopen=await wait('Nouvelle confirmation',deleteDialog)
  ;[...reopen.querySelectorAll('button')].find(button=>button.textContent==='Supprimer définitivement').click()
  await wait('Ligne supprimée',()=>!doc.contains(target))
}

const cases = {
  '/api/v1/health': {state:'READY', initialized:true, csrf_token:'fixture'},
  '/api/v1/interface/preferences': {font_scale:100, component_style:{}},
  '/api/v1/devops/apt-packages': {admin:true,busy:false,repositories:[],packages:apt},
  '/api/v1/devops/database-instances': [modifiable,fixture],
  '/api/v1/devops/database-instances/17': {admin:true,instance:fixture,databases:[
    {name:'cab',oid:16384,settings_editable:false,deletion_protection:'cab',devops:false,size:2362232013,paths:['/var/lib/postgresql/17/cab/base/16384'],users:['recette'],template:false},
  ]},
  '/api/v1/projects': {projects:[]},
}
for (const binary of ['/usr/bin/chromium','/usr/bin/firefox']) {
  let finish
  let protectedSettingsRequests=0
  let serviceState='online'
  const creationReceipts=[]
  let cabGranted=false
  const createdDatabases=[]
  const cabRoles=()=>({owner:'postgres',roles:[{identifier:'nouveau',protected:false,direct:cabGranted?['CONNECT']:[],effective:['CONNECT']}]})
  const databases = [
    {name:'atelier',oid:17001,protected:false,settings_editable:true,deletion_protection:null,devops:false,template:false,users:['recette'],paths:['/var/lib/postgresql/17/recette/base/17001'],size:4096},
    {name:'postgres',oid:5,settings_editable:false,deletion_protection:'postgresql',devops:false,template:false,users:[],paths:[],size:2048},
    {name:'template0',oid:4,settings_editable:false,deletion_protection:'postgresql',devops:false,template:true,users:[],paths:[],size:2048},
    {name:'template1',oid:1,settings_editable:false,deletion_protection:'postgresql',devops:false,template:true,users:[],paths:[],size:2048},
  ]
  const result = new Promise(done => {finish=done})
  const server = createServer(async (req,res) => {
    const url = new URL(req.url,'http://127.0.0.1')
    const path = url.pathname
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
        send('text/javascript','('+assertPage.toString()+')('+JSON.stringify(fixture.directory)+','+switchesOnly+').then(()=>({ok:true}),error=>({error:error.message})).then(value=>fetch("/result",{method:"POST",body:JSON.stringify(value)}))')
      }else if(path==='/api/v1/devops/database-instances'){
        const single = new URL(req.headers.referer ?? '/', url).searchParams.get('fixture') === 'single'
        const inventory = single ? [fixture] : [{...modifiable,status:serviceState},fixture,independent]
        send('application/json',JSON.stringify(inventory))
      }else if(path==='/api/v1/devops/database-instances/defaults'){
        send('application/json',JSON.stringify({server:'127.0.0.1',port:5434}))
      }else if(path==='/api/v1/devops/apt-packages'){
        send('application/json',JSON.stringify({...cases[path],packages:apt.map(row=>({...row,operations:[
          ...row.operations,...creationReceipts.filter(item=>item.variant===row.id)]}))}))
      }else if(path==='/api/v1/devops/database-instances/17/recette/service'){
        let body=''
        for await(const chunk of req) body+=chunk
        const {active}=JSON.parse(body)
        assert.equal(typeof active,'boolean')
        serviceState=active?'online':'down'
        send('application/json',JSON.stringify({...modifiable,status:serviceState}))
      }else if(path==='/api/v1/devops/apt-actions/postgresql/postgresql-17--debian/plan'||
        path==='/api/v1/devops/apt-actions/postgresql/postgresql-17--debian/operations'){
        let body=''
        for await(const chunk of req) body+=chunk
        const input=JSON.parse(body)
        assert.equal(input.action,'create-instance')
        assert.match(input.instance.name,/^nouvelle_(390|1440)$/)
        assert.deepEqual(input.instance,{name:input.instance.name,server:'127.0.0.1',port:5434})
        if(path.endsWith('/plan')){
          send('application/json',JSON.stringify({digest:'plan-creation',plan:{
            instance:input.instance,server_package:'postgresql-17',links:['postgresql-client-17'],
            packages:null,preparation:{activation:{}}}}))
        }else{
          assert.equal(input.digest,'plan-creation')
          assert.equal(input.confirmed,true)
          const receipt={id:input.request_id,variant:'postgresql-17--debian',action:'create-instance',
            error:null,at:'2026-12-31T00:00:00Z',state:'completed'}
          creationReceipts.push(receipt)
          send('application/json',JSON.stringify(receipt))
        }
      }else if(path==='/api/v1/devops/apt-actions/postgresql/postgresql-18--pgdg/plan'){
        let body=''
        for await(const chunk of req) body+=chunk
        assert.equal(JSON.parse(body).action,'switch-source')
        send('application/json',JSON.stringify({digest:'plan-source',plan:{before:'18.12',changes:[]}}))
      }else if(['/api/v1/devops/database-instances/17/cab/settings','/api/v1/devops/database-instances/17/cab/service'].includes(path)&&req.method==='POST'){
        protectedSettingsRequests++
        res.writeHead(409).end()
      }else if(path==='/api/v1/devops/database-instances/17'&&url.searchParams.get('cluster')==='recette'){
        send('application/json',JSON.stringify({admin:true,instance:modifiable,databases}))
      }else if(path==='/api/v1/devops/database-instances/17'&&url.searchParams.get('cluster')==='cab'){
        const data=cases[path]
        send('application/json',JSON.stringify({...data,databases:[...data.databases,...createdDatabases].map(database=>({
          ...database,users:cabGranted?[...database.users,'nouveau']:database.users,
        }))}))
      }else if(path==='/api/v1/devops/database-instances/17/cab/create'){
        assert.equal(req.method,'POST')
        let body=''
        for await(const chunk of req) body+=chunk
        const input=JSON.parse(body)
        assert.match(input.database,/^RECETTE_(390|1440)$/)
        assert.equal(input.identifier,'role_'+input.database.split('_').at(-1))
        assert.equal('privileges' in input,false)
        assert.equal(input.protect_deletion,input.database.endsWith('_1440'))
        assert.equal(input.devops,true)
        assert.equal(typeof input.password==='string'&&input.password.length===22,true)
        const name=input.database.toLowerCase()
        const oid=18000+createdDatabases.length
        createdDatabases.push({name,oid,settings_editable:true,deletion_protection:input.protect_deletion?'manual':null,
          devops:true,size:4096,paths:[],users:[input.identifier],template:false})
        send('application/json',JSON.stringify({name,oid,devops:true}))
      }else if(path==='/api/v1/devops/database-instances/17/cab/roles'){
        const row=createdDatabases.find(entry=>entry.name===url.searchParams.get('database'))
        const roles=row?{owner:row.users[0],roles:[...new Set([row.users[0],'autre_'+row.name.split('_').at(-1)])]
          .map(identifier=>({identifier,effective:[],direct:[],protected:identifier===row.users[0]}))}:cabRoles()
        send('application/json',JSON.stringify(roles))
      }else if(/^\/api\/v1\/devops\/database-instances\/17\/cab\/(owner|devops|protection|delete)$/.test(path)){
        assert.equal(req.method,'POST')
        let body=''
        for await(const chunk of req) body+=chunk
        const input=JSON.parse(body)
        const row=createdDatabases.find(entry=>entry.oid===input.oid&&entry.name===input.database)
        assert.ok(row)
        const action=path.split('/').at(-1)
        if(action==='owner'){
          assert.equal(input.expected_owner,row.users[0])
          row.users=[input.owner]
        }
        if(action==='devops') row.devops=input.enabled
        if(action==='protection') row.deletion_protection=input.enabled?'manual':null
        if(action==='delete'){
          assert.equal(input.confirmed,true)
          assert.equal(row.deletion_protection,null)
          createdDatabases.splice(createdDatabases.indexOf(row),1)
        }
        send('application/json',JSON.stringify({ok:true}))
      }else if(path==='/api/v1/devops/database-instances/17/cab/privileges'){
        assert.equal(req.method,'POST')
        let body=''
        for await(const chunk of req) body+=chunk
        const input=JSON.parse(body)
        assert.deepEqual(input,{database:'cab',role:'nouveau',privilege:'CONNECT',grant:!cabGranted})
        cabGranted=input.grant
        send('application/json',JSON.stringify(cabRoles()))
      }else if(path==='/api/v1/devops/database-instances/17/recette/roles'){
        send('application/json',JSON.stringify({owner:'recette',roles:[{identifier:'recette',protected:false,effective:['CONNECT'],direct:[]}]}))
      }else if(path==='/api/v1/devops/database-instances/17/recette/devops'||path==='/api/v1/devops/database-instances/17/recette/delete'){
        assert.equal(req.method,'POST')
        let body=''
        for await(const chunk of req) body+=chunk
        const input=JSON.parse(body)
        const target=databases.find(row=>row.oid===input.oid&&row.name===input.database)
        assert.ok(target&&!target.protected)
        if(path.endsWith('/devops')){
          assert.equal(input.enabled,true)
          target.devops=input.enabled
          send('application/json',JSON.stringify({devops:true}))
        }else{
          assert.equal(input.confirmed,true)
          databases.splice(databases.indexOf(target),1)
          send('application/json',JSON.stringify({deleted:true}))
        }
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
  // The isolated bank has a reachable loopback server without a network uplink.
  if(!chrome) await writeFile(join(profile,'user.js'),'user_pref("network.manage-offline-status", false);\n')
  const args=chrome?['--headless','--no-sandbox','--disable-gpu','--disable-background-networking',
    '--no-first-run','--user-data-dir='+profile]:['--headless','--no-remote','--profile',profile]
  const child=spawn(binary,[...args,'http://127.0.0.1:'+server.address().port],{stdio:'ignore',detached:true})
  const stopped=once(child,'exit')
  let timer
  try{
    const outcome=await Promise.race([result,new Promise(done=>{
      timer=setTimeout(()=>done({error:'Délai de recette dépassé'}),70000)
    }),stopped.then(([code])=>({error:'Sortie navigateur '+code}))])
    assert.equal(outcome.ok,true,binary+' '+(outcome.error??''))
    assert.equal(protectedSettingsRequests,0,binary+' · aucune requête de modification sur cab')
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
