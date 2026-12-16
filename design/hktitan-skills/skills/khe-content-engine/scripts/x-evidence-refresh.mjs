#!/usr/bin/env node
// x-evidence-refresh: pulls a fresh snapshot of the EGC Tracker dataset into references/x-evidence/data/.
//
// Nobody who uses the skill needs this. It is for the person who keeps the snapshot current.
// The crawl reads a free API key from the EGC_KEY environment variable (never from a flag, so it
// never lands in a shell history or a process list), saves every API page it gets in a cache
// folder, and when the crawl is complete turns the cache into the files under data/.
// Run x-evidence-build.mjs afterwards to rewrite the summary pages from the new data.
//
//   EGC_KEY=... node scripts/x-evidence-refresh.mjs [--cache <dir>] [--out <dir>] [--pulled-on YYYY-MM-DD]
//                                                    [--phase base,teams,posts] [--max-calls N]
//   node scripts/x-evidence-refresh.mjs --convert-only --cache <dir of saved pages> [--out <dir>] [--pulled-on YYYY-MM-DD]
//   node scripts/x-evidence-refresh.mjs --help
//
// A full run is about 1,011 calls (at the time of writing: 1 markets, 5 companies, 16 people, 57 people
// by market, 14 winning-post pages, 42 hooks, 408 team pages and 468 pages of team posts), against a
// free key's 2,000 a day. It is resumable: a page already in the cache is never
// fetched again, so after a stop the same command carries on. On HTTP 429 it stops, prints
// Retry-After and exits 75. Zero dependencies. Node 20 or newer.

import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const SKILL_DIR = join(HERE, '..')
const DEFAULT_OUT = join(SKILL_DIR, 'references', 'x-evidence', 'data')
const DEFAULT_CACHE = join(tmpdir(), 'egc-x-evidence-cache')
const DEFAULT_BASE = 'https://egctracker.com/api/v1'
const WINDOWS = ['24h', '7d', '30d']
const PHASES = ['base', 'teams', 'posts']
const DEFAULT_PAUSE_MS = 250 // between real calls, so a full run is polite to a free service
const SAFE_ID = /^[a-z0-9][a-z0-9._-]{0,80}$/i // ids become file names, so they come from the API only through this

const HELP = `x-evidence-refresh: pull a fresh EGC Tracker snapshot into references/x-evidence/data/

  EGC_KEY=<key> node scripts/x-evidence-refresh.mjs [options]
  node scripts/x-evidence-refresh.mjs --convert-only --cache <saved pages> [options]

Options
  --cache <dir>        where API pages are saved and resumed from (default: a folder in the system temp directory)
  --out <dir>          where the data files go (default: references/x-evidence/data)
  --pulled-on <date>   the date to record as the pull date, YYYY-MM-DD (default: today, UTC)
  --phase <list>       a comma list of base, teams, posts to crawl (default: all three); the data files
                       are written only when all three are done
  --max-calls <n>      stop cleanly after n real API calls
  --base-url <url>     API base (default ${DEFAULT_BASE}); for testing against a local stand-in
  --pause-ms <n>       wait between real calls (default 250; 0 only against a local stand-in)
  --convert-only       no network and no key: turn an already saved cache into the data files
  --help               this text

The key comes from EGC_KEY only and is never printed or written. Exit codes: 0 done or stopped at
--max-calls, 75 stopped by HTTP 429 (Retry-After is printed; run the same command again to resume), 1 any other failure.`

const args = process.argv.slice(2)
const opt = (name) => { const i = args.indexOf(name); return i < 0 ? null : args[i + 1] ?? '' }
const known = new Set(['--cache', '--out', '--pulled-on', '--phase', '--max-calls', '--base-url', '--pause-ms', '--convert-only', '--help'])
const valued = new Set(['--cache', '--out', '--pulled-on', '--phase', '--max-calls', '--base-url', '--pause-ms'])
for (let i = 0; i < args.length; i++) {
  if (!known.has(args[i])) die(`unknown argument ${args[i]} (--help lists them)`)
  if (valued.has(args[i])) i++
}
if (args.includes('--help')) { console.log(HELP); process.exit(0) }

function die(msg, code = 1) { console.error(`x-evidence-refresh: ${msg}`); process.exit(code) }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

const cache = resolve(opt('--cache') || DEFAULT_CACHE)
const out = resolve(opt('--out') || DEFAULT_OUT)
const base = (opt('--base-url') || DEFAULT_BASE).replace(/\/+$/, '')
const pauseMs = opt('--pause-ms') == null ? DEFAULT_PAUSE_MS : Number(opt('--pause-ms'))
if (!(pauseMs >= 0)) die('--pause-ms must be a number of 0 or more')
if (!/^https:\/\/egctracker\.com(\/|$)|^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?(\/|$)/.test(base)) die('--base-url must be https://egctracker.com or a local address: the key is sent to it')
const convertOnly = args.includes('--convert-only')
const pulledOn = opt('--pulled-on') || new Date().toISOString().slice(0, 10)
if (!/^\d{4}-\d{2}-\d{2}$/.test(pulledOn) || Number.isNaN(Date.parse(pulledOn))) die(`--pulled-on must be a date like 2026-11-29, got "${pulledOn}"`)
const phases = (opt('--phase') || PHASES.join(',')).split(',').map((s) => s.trim()).filter(Boolean)
for (const p of phases) if (!PHASES.includes(p)) die(`unknown phase "${p}"; use ${PHASES.join(', ')}`)
const maxCalls = opt('--max-calls') == null ? Infinity : Number(opt('--max-calls'))
if (!(maxCalls >= 1)) die('--max-calls must be a number of 1 or more')

class Stop extends Error {
  constructor(kind, detail) { super(kind); this.kind = kind; this.detail = detail }
}

// ---------------------------------------------------------------------------------------------
// The crawl
// ---------------------------------------------------------------------------------------------

const KEY = convertOnly ? '' : (process.env.EGC_KEY || '').trim()
let calls = 0

async function get(path, dest) {
  const file = join(cache, dest)
  if (existsSync(file)) return JSON.parse(readFileSync(file, 'utf8'))
  if (calls >= maxCalls) throw new Stop('max-calls')
  let body = null
  for (let attempt = 0; attempt < 4; attempt++) {
    let res
    try {
      res = await fetch(base + path, {
        headers: { Authorization: `Bearer ${KEY}`, Accept: 'application/json', 'User-Agent': 'x-evidence-refresh/1.0' },
        signal: AbortSignal.timeout(60000),
      })
    } catch (e) {
      if (attempt < 3) { await sleep(3000); continue }
      throw new Error(`network failure on ${path}: ${e.cause?.code || e.name}`)
    }
    if (res.status === 429) throw new Stop('rate-limited', res.headers.get('retry-after'))
    calls++
    if (res.status === 401 || res.status === 403) throw new Error(`the API refused the key (HTTP ${res.status}) on ${path}`)
    if (res.status === 404) { console.log(`404 ${path}`); return null }
    if (res.status >= 500 && attempt < 3) { await sleep(2000 * (attempt + 1)); continue }
    if (!res.ok) throw new Error(`HTTP ${res.status} on ${path}`)
    body = await res.text()
    break
  }
  const parsed = JSON.parse(body) // refuse to cache a page that is not JSON
  mkdirSync(dirname(file), { recursive: true })
  writeFileSync(file + '.tmp', body)
  renameSync(file + '.tmp', file)
  if (calls % 50 === 0) console.log(`${calls} calls`)
  await sleep(pauseMs)
  return parsed
}

async function paged(path, prefix) {
  const sep = path.includes('?') ? '&' : '?'
  const first = await get(`${path}${sep}limit=100&offset=0`, `${prefix}/p000.json`)
  if (!first) return
  const total = first.meta?.total ?? first.data.length
  for (let i = 1; i < Math.ceil(total / 100); i++) {
    await get(`${path}${sep}limit=100&offset=${i * 100}`, `${prefix}/p${String(i).padStart(3, '0')}.json`)
  }
}

const q = encodeURIComponent
const readJson = (p) => JSON.parse(readFileSync(p, 'utf8'))
const listPages = (dir) => (existsSync(dir)
  ? readdirSync(dir).filter((f) => /^p\d+\.json$/.test(f)).sort((a, b) => parseInt(a.slice(1), 10) - parseInt(b.slice(1), 10))
  : [])
const rowsOf = (dir) => listPages(dir).flatMap((f) => readJson(join(dir, f)).data)

async function crawl() {
  if (phases.includes('base')) {
    await get('/markets', 'markets.json')
    await paged('/companies', 'companies')
    await paged('/people?since=30d', 'people_30d')
    for (const w of WINDOWS) await paged(`/posts/winning?since=${w}`, `winning_${w}`)
    for (const m of readJson(join(cache, 'markets.json')).data) {
      if (!SAFE_ID.test(m.id)) throw new Error(`market id "${m.id}" is not a safe file name`)
      for (const w of WINDOWS) await get(`/hooks?market=${q(m.id)}&since=${w}`, `hooks/${m.id}_${w}.json`)
      await paged(`/people?market=${q(m.id)}&since=30d`, `people_by_market/${m.id}`)
    }
    console.log(`base done, ${calls} calls so far`)
  }
  const companies = () => rowsOf(join(cache, 'companies'))
  if (phases.includes('teams')) {
    for (const c of companies()) {
      if (!SAFE_ID.test(c.slug)) throw new Error(`team id "${c.slug}" is not a safe file name`)
      await get(`/teams/${q(c.slug)}`, `teams/${c.slug}.json`)
    }
    console.log(`teams done, ${calls} calls so far`)
  }
  if (phases.includes('posts')) {
    // Small teams first, so a stopped run has covered the most teams.
    const order = companies().sort((a, b) => (a.posts30d || 0) - (b.posts30d || 0) || (a.slug < b.slug ? -1 : 1))
    for (const c of order) {
      if (!SAFE_ID.test(c.slug)) throw new Error(`team id "${c.slug}" is not a safe file name`)
      await paged(`/teams/${q(c.slug)}/posts?since=30d`, `team_posts/${c.slug}`)
    }
    console.log(`posts done, ${calls} calls so far`)
  }
}

// ---------------------------------------------------------------------------------------------
// The cache becomes the data files
// ---------------------------------------------------------------------------------------------

const seenStamps = new Set()
const replaced = new Map() // where -> lone surrogates replaced

// One lone surrogate in one post is the only repair made to the text; everything else is kept as the API sent it.
const LONE = /[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]/g
function clean(v, where) {
  if (typeof v === 'string') {
    return v.replace(LONE, () => { replaced.set(where, (replaced.get(where) || 0) + 1); return '\ufffd' })
  }
  if (Array.isArray(v)) return v.map((x) => clean(x, where))
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, clean(x, where)]))
  return v
}

function loadPage(file) {
  const j = readJson(file)
  if (j.meta?.dataUpdatedAt) seenStamps.add(j.meta.dataUpdatedAt)
  return j
}

function pagedRows(dir, label) {
  const files = listPages(dir)
  if (!files.length) throw new Error(`cache is incomplete: no pages in ${label}`)
  const rows = files.flatMap((f) => loadPage(join(dir, f)).data)
  const total = loadPage(join(dir, files[0])).meta?.total
  if (total != null && rows.length !== total) throw new Error(`cache is incomplete: ${label} holds ${rows.length} of ${total} rows`)
  return rows
}

// A CSV with a header row, comma separators, double quotes where needed, LF line ends, UTF-8 without a byte order mark.
// Nested values are kept as JSON in their cell, except an author, which becomes four columns.
function flatten(row) {
  const o = {}
  for (const [k, v] of Object.entries(row)) {
    if (k === 'author' && v && typeof v === 'object') {
      o.authorHandle = v.handle; o.authorName = v.name; o.authorRole = v.role; o.authorFollowers = v.followers
    } else o[k] = v
  }
  return o
}
function cell(v) {
  if (v == null) return ''
  const s = typeof v === 'object' ? JSON.stringify(v) : String(v)
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s
}
function toCsv(rows) {
  const flat = rows.map(flatten)
  const cols = []
  for (const r of flat) for (const k of Object.keys(r)) if (!cols.includes(k)) cols.push(k)
  const lines = [cols.map(cell).join(',')]
  for (const r of flat) lines.push(cols.map((c) => cell(r[c])).join(','))
  return lines.join('\n') + '\n'
}

function writeText(file, text) {
  mkdirSync(dirname(file), { recursive: true })
  writeFileSync(file, text, 'utf8')
}
const writeCsv = (name, rows) => { writeText(join(out, name), toCsv(clean(rows, `data/${name}`))); return rows.length }
const jsonText = (v) => JSON.stringify(v, null, 1) + '\n'

function convert() {
  if (!existsSync(join(cache, 'markets.json'))) throw new Error(`cache is incomplete: ${join(cache, 'markets.json')} is missing`)
  const markets = loadPage(join(cache, 'markets.json')).data
  const companies = pagedRows(join(cache, 'companies'), 'companies')
  const counts = {}

  for (const m of markets) if (!SAFE_ID.test(m.id)) throw new Error(`market id "${m.id}" is not a safe file name`)
  for (const c of companies) if (!SAFE_ID.test(c.slug)) throw new Error(`team id "${c.slug}" is not a safe file name`)

  mkdirSync(out, { recursive: true })
  counts['markets.csv'] = writeCsv('markets.csv', markets)
  counts['companies.csv'] = writeCsv('companies.csv', companies)

  // Team pages, and the roster each one holds.
  rmSync(join(out, 'teams'), { recursive: true, force: true })
  const roster = []
  for (const c of companies) {
    const f = join(cache, 'teams', `${c.slug}.json`)
    if (!existsSync(f)) throw new Error(`cache is incomplete: no team page for ${c.slug}`)
    const t = loadPage(f).data
    writeText(join(out, 'teams', `${c.slug}.json`), jsonText(clean(t, `data/teams/${c.slug}.json`)))
    roster.push(...(t.roster || []))
  }
  counts['teams/<slug>.json'] = companies.length
  counts['roster.csv'] = writeCsv('roster.csv', roster)

  // People: the all-markets list first, then each market's own list, one row per handle.
  const people = new Map()
  const lists = [pagedRows(join(cache, 'people_30d'), 'people_30d')]
  for (const m of markets) lists.push(pagedRows(join(cache, 'people_by_market', m.id), `people_by_market/${m.id}`))
  for (const p of lists.flat()) if (!people.has(p.handle)) people.set(p.handle, p)
  counts['people.csv'] = writeCsv('people.csv', [...people.values()])

  for (const w of WINDOWS) {
    counts[`winning-posts-${w}.csv`] = writeCsv(`winning-posts-${w}.csv`, pagedRows(join(cache, `winning_${w}`), `winning_${w}`))
  }

  const hooks = {}
  for (const m of markets) {
    for (const w of WINDOWS) {
      const f = join(cache, 'hooks', `${m.id}_${w}.json`)
      if (!existsSync(f)) throw new Error(`cache is incomplete: no hooks page for ${m.id} ${w}`)
      const j = loadPage(f)
      hooks[`${m.id}_${w}`] = { ...j.data, meta: j.meta }
    }
  }
  writeText(join(out, 'hooks.json'), jsonText(clean(hooks, 'data/hooks.json')))
  counts['hooks.json'] = Object.keys(hooks).length

  // Team posts, one file per market, each post once.
  rmSync(join(out, 'posts'), { recursive: true, force: true })
  const byMarket = new Map(markets.map((m) => [m.id, []]))
  const seen = new Set()
  let postTotal = 0
  for (const c of companies) {
    const dir = join(cache, 'team_posts', c.slug)
    if (!listPages(dir).length) throw new Error(`cache is incomplete: no post pages for ${c.slug}`)
    for (const p of pagedRows(dir, `team_posts/${c.slug}`)) {
      if (seen.has(p.id)) continue
      seen.add(p.id)
      const m = p.market || c.market
      if (!byMarket.has(m)) throw new Error(`post ${p.id} names market "${m}", which is not in the markets list`)
      byMarket.get(m).push(p)
      postTotal++
    }
  }
  for (const [m, rows] of byMarket) {
    if (!rows.length) continue
    counts[`posts/${m}.csv`] = writeCsv(`posts/${m}.csv`, rows)
  }

  const stamps = [...seenStamps].sort()
  const first = loadPage(join(cache, 'markets.json')).meta?.dataUpdatedAt || stamps[0]
  writeText(join(out, 'pulled.json'), jsonText({
    source: 'EGC Tracker',
    url: 'https://egctracker.com',
    api: DEFAULT_BASE,
    pulledOn,
    dataUpdatedAt: first,
    dataUpdatedAtSeen: stamps,
    loneSurrogatesReplaced: [...replaced].sort(([a], [b]) => (a < b ? -1 : 1)).map(([file, count]) => ({ file, count })),
  }))
  if (stamps.length > 1) console.warn(`x-evidence-refresh: the pages carry ${stamps.length} different dataUpdatedAt values (${stamps.join(', ')}); the data moved during the crawl`)
  return { counts, postTotal }
}

// ---------------------------------------------------------------------------------------------

async function main() {
  if (!convertOnly) {
    if (!KEY) die('EGC_KEY is not set. Get a free key at https://egctracker.com/docs and set it in the environment for this one command; it is read from there only.')
    try {
      await crawl()
    } catch (e) {
      if (e instanceof Stop && e.kind === 'rate-limited') {
        console.log(`Stopped by HTTP 429 after ${calls} calls this run. Retry-After: ${e.detail ?? 'not given'}. Pages saved so far are in ${cache}; run the same command again to resume.`)
        process.exit(75)
      }
      if (e instanceof Stop && e.kind === 'max-calls') {
        console.log(`Stopped at --max-calls ${maxCalls} (${calls} calls). Pages saved so far are in ${cache}; no data files were written.`)
        process.exit(0)
      }
      throw e
    }
    if (phases.length < PHASES.length) {
      console.log(`Ran ${phases.join(', ')} only (${calls} calls); no data files were written. Run all three phases to write them.`)
      return
    }
    console.log(`Crawl complete in ${calls} calls this run.`)
  }
  const { counts, postTotal } = convert()
  for (const [k, v] of Object.entries(counts)) console.log(`${k}: ${v}`)
  console.log(`team posts in total: ${postTotal}`)
  for (const [file, n] of replaced) console.log(`replaced ${n} lone surrogate(s) in ${file}`)
  console.log(`x-evidence-refresh wrote ${out}. Run node scripts/x-evidence-build.mjs next.`)
}

main().catch((e) => die(e.message))
