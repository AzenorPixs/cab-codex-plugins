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
  const cases = [
    ['/projects/cab', '.project-forges-page > .section-heading', 'CAB'],
    ['/administration/agents', '.agent-title:has(h1)', 'Agents'],
  ]
  const results = []
  async function wait(read, label) {
    const deadline = performance.now() + 5000
    while (performance.now() < deadline) {
      const result = read()
      if (result !== null) return result
      await new Promise(done => setTimeout(done, 25))
    }
    throw new Error(label)
  }

  for (const [path, selector, title] of cases) {
    const frame = document.createElement('iframe')
    frame.style.cssText = 'height:980px;width:1366px;border:0'
    document.body.append(frame)
    async function open(query) {
      const loaded = new Promise(done => frame.addEventListener('load', done, {once:true}))
      frame.src = path + query
      await loaded
      return wait(() => {
        const heading = frame.contentDocument.querySelector(selector)
        return heading?.querySelector('h1')?.textContent === title ? heading : null
      }, path + ' / titre absent')
    }

    const inherited = await open('?profile=default')
    const margin = heading => heading.ownerDocument.defaultView.getComputedStyle(heading).marginTop
    const reference = margin(inherited)
    results.push({path, mode:'default', width:1366, margin:reference})
    frame.style.width = '390px'
    const heading = await open('?profile=custom')
    const root = heading.ownerDocument.documentElement
    const property = '--ui-titles-page-gap'
    for (const [width, pixels] of [[390,0], [579,12], [768,24]]) {
      frame.style.width = width + 'px'
      await wait(() => {
        const value = root.style.getPropertyValue(property)
        if (frame.contentWindow.innerWidth !== width || value !== pixels + 'px' ||
            !root.hasAttribute('data-custom-page-title-gap') || margin(heading) !== pixels + 'px') return null
        return value
      }, path + ' / ' + width + ' / attendu ' + pixels + 'px')
      results.push({path, mode:'custom', width, margin:margin(heading)})
    }
    frame.style.width = '1366px'
    await wait(() => !root.hasAttribute('data-custom-page-title-gap') &&
      root.style.getPropertyValue(property) === '' && margin(heading) === reference ? true : null,
    path + ' / retour au style hérité absent')
    results.push({path, mode:'reset', width:1366, margin:margin(heading)})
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
    } else if (path === '/api/v1/interface/preferences') {
      json(req.headers.referer?.includes('profile=custom') ? {
        profile_styles:{mobile:{titles:{page_gap:0}}, tablet:{titles:{page_gap:24}}},
      } : {})
    } else if (path === '/api/v1/administration/configuration') {
      json({revision:1})
    } else if (path === '/api/v1/administration/agent-status' || path === '/api/v1/administration/agents') {
      json({agents:[]})
    } else if (path === '/api/v1/health') {
      json({state: 'READY', initialized: true, version: '4.28.8', csrf_token: 'fixture'})
    } else if (path === '/api/v1/projects') {
      json({projects: [project]})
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
    assert.equal(outcome.results.length, 10)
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

await checkBrowser('/usr/bin/chromium', profile => ['--headless', '--no-sandbox', '--disable-gpu', '--disable-background-networking', '--no-first-run', '--user-data-dir=' + profile])
await checkBrowser('/usr/bin/firefox', profile => ['--headless', '--no-remote', '--profile', profile])
