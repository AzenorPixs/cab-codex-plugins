import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {mkdtemp, readFile, rm} from 'node:fs/promises'
import {createServer} from 'node:http'
import {tmpdir} from 'node:os'
import {join, resolve} from 'node:path'

const routes = [
  {engine:'apt', title:'APT', path:'/devops/system/packages/apt', table:'Paquets APT gérés', row:'fixture-apt'},
  {engine:'github', title:'Github', path:'/devops/system/packages/github', table:'Paquets Github', row:'Fixture Github'},
  {engine:'flatpak', title:'Flatpak', path:'/devops/flatpak/packages/flatpak', table:'Paquets Flatpak', row:'Fixture Flatpak'},
]
const aptTabs = 'nav[role="tablist"][aria-label="Gestion APT"]'
const profiles = ['default', 'admin', 'custom']
const date = '2026-12-22T10:00:00Z'
const catalogues = {
  apt: {
    busy:false, error:null, packages:[
      {name:'fixture-apt', package:'fixture-apt', repository_name:'Debian', local:'1', candidate:'1',
        checked_at:date, actions:[], operations:[], links:[]},
    ], repositories:[
      {id:'debian', name:'Debian', uri:'https://example.org/debian', suite:'trixie',
        active:true, configurable:true, checked_at:date,
        keys:[{fingerprint:'1234567890ABCDEF1234567890ABCDEF12345678', expires:'2027-12-22'}],
        operations:[]},
    ],
  },
  github: {packages:[
    {repository:'fixture/app', name:'Fixture Github', url:'https://github.com/fixture/app', asset:'app',
      member:null, major:null, metadata_revision:1, local:{version:'1'}, remote:null, checked_at:date,
      operations:[], outdated:false, error:null},
  ]},
  flatpak: {engine:{state:'active',busy:false,operations:[],repositories:[
    {name:'flathub',url:'https://dl.flathub.org/repo',active:true,signed:true},
    {name:'example',url:'https://example.org/repo',active:true,signed:true},
  ]},packages:[
    {application:'org.example.App', origin:'flathub', name:'Fixture Flatpak', metadata_revision:1,
      local:{version:'1', commit:'fixture', ref:'app/example', origin:'flathub'}, remote:null,
      checked_at:date, error:null, actions:[], refresh_pending:false, operations:[]},
  ]},
}

for (const {engine} of routes) {
  const [installed] = catalogues[engine].packages
  catalogues[engine].packages.push({...installed, name:'Fixture absente', local:null,
    package:'fixture-absent', repository:'fixture/absent', url:'https://github.com/fixture/absent',
    application:'org.example.Absent'})
}
catalogues.apt.repositories.push(
  {...catalogues.apt.repositories[0], id:'mongodb', name:'MongoDB', suite:'trixie/mongodb-org/8.0',
    uri:'https://example.org/' + 'long-depot-path/'.repeat(40)},
  {...catalogues.apt.repositories[0], id:'nvidia', name:'NVIDIA Container Toolkit', suite:'/', active:false},
  {...catalogues.apt.repositories[0], id:'microsoft', name:'Microsoft Packages (.NET, PowerShell)',
    uri:'https://packages.microsoft.com/debian/13/prod', suite:'trixie'},
  {...catalogues.apt.repositories[0], id:'long-name',
    name:'Dépôt de composants et outils pour la gestion des applications et des mises à jour de sécurité',
    suite:'trixie-security'},
  {...catalogues.apt.repositories[0], id:'debian-updates', name:'debian Updates', suite:'trixie-updates'},
  {...catalogues.apt.repositories[0], id:'lemonldap', name:'LemonLDAP'},
  {...catalogues.apt.repositories[0], id:'wazuh', name:'Wazuh'},
  {...catalogues.apt.repositories[0], id:'crowdsec', name:'CrowdSec'},
)

async function measureCatalogues(routes, aptTabs, profiles, verifyStatus) {
  function check(condition, message) {
    if (!condition) throw new Error(message)
  }

  function checkPresence(table, window, label) {
    for (const [status, color] of [['Installé', null], ['Absent', 'rgb(255, 255, 255)']]) {
      const icon = table.querySelector('.package-status-icons [aria-label="' + status + '"]')
      check(icon?.title === status, label + ' / libellé ' + status)
      const computed = window.getComputedStyle(icon)
      const path = icon.querySelector('path')?.getAttribute('d')
      if (color) {
        check(path === 'M5 12h14' && computed.color === color &&
          computed.backgroundColor !== computed.color, label + ' / tiret blanc')
      } else {
        const [red, green, blue] = computed.color.match(/\d+/g).map(Number)
        check(path === 'm4 12 5 5L20 6' && green > red && green > blue, label + ' / coche verte')
      }
    }
  }

  const results = []
  for (const width of [390, 1440]) {
    const frame = document.createElement('iframe')
    frame.style.cssText = 'width:' + width + 'px;height:980px;border:0'
    document.body.append(frame)
    for (const profile of profiles) {
      for (const {engine, title, path, table, row} of routes) {
        const label = [width, profile, engine].join(' / ')
        const loaded = new Promise(done => frame.addEventListener('load', done, {once:true}))
        frame.src = path + '?profile=' + profile
        await loaded
        const page = frame.contentDocument
        let heading, menu, target, actions
        const deadline = performance.now() + 5000
        while (performance.now() < deadline) {
          heading = page.querySelector('.project-identity h1')
          menu = page.querySelector('nav[aria-label="Sources de paquets"]')
          const catalogue = page.querySelector('table[aria-label="' + table + '"]')
          target = engine === 'apt' ? page.querySelector(aptTabs) :
            engine === 'flatpak' && verifyStatus ? page.querySelector('[aria-label="Gestion Flatpak"]') :
              catalogue?.closest('.table-wrap')
          actions = page.querySelector('.section-heading .package-catalog-actions')
          if (heading?.textContent === title && menu && target &&
              catalogue?.querySelector('tbody')?.textContent.includes(row) &&
              Boolean(actions) === (profile !== 'default') &&
              page.documentElement.hasAttribute('data-custom-title-font') === (profile === 'custom')) break
          target = null
          await new Promise(done => setTimeout(done, 25))
        }
        check(target, label + ' / rendu incomplet')
        await page.fonts.ready
        await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
        check(frame.contentWindow.innerWidth === width, label + ' / largeur inattendue')
        if (verifyStatus) {
          checkPresence(page.querySelector('table[aria-label="' + table + '"]'), frame.contentWindow, label)
        }
        const style = frame.contentWindow.getComputedStyle(heading)
        const custom = profile === 'custom'
        check(style.fontSize === (custom ? '29px' : width === 390 ? '30px' : '36px') &&
          style.fontWeight === (custom ? '650' : '800') && style.marginBottom === (custom ? '7px' : '0px'),
        label + ' / style du titre ' + [style.fontSize, style.fontWeight, style.marginBottom])
        const rect = element => element.getBoundingClientRect()
        if (engine === 'flatpak' && verifyStatus && actions) {
          const toggle = actions.querySelector('[role="switch"]')
          const update = toggle?.previousElementSibling
          const refresh = update?.previousElementSibling
          check(refresh?.textContent.trim() === 'Actualiser' && update.textContent.trim() === 'Mettre à jour',
            label + ' / ordre Actualiser, Mettre à jour, 0/1')
          check(toggle === actions.lastElementChild && rect(toggle).left >= rect(update).right - 1 &&
            rect(toggle).top < rect(update).bottom, label + ' / 0/1 tout à droite de Mettre à jour')
        }
        const below = () => rect(target).top - rect(heading).bottom
        const result = {
          width, profile, engine, below:below(), above:rect(heading).top - rect(menu).bottom,
          actionsBelow:actions ? rect(actions).top >= rect(heading).bottom : null,
        }
        if (engine === 'apt') {
          const tabs = [...target.querySelectorAll('[role=tab]')]
          const panel = page.querySelector('#apt-panel')
          const checkTab = (index, tableLabel) => {
            check(page.activeElement === tabs[index] && tabs[index].getAttribute('aria-selected') === 'true' &&
              tabs[1-index].getAttribute('aria-selected') === 'false' &&
              panel?.getAttribute('aria-labelledby') === tabs[index].id &&
              panel.querySelector('table')?.getAttribute('aria-label') === tableLabel,
            label + ' / onglet APT ' + tableLabel)
            if (index === 0 || !actions || !verifyStatus) {
              check(Math.abs(below() - result.below) <= 0.1, label + ' / écart modifié au clavier')
            }
          }
          const toolbarButton = text => [...(actions?.querySelectorAll('button') ?? [])]
            .find(button => button.textContent.trim() === text)
          const addPackage = () => toolbarButton('Ajouter un paquet APT')
          const addRepository = () => toolbarButton('Ajouter un dépôt')
          tabs[0].focus()
          checkTab(0, table)
          if (verifyStatus) {
            const add = addPackage()
            check(Boolean(add) === Boolean(actions) && !addRepository() && !panel.querySelector('form'),
              label + ' / actions de l’onglet Paquets')
            if (add) {
              const refresh = add.nextElementSibling
              check(refresh?.textContent.trim() === 'Actualiser' && rect(add).right <= rect(refresh).left + 1 &&
                rect(add).top < rect(refresh).bottom, label + ' / Ajouter un paquet à gauche d’Actualiser')
              add.click()
              await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
              const dialog = page.querySelector('dialog[open][aria-label="Ajouter un paquet APT"]')
              const fields = [...(dialog?.querySelectorAll('form label') ?? [])].map(field => field.textContent.trim())
              check(fields.join('|') === 'Nom de l’application|Nom exact du paquet APT|Paquets APT liés (séparés par des virgules)',
                label + ' / champs d’ajout du paquet')
              const close = [...dialog.querySelectorAll('button')].find(button => button.textContent === 'Annuler')
              close.click()
              await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
              check(!page.querySelector('dialog[open]'), label + ' / annulation de l’ajout du paquet')
            }
          }
          for (const [from, to, key, tableLabel] of [
            [0, 1, 'ArrowRight', 'Dépôts APT'],
            [1, 0, 'ArrowLeft', table],
          ]) {
            tabs[from].dispatchEvent(new frame.contentWindow.KeyboardEvent('keydown', {
              key, bubbles:true, cancelable:true,
            }))
            await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
            checkTab(to, tableLabel)
            if (verifyStatus && to === 1) {
              const add = addRepository()
              check(!addPackage() && !panel.querySelector('[aria-label="Ajouter un dépôt"]') &&
                Boolean(add) === Boolean(actions), label + ' / commandes de l’onglet Dépôts')
              if (add) {
                const refresh = add.nextElementSibling
                check(refresh?.textContent.trim() === 'Actualiser' && rect(add).right <= rect(refresh).left + 1 &&
                  rect(add).top < rect(refresh).bottom, label + ' / Ajouter un dépôt à gauche d’Actualiser')
                add.click()
                await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
                const dialog = page.querySelector('dialog[open][aria-label="Ajouter un dépôt"]')
                const fields = [...(dialog?.querySelectorAll('form label') ?? [])].map(field => field.textContent.trim())
                check(fields.includes('URL du dépôt') && fields.includes('URL de la clé GPG'),
                  label + ' / dialogue existant d’ajout de dépôt')
                const close = [...dialog.querySelectorAll('button')].find(button => button.textContent === 'Fermer')
                close.click()
                await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
                check(!dialog.isConnected, label + ' / fermeture sans soumission')
              }
              const repositories = panel.querySelector('table')
              const headers = [...repositories.querySelectorAll('th')].map(cell => cell.textContent)
              check(headers.join('|') === 'Logo|Nom du dépôt|URL du dépôt|Suite|Clé GPG|État|Horodatage|Actions',
                label + ' / ordre des colonnes')
              const allRows = [...repositories.querySelectorAll('tbody tr')]
              const logos = allRows.slice(0, 6).map(row => row.cells[0].querySelector('svg'))
              check(logos.map(logo => logo?.querySelector('title')?.textContent).join('|') ===
                'Debian|MongoDB|NVIDIA|Microsoft|Dépôt APT|Debian', label + ' / marques et pictogramme générique')
              check(logos.every(logo => logo.getAttribute('aria-hidden') === 'true' &&
                logo.getBoundingClientRect().width > 0 && logo.getBoundingClientRect().height > 0),
              label + ' / logos visibles et décoratifs')
              check(logos[0].querySelector('path').getAttribute('d') === logos[5].querySelector('path').getAttribute('d'),
                label + ' / même logo pour les variantes Debian')
              const officialLogos = allRows.slice(6, 9).map(row => row.cells[0].querySelector('img'))
              check(officialLogos.map(logo => logo?.title).join('|') === 'LemonLDAP::NG|Wazuh|CrowdSec',
                label + ' / marques officielles')
              await Promise.all(officialLogos.map(logo => logo.decode()))
              check(new Set(officialLogos.map(logo => logo.src)).size === 3 && officialLogos.every(logo =>
                logo.getAttribute('alt') === '' && logo.src.startsWith('data:image/png;base64,') &&
                logo.naturalWidth > 0 && logo.getBoundingClientRect().width > 0 &&
                logo.getBoundingClientRect().height > 0),
              label + ' / trois images locales distinctes et visibles')
              const rows = allRows.slice(0, 5)
              const suites = rows.map(row => row.querySelector('.apt-repository-suite').textContent)
              check(suites.join('|') === 'trixie|8.0|-|trixie|trixie-security', label + ' / suites ' + suites.join('|'))
              check(rows.every(row => row.querySelector('.apt-repository-name').children.length === 1), label + ' / nom seul')
              const rects = element => {
                const range = page.createRange()
                range.selectNodeContents(element)
                return [...range.getClientRects()]
              }
              const lineCount = element => new Set(rects(element).map(rectangle => Math.round(rectangle.top))).size
              const nameButtons = rows.map(row => row.querySelector('.apt-repository-name button'))
              check(nameButtons[2].textContent === 'NVIDIA Container Toolkit' && lineCount(nameButtons[2]) === 1,
                label + ' / nom NVIDIA sur une ligne')
              check(nameButtons[3].textContent === 'Microsoft Packages (.NET, PowerShell)' &&
                (page.documentElement.hasAttribute('data-compact-tables') || lineCount(nameButtons[3]) === 1),
              label + ' / nom Microsoft sur une ligne en mode tableau')
              check(nameButtons[4].textContent.endsWith('des mises à jour de sécurité') && lineCount(nameButtons[4]) > 1,
                label + ' / retour à la ligne du nom long')
              check(nameButtons.every(button => button.scrollWidth <= button.clientWidth),
                label + ' / noms complets')
              check(rows.every(row => lineCount(row.querySelector('.apt-repository-suite span')) === 1),
                label + ' / suites sur une seule ligne')
              if (width === 1440) {
                const nameColumn = rows[0].querySelector('.apt-repository-name')
                const nameWidth = rect(nameColumn).width
                const suiteColumn = rows[0].querySelector('.apt-repository-suite')
                const suiteWidth = rect(suiteColumn).width
                const maxSuiteWidth = Math.max(...rows.map(row => {
                  const cell = row.querySelector('.apt-repository-suite')
                  const style = frame.contentWindow.getComputedStyle(cell)
                  return rects(cell.querySelector('span'))[0].width +
                    parseFloat(style.paddingLeft) + parseFloat(style.paddingRight)
                }))
                check(Math.abs(suiteWidth - maxSuiteWidth) <= 2,
                  label + ' / largeur de Suite ' + [suiteWidth, maxSuiteWidth].join(' / '))
                frame.style.width = '1360px'
                await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
                check(Math.abs(rect(nameColumn).width - nameWidth) <= 0.2 &&
                  Math.abs(rect(suiteColumn).width - suiteWidth) <= 0.2,
                  label + ' / largeur stable des colonnes à 1 360 px')
                frame.style.width = width + 'px'
                await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
              }
              if (width === 1440 && profile === 'default') {
                for (const button of nameButtons.slice(2)) {
                  button.click()
                  const dialogDeadline = performance.now() + 1000
                  let dialog = page.querySelector('dialog[open]')
                  while (!dialog && performance.now() < dialogDeadline) {
                    await new Promise(done => setTimeout(done, 20))
                    dialog = page.querySelector('dialog[open]')
                  }
                  check(dialog?.getAttribute('aria-label') === button.textContent, label + ' / fiche du dépôt')
                  dialog.querySelector('button.secondary-button').click()
                  await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
                  check(!page.querySelector('dialog[open]'), label + ' / fermeture de la fiche')
                }
              }
              const url = rows[1].querySelector('.apt-repository-url span')
              check(url.title === url.textContent && url.clientWidth > 0 && url.scrollWidth > url.clientWidth &&
                frame.contentWindow.getComputedStyle(url).textOverflow === 'ellipsis', label + ' / URL longue')
              const key = rows[0].querySelector('.apt-repository-key')
              const fingerprint = key.querySelector('span')
              const expiration = key.querySelector('small')
              check(fingerprint?.textContent === '1234567890ABCDEF1234567890ABCDEF12345678' &&
                expiration?.textContent?.startsWith('Valide jusqu’au '), label + ' / contenu Clé GPG')
              for (const line of [fingerprint, expiration]) {
                check(line.clientWidth > 0 && line.scrollWidth <= line.clientWidth &&
                  frame.contentWindow.getComputedStyle(line).textOverflow !== 'ellipsis',
                label + ' / Clé GPG entière')
              }
              checkPresence(repositories, frame.contentWindow, label + ' / dépôts')
            }
          }
        }
        if (engine === 'flatpak' && verifyStatus) {
          page.getElementById('flatpak-tab-repositories').click()
          await new Promise(resolve => setTimeout(resolve, 50))
          const deposits = page.querySelector('[aria-label="Dépôts Flatpak"]')
          check(deposits?.textContent.includes('Flathub') && deposits?.textContent.includes('example'), label + ' / dépôts système')
        }
        results.push(result)
      }
    }
    frame.remove()
  }
  if (verifyStatus) {
    const frame = document.createElement('iframe')
    document.body.append(frame)
    async function visit(path) {
      const loaded = new Promise(done => frame.addEventListener('load', done, {once:true}))
      frame.src = path + '?profile=lifecycle'
      await loaded
      return frame.contentDocument
    }
    async function until(description, lookup) {
      const deadline = performance.now() + 9000
      while (performance.now() < deadline) {
        const value = lookup()
        if (value) return value
        await new Promise(done => setTimeout(done, 40))
      }
      throw new Error(description)
    }
    const path = '/devops/flatpak/packages/flatpak'
    const selector = '.package-catalog-actions [role="switch"]:not([disabled])'
    const catalogue = await visit(path)
    const toggle = await until('Interrupteur du catalogue Flatpak absent', () => catalogue.querySelector(selector))
    check(toggle.getAttribute('aria-checked') === 'true', 'Flatpak actif sur l’hôte')
    const confirmation = (page, label) => until('Overview indisponible', () =>
      [...page.querySelectorAll('dialog[open] button:not([disabled])')].find(button => button.textContent === label))
    toggle.click()
    const cancel = await confirmation(catalogue, 'Annuler')
    cancel.click()
    await until('Overview encore ouvert après annulation', () => !catalogue.querySelector('dialog[open]'))
    check(toggle.getAttribute('aria-checked') === 'true', 'Annulation sans bascule')
    toggle.click()
    const disable = await confirmation(catalogue, 'Confirmer')
    check(disable.closest('dialog').textContent.includes('dépôts sont conservés'), 'Overview des données conservées')
    disable.click()
    check(toggle.getAttribute('aria-checked') === 'true', 'Pas de bascule avant observation')
    await until('Flatpak désactivé après observation', () => toggle.getAttribute('aria-checked') === 'false')
    check(toggle.previousElementSibling.disabled && toggle.previousElementSibling.previousElementSibling.disabled,
      'Actualiser et Mettre à jour désactivés à 0')
    const table = catalogue.querySelector('table[aria-label="Paquets Flatpak"]')
    check(table?.textContent.includes('Fixture Flatpak'), 'Catalogue toujours consultable')
    check(!table.querySelector('[aria-label="Éditer"], [aria-label="Actualiser"]'), 'Catalogue en lecture seule')
    check(!catalogue.querySelector('form[aria-label="Ajouter un paquet Flatpak"]'), 'Ajout protégé moteur absent')
    const home = await visit('/devops/system/packages')
    const homeSelector = '#devops-system-flatpak + .catalog-provider-actions [role="switch"]:not([disabled])'
    const homeToggle = await until('Interrupteur du bloc Flatpak absent', () => home.querySelector(homeSelector))
    check(homeToggle.getAttribute('aria-checked') === 'false', 'Le bloc Paquets reflète le même état 0')
    const reopened = await visit(path)
    const enableToggle = await until('Réactivation depuis le catalogue indisponible', () => reopened.querySelector(selector))
    enableToggle.click()
    const enable = await confirmation(reopened, 'Confirmer')
    check(enable.closest('dialog').textContent.includes('Flathub au niveau système'), 'Même Overview d’activation')
    enable.click()
    await until('Flatpak activé après observation', () => enableToggle.getAttribute('aria-checked') === 'true')
    check(!enableToggle.previousElementSibling.disabled && !enableToggle.previousElementSibling.previousElementSibling.disabled,
      'Actions du catalogue disponibles à 1')
    frame.remove()
  }
  return results
}

async function checkBrowser(dist, binary, options, verifyStatus) {
  const index = await readFile(join(dist, 'index.html'))
  const profile = await mkdtemp(join(tmpdir(), 'cab-catalogues-profile-'))
  let finish
  let engineState = 'active'
  const report = new Promise(done => { finish = done })
  const server = createServer(async (req, res) => {
    const respond = (mime, body) => res.writeHead(200, {
      'content-type':mime, 'cache-control':'no-store',
    }).end(body)
    const json = body => respond('application/json', JSON.stringify(body))
    try {
      const url = new URL(req.url, 'http://127.0.0.1')
      const browserProfile = new URL(req.headers.referer ?? 'http://127.0.0.1').searchParams.get('profile')
      const admin = ['admin', 'custom', 'lifecycle'].includes(browserProfile)
      const path = url.pathname
      if (path === '/verification' && req.method === 'GET') {
        respond('text/html', '<!doctype html><meta charset="utf-8"><script defer src="/verification.js"></script>')
      } else if (path === '/verification.js' && req.method === 'GET') {
        respond('text/javascript',
          '(' + measureCatalogues.toString() + ')(' + [routes, aptTabs, profiles, verifyStatus].map(value => JSON.stringify(value)).join(',') +
          ').then(results => ({results}), error => ({error:error.message})).then(value => fetch("/result", {method:"POST",body:JSON.stringify(value)}))')
      } else if (path === '/result' && req.method === 'POST') {
        let body = ''
        for await (const chunk of req) body += chunk
        finish(JSON.parse(body))
        res.writeHead(204).end()
      } else if (path === '/api/v1/health' && req.method === 'GET') {
        json({state:'READY', initialized:true, csrf_token:'fixture'})
      } else if (path === '/api/v1/interface/preferences' && req.method === 'GET') {
        json({font_scale:100, component_style:browserProfile === 'custom' ?
          {titles:{font:29, weight:650, below:7}} : {}})
      } else if (path === '/api/v1/devops/package-updates' && req.method === 'GET') {
        json({admin, counts:{apt:1, github:1, flatpak:1}, refresh:{
          apt:{state:'idle'}, github:{state:'idle'}, flatpak:{state:'idle'},
        }})
      } else if (path === '/api/v1/projects' && req.method === 'GET') {
        json({projects:[]})
      } else if (req.method === 'GET' && /^\/api\/v1\/devops\/(apt|github|flatpak)-packages$/.test(path)) {
        const engine = path.split('/').at(-1).split('-')[0]
        const catalogue = catalogues[engine]
        const lifecycle = engine === 'flatpak' && browserProfile === 'lifecycle'
        const state = lifecycle ? {engine:{...catalogue.engine,state:engineState}} : {}
        json({...catalogue, ...state, admin, writable:admin && (!lifecycle || engineState === 'active')})
      } else if (path === '/api/v1/devops/flatpak-engine/plan' && req.method === 'POST') {
        json({digest:'fixture',plan:{changes:[{action:'Remv',package:'flatpak',version:null}],
          integrations:[],applications:['org.example.App']}})
      } else if (path === '/api/v1/devops/flatpak-engine/operations' && req.method === 'POST') {
        let body = ''
        for await (const chunk of req) body += chunk
        const plan = JSON.parse(body)
        assert.equal(plan.action, engineState === 'active' ? 'uninstall' : 'install')
        assert.equal(plan.confirmed, true)
        setTimeout(() => { engineState = plan.action === 'install' ? 'active' : 'absent' }, 300)
        json({id:plan.request_id,action:plan.action,state:'pending',error:null})
      } else if (req.method === 'GET' && /^\/api\/v1\/devops\/apt-repositories\/[^/]+\/packages$/.test(path)) {
        json({items:[], page:1, total:0})
      } else if (req.method === 'GET' && /^\/assets\/[\w.-]+\.(js|css)$/.test(path)) {
        respond(path.endsWith('.css') ? 'text/css' : 'text/javascript', await readFile(join(dist, path)))
      } else if (req.method === 'GET' && (path === '/devops/system/packages' || routes.some(route => route.path === path))) {
        respond('text/html', index)
      } else {
        res.writeHead(404).end()
      }
    } catch (error) {
      res.writeHead(500).end()
      finish({error:error.message})
    }
  })
  let browser, timeout
  try {
    server.listen(0, '127.0.0.1')
    await once(server, 'listening')
    browser = spawn(binary, [...options(profile), 'http://127.0.0.1:' + server.address().port + '/verification'], {
      stdio:'ignore',
    })
    const outcome = await Promise.race([
      report,
      once(browser, 'exit').then(([code, signal]) => ({error:'Navigateur arrêté ' + (signal ?? code)})),
      new Promise(done => { timeout = setTimeout(() => done({error:'Délai de recette dépassé'}), 45000) }),
    ])
    assert.ok(outcome.results, binary + ' / ' + outcome.error)
    assert.equal(outcome.results.length, routes.length * profiles.length * 2)
    return outcome.results
  } finally {
    clearTimeout(timeout)
    if (browser?.pid && browser.exitCode === null && browser.signalCode === null) {
      const exited = once(browser, 'exit')
      browser.kill()
      await exited
    }
    server.closeAllConnections()
    await new Promise(done => server.close(done))
    await rm(profile, {recursive:true, force:true, maxRetries:10, retryDelay:100})
  }
}

function near(value, expected, label) {
  assert.ok(Math.abs(value - expected) <= 0.1, label + ' / ' + value + ' px, attendu ' + expected + ' px')
}

function verifyResults(results, baseline, name) {
  const bases = new Map((baseline ?? []).map(row => [resultKey(row), row]))
  const apt = new Map(results.filter(row => row.engine === 'apt').map(row => [groupKey(row), row]))
  for (const row of results) {
    const label = name + ' / ' + resultKey(row)
    near(row.below, apt.get(groupKey(row)).below, label + ' / parité sous le titre')
    if (row.profile === 'default') near(row.below, 0, label + ' / écart sous le titre')
    else assert.equal(row.actionsBelow, row.width === 390, label + ' / placement des actions')
    if (baseline) {
      const parent = bases.get(resultKey(row))
      assert.ok(parent, label + ' / mesure du parent absente')
      near(row.below, parent.below, label + ' / stabilité sous le titre')
      near(row.above - parent.above, -6, label + ' / delta menu → titre')
    }
  }
}

const groupKey = row => [row.width, row.profile].join(' / ')
const resultKey = row => groupKey(row) + ' / ' + row.engine
const browsers = [
  ['/usr/bin/chromium', profile => ['--headless', '--no-sandbox', '--disable-gpu',
    '--disable-background-networking', '--no-first-run', '--user-data-dir=' + profile]],
  ['/usr/bin/firefox', profile => ['--headless', '--no-remote', '--profile', profile]],
]
const [candidate, parent, ...extra] = process.argv.slice(2)
assert.ok(candidate && !extra.length,
  'Usage : node devops-package-catalogues.browser.mjs <build candidat> [build parent]')
for (const [binary, options] of browsers) {
  const previous = parent ? await checkBrowser(resolve(parent), binary, options, false) : null
  const current = await checkBrowser(resolve(candidate), binary, options, true)
  verifyResults(current, previous, binary)
  console.log(binary, JSON.stringify({candidate:current, parent:previous}))
}
