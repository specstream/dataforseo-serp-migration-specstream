// node --test node/test.mjs  (Node 18+). A local stand-in for the route, so it runs offline and spends nothing.
import { test, before, after } from 'node:test'
import assert from 'node:assert/strict'
import http from 'node:http'
import { readFileSync } from 'node:fs'

const fixture = (name) => readFileSync(new URL(`../tests/fixtures/${name}.json`, import.meta.url), 'utf8')
const seen = []
const server = http.createServer((req, res) => {
  let raw = ''
  req.on('data', (c) => (raw += c))
  req.on('end', () => {
    const auth = req.headers.authorization ?? ''
    const password = auth.startsWith('Basic ') ? Buffer.from(auth.slice(6), 'base64').toString().split(':').slice(1).join(':') : ''
    const tasks = raw.trim() ? JSON.parse(raw) : null
    seen.push({ path: req.url, tasks, password })
    res.setHeader('Content-Type', 'application/json')
    if (!password) {
      res.statusCode = 401
      return res.end(fixture('unauthorized'))
    }
    const keyword = tasks?.[0]?.keyword ?? ''
    res.end(fixture(!keyword ? 'task_error' : keyword === 'nothing at all' ? 'empty' : 'ok'))
  })
})
let mod
before(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r))
  process.env.DATAFORSEO_HOST = `http://127.0.0.1:${server.address().port}`
  mod = await import('./dataforseoSerp.mjs')
})
after(() => server.close())

test('same path, task array and Basic auth password', async () => {
  await mod.live('best crm', { depth: 20, form: 'advanced', key: 'test-key' })
  assert.deepEqual(seen.at(-1), { path: '/v3/serp/google/organic/live/advanced', tasks: [{ keyword: 'best crm', location_code: 2840, language_code: 'en', depth: 20 }], password: 'test-key' })
})

test('organic items with empty fields, and no items', async () => {
  const items = mod.organic(await mod.live('best crm', { key: 'k' }))
  assert.equal(items[1].title, '')
  assert.deepEqual(mod.organic(await mod.live('nothing at all', { key: 'k' })), [])
})

test('a task error inside HTTP 200, and 401 with tasks null', async () => {
  await assert.rejects(mod.live('', { key: 'k' }), (e) => e.http === 200 && e.code === 40501)
  await assert.rejects(mod.live('q', { key: '' }), (e) => e.http === 401 && e.code === 40100)
})
