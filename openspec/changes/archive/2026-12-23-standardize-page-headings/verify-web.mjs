import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {mkdtemp, readFile, rm} from 'node:fs/promises'
import {createServer} from 'node:http'
import {tmpdir} from 'node:os'
import {join, resolve} from 'node:path'

const dist = resolve(process.argv[2])
const index = await readFile(join(dist, 'index.html'), 'utf8')
const project = {
  id: 'cab-fixture', identifier: 'cab', name: 'CAB', root: '/projects/cab',
  creation_state: 'READY', public_metadata: {
    revision: 1, state: 'ready', values: {PROJECT_NAME: 'CAB', PROJECT_VERSION: '4.28.8'},
  },
}

async function verify() {
  function check(condition, message) {
    if (!condition) throw new Error(message)
  }

  async function load(frame, path, selector) {
    frame.src = path
    await new Promise(resolve => frame.addEventListener('load', resolve, {once: true}))
    for (let attempt = 0; attempt < 160; attempt++) {
      const current = frame.contentDocument
      if (current.querySelector(selector)) return current
      await new Promise(resolve => setTimeout(resolve, 25))
    }
    throw new Error(path + ' ne contient pas ' + selector)
  }

  const style = element => element.ownerDocument.defaultView.getComputedStyle(element)
  const typography = element => {
    const css = style(element)
    return [css.fontFamily, css.fontSize, css.fontWeight, css.letterSpacing]
  }

  const results = []
  for (const width of [1440, 390]) {
    const frame = document.createElement('iframe')
    frame.style.width = width + 'px'
    frame.style.height = '800px'
    document.body.append(frame)
    const cases = [
      ['/devops/system', '.project-identity h1', 'Système', true],
      ['/projects/cab', '.project-identity h1', 'CAB', true],
      ['/projects/cab/factory', '.project-page-title', 'Fabrique', true],
      ['/projects/cab/sessions', '.project-page-title', 'Sessions', true],
      ['/projects/cab/templates', '.project-page-title', 'Modèles', true],
      ['/actions/prompts', 'main h1', 'Prompts', true],
      ['/administration/git', 'main h1', 'Git', false],
    ]
    let reference, tableTypography
    for (const [path, selector, title, menuExpected] of cases) {
      const page = await load(frame, path, selector)
      const heading = page.querySelector(selector)
      check(heading.textContent === title, path + ' titre inattendu : ' + heading.textContent)
      const actual = typography(heading)
      reference ??= actual
      check(JSON.stringify(actual) === JSON.stringify(reference), path + ' style différent : ' + actual)
      check(actual[1] === (width === 390 ? '30px' : '36px') && actual[2] === '800',
        path + ' taille ou graisse incorrecte : ' + actual)
      let gap
      if (menuExpected) {
        const nav = page.querySelector('.project-content > nav.project-tabs')
        check(nav, path + ' navigation absente')
        const measure = () => heading.getBoundingClientRect().top - nav.getBoundingClientRect().bottom
        gap = measure()
        nav.style.marginBottom = '30px'
        const before = measure()
        nav.style.removeProperty('margin-bottom')
        check(Math.abs(before - gap - 6) < 0.1 && gap >= 0,
          path + ' écart avant/après inattendu : ' + before + '/' + gap)
      }
      if (title === 'Sessions') {
        const label = page.querySelector('.table-tabs + div .eyebrow')
        check(label?.textContent === 'SESSIONS NON ARCHIVÉES', path + ' libellé Sessions absent')
        tableTypography = typography(label)
      }
      if (title === 'Modèles') {
        const label = page.querySelector('h2.eyebrow')
        const table = page.querySelector('table[aria-label="Catalogue des modèles du projet"]')
        check(label?.textContent === 'Modèles du projet' && table &&
          label.compareDocumentPosition(table) & Node.DOCUMENT_POSITION_FOLLOWING, path + ' titre de tableau absent')
        check(page.querySelector('.project-identity h1')?.textContent === 'CAB' &&
          page.querySelector('.project-release-version')?.textContent === '4.28.8', path + ' identité absente')
        check(JSON.stringify(typography(label)) === JSON.stringify(tableTypography), path + ' style de tableau différent')
      }
      const root = page.documentElement
      root.toggleAttribute('data-custom-title-font', true)
      root.toggleAttribute('data-custom-title-weight', true)
      root.style.setProperty('--ui-titles-font', '29px')
      root.style.setProperty('--ui-titles-weight', '650')
      check(style(heading).fontSize === '29px' && style(heading).fontWeight === '650',
        path + ' réglage explicite ignoré')
      results.push({path, width, fontSize:actual[1], fontWeight:actual[2], gap})
    }
    frame.remove()
  }
  return results
}

async function checkBrowser(binary, options) {
  const profile = await mkdtemp(join(tmpdir(), 'cab-headings-profile-'))
  let finish
  const report = new Promise(resolveReport => { finish = resolveReport })
  const server = createServer(async (req, res) => {
    const path = new URL(req.url, 'http://127.0.0.1').pathname
    const json = body => res.writeHead(200, {'content-type': 'application/json'}).end(JSON.stringify(body))
    if (path === '/verify') {
      res.writeHead(200, {'content-type': 'text/html'}).end(
        '<!doctype html><meta charset="utf-8"><script defer src="/verify.js"></script>')
    } else if (path === '/verify.js') {
      res.writeHead(200, {'content-type': 'text/javascript'}).end(
        `(${verify.toString()})().then(results => ({results}), error => ({error: error.message})).then(value =>
          fetch('/result', {method: 'POST', body: JSON.stringify(value)}))`)
    } else if (path === '/result') {
      let body = ''
      for await (const chunk of req) body += chunk
      res.end()
      finish(JSON.parse(body))
    } else if (path === '/api/v1/health') {
      json({state: 'READY', initialized: true, version: '4.28.8', csrf_token: 'fixture'})
    } else if (path === '/api/v1/projects') {
      json({projects: [project]})
    } else if (path === '/api/v1/projects/cab-fixture/templates') {
      json({models: {}})
    } else if (path.startsWith('/api/')) {
      res.writeHead(404).end()
    } else if (path.startsWith('/assets/') && !path.includes('..')) {
      try {
        res.writeHead(200, {'content-type': path.endsWith('.css') ? 'text/css' : 'text/javascript'})
          .end(await readFile(join(dist, path)))
      } catch {
        res.end()
      }
    } else {
      res.writeHead(200, {'content-type': 'text/html'}).end(index)
    }
  })
  let browser, timeout
  try {
    server.listen(0, '127.0.0.1')
    await once(server, 'listening')
    browser = spawn(binary, [...options(profile), `http://127.0.0.1:${server.address().port}/verify`], {stdio: 'ignore'})
    const outcome = await Promise.race([
      report,
      once(browser, 'exit').then(([code]) => ({error: 'Sortie du navigateur : ' + code})),
      new Promise(resolveTimeout => { timeout = setTimeout(() => resolveTimeout({error: 'Délai de recette dépassé'}), 45000) }),
    ])
    assert.ok(outcome.results, binary + ' : ' + outcome.error)
    assert.equal(outcome.results.length, 14)
    console.log(binary, JSON.stringify(outcome.results))
  } finally {
    clearTimeout(timeout)
    if (browser && browser.exitCode === null && browser.signalCode === null) {
      browser.kill()
      await once(browser, 'exit')
    }
    server.closeAllConnections()
    await new Promise(resolveClose => server.close(resolveClose))
    await rm(profile, {recursive: true, force: true, maxRetries: 10, retryDelay: 100})
  }
}

await checkBrowser('/usr/bin/chromium', profile => ['--headless', '--no-sandbox', '--disable-gpu', '--user-data-dir=' + profile])
await checkBrowser('/usr/bin/firefox', profile => ['--headless', '--no-remote', '--profile', profile])
