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
        active:true, configurable:true, checked_at:date, keys:[], operations:[]},
    ],
  },
  github: {packages:[
    {repository:'fixture/app', name:'Fixture Github', url:'https://github.com/fixture/app', asset:'app',
      member:null, major:null, metadata_revision:1, local:{version:'1'}, remote:null, checked_at:date,
      operations:[], outdated:false, error:null},
  ]},
  flatpak: {packages:[
    {application:'org.example.App', name:'Fixture Flatpak', metadata_revision:1,
      local:{version:'1', commit:'fixture', ref:'app/example', origin:'flathub'}, remote:null,
      checked_at:date, error:null, actions:[], refresh_pending:false, operations:[]},
  ]},
}

async function measureCatalogues(routes, aptTabs, profiles) {
  function check(condition, message) {
    if (!condition) throw new Error(message)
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
          target = engine === 'apt' ? page.querySelector(aptTabs) : catalogue?.closest('.table-wrap')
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
        const style = frame.contentWindow.getComputedStyle(heading)
        const custom = profile === 'custom'
        check(style.fontSize === (custom ? '29px' : width === 390 ? '30px' : '36px') &&
          style.fontWeight === (custom ? '650' : '800') && style.marginBottom === (custom ? '7px' : '0px'),
        label + ' / style du titre ' + [style.fontSize, style.fontWeight, style.marginBottom])
        const rect = element => element.getBoundingClientRect()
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
            check(Math.abs(below() - result.below) <= 0.1, label + ' / écart modifié au clavier')
          }
          tabs[0].focus()
          checkTab(0, table)
          for (const [from, to, key, tableLabel] of [
            [0, 1, 'ArrowRight', 'Dépôts APT'],
            [1, 0, 'ArrowLeft', table],
          ]) {
            tabs[from].dispatchEvent(new frame.contentWindow.KeyboardEvent('keydown', {
              key, bubbles:true, cancelable:true,
            }))
            await new Promise(done => frame.contentWindow.requestAnimationFrame(done))
            checkTab(to, tableLabel)
          }
        }
        results.push(result)
      }
    }
    frame.remove()
  }
  return results
}

async function checkBrowser(dist, binary, options) {
  const index = await readFile(join(dist, 'index.html'))
  const profile = await mkdtemp(join(tmpdir(), 'cab-catalogues-profile-'))
  let finish
  const report = new Promise(done => { finish = done })
  const server = createServer(async (req, res) => {
    const respond = (mime, body) => res.writeHead(200, {
      'content-type':mime, 'cache-control':'no-store',
    }).end(body)
    const json = body => respond('application/json', JSON.stringify(body))
    try {
      const url = new URL(req.url, 'http://127.0.0.1')
      const browserProfile = new URL(req.headers.referer ?? 'http://127.0.0.1').searchParams.get('profile')
      const admin = browserProfile === 'admin' || browserProfile === 'custom'
      const path = url.pathname
      if (path === '/verification' && req.method === 'GET') {
        respond('text/html', '<!doctype html><meta charset="utf-8"><script defer src="/verification.js"></script>')
      } else if (path === '/verification.js' && req.method === 'GET') {
        respond('text/javascript',
          '(' + measureCatalogues.toString() + ')(' + [routes, aptTabs, profiles].map(value => JSON.stringify(value)).join(',') +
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
        json({...catalogues[engine], admin})
      } else if (req.method === 'GET' && /^\/assets\/[\w.-]+\.(js|css)$/.test(path)) {
        respond(path.endsWith('.css') ? 'text/css' : 'text/javascript', await readFile(join(dist, path)))
      } else if (req.method === 'GET' && routes.some(route => route.path === path)) {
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
  const previous = parent ? await checkBrowser(resolve(parent), binary, options) : null
  const current = await checkBrowser(resolve(candidate), binary, options)
  verifyResults(current, previous, binary)
  console.log(binary, JSON.stringify({candidate:current, parent:previous}))
}
