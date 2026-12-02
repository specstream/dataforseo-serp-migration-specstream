// DataForSEO's live Google SERP, answered by SpecStream. Node 18+, no dependencies.
// The one line that moves: HOST. The key is the Basic auth password, with any login.
//
//   SPECSTREAM_API_KEY=your_key node node/dataforseoSerp.mjs "best crm for dental clinics"

export const HOST = process.env.DATAFORSEO_HOST ?? 'https://api.specstream.ai/dataforseo' // was https://api.dataforseo.com
const OK = 20000

export class DataForSEOError extends Error {
  constructor(http, code, message) {
    super(`${code} ${message} (HTTP ${http})`)
    Object.assign(this, { http, code, detail: message })
  }
}

// DataForSEO answers many errors with HTTP 200 and the code in status_code, on the call or on the task.
export async function live(keyword, { locationCode = 2840, languageCode = 'en', depth = 10, form = 'regular', key = process.env.SPECSTREAM_API_KEY ?? '', ...more } = {}) {
  const res = await fetch(`${HOST}/v3/serp/google/organic/live/${form}`, {
    method: 'POST',
    headers: { Authorization: `Basic ${Buffer.from(`specstream:${key}`).toString('base64')}`, 'Content-Type': 'application/json' },
    body: JSON.stringify([{ keyword, location_code: locationCode, language_code: languageCode, depth, ...more }]),
  })
  const reply = await res.json().catch(() => ({ status_code: res.status * 100, status_message: res.statusText }))
  if (reply.status_code !== OK) throw new DataForSEOError(res.status, reply.status_code ?? 0, reply.status_message ?? '')
  const task = reply.tasks?.[0] ?? {}
  if (task.status_code !== OK) throw new DataForSEOError(res.status, task.status_code ?? 0, task.status_message ?? 'no task')
  return task.result?.[0] ?? {}
}

export const organic = (result) => (result?.items ?? []).filter((i) => i.type === 'organic').map((i) => ({
  rank: i.rank_absolute ?? null, title: i.title ?? '', url: i.url ?? '', domain: i.domain ?? '', description: i.description ?? '',
}))

if (import.meta.url === `file://${process.argv[1]}`) {
  const q = process.argv.slice(2).join(' ')
  if (!q) {
    console.log('node node/dataforseoSerp.mjs "your keyword"')
    process.exit(2)
  }
  try {
    const result = await live(q)
    for (const i of organic(result)) console.log(`${String(i.rank).padStart(2)}. ${i.title}\n    ${i.url}`)
  } catch (error) {
    console.error(error.message)
    process.exit(1)
  }
}
