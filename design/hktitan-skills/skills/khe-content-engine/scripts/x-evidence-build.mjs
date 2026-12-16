#!/usr/bin/env node
// x-evidence-build: rewrites the summary pages of references/x-evidence/ from the files in its data/ folder.
//
// It reads data/ and nothing else (no network, no clock), so running it twice gives byte-identical
// files. It writes snapshot.json, index.md, patterns.md, teams.md and markets/<id>.md.
//
//   node scripts/x-evidence-build.mjs            write the generated files
//   node scripts/x-evidence-build.mjs --check    write nothing; exit 1 when a generated file differs from what data/ would produce
//   node scripts/x-evidence-build.mjs --dir <x-evidence folder>   work on another copy of the folder
//   node scripts/x-evidence-build.mjs --help
//
// data/ itself comes from x-evidence-refresh.mjs. Zero dependencies. Node 20 or newer.

import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const SKILL_DIR = join(HERE, '..')
const SCRIPT = 'scripts/x-evidence-build.mjs'
const REFRESH = 'scripts/x-evidence-refresh.mjs'

// What counts as an outlier: a post at 5 or more times its author's usual views. The source's own
// hooks lists count "posts over 5x usual" (the postsOver5xUsual field), so the line is the source's.
const OUTLIER = 5
const PATTERN_MIN_POSTS = 3 // outlier posts a pattern needs
const PATTERN_MIN_COMPANIES = 3 // different companies those posts must come from
const THIN_PAIR = 20 // posts in a pair below which one post moves its rate by more than 5 points
const FIRST_LINE_MAX = 140 // characters of a post's first line shown
const EXAMPLES_PER_PATTERN = 5
const EXAMPLES_PER_MARKET = 8
const TOP_TEAMS = 50
const TOP_COMPANIES_PER_MARKET = 8

const HELP = `x-evidence-build: rewrite the summary pages of references/x-evidence/ from its data/ folder

  node scripts/x-evidence-build.mjs            write snapshot.json, index.md, patterns.md, teams.md and markets/*.md
  node scripts/x-evidence-build.mjs --check    write nothing; exit 1 if a generated file differs from what data/ would produce
  node scripts/x-evidence-build.mjs --dir <folder>   use another copy of the x-evidence folder`

const args = process.argv.slice(2)
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--dir') { i++; continue }
  if (!['--check', '--help'].includes(args[i])) { console.error(`x-evidence-build: unknown argument ${args[i]} (--help lists them)`); process.exit(1) }
}
if (args.includes('--help')) { console.log(HELP); process.exit(0) }
const CHECK = args.includes('--check')
const dirArg = args.indexOf('--dir')
const ROOT = resolve(dirArg >= 0 ? args[dirArg + 1] || '.' : join(SKILL_DIR, 'references', 'x-evidence'))
const DATA = join(ROOT, 'data')

function die(msg) { console.error(`x-evidence-build: ${msg}`); process.exit(1) }
if (!existsSync(join(DATA, 'pulled.json'))) die(`${join(DATA, 'pulled.json')} is missing; run ${REFRESH} first`)

// ---------------------------------------------------------------------------------------------
// Reading data/
// ---------------------------------------------------------------------------------------------

function parseCsv(text) {
  if (text.charCodeAt(0) === 0xfeff) text = text.slice(1)
  const table = []
  let row = [], cell = '', quoted = false
  for (let i = 0; i < text.length; i++) {
    const c = text[i]
    if (quoted) {
      if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++ } else quoted = false } else cell += c
    } else if (c === '"') quoted = true
    else if (c === ',') { row.push(cell); cell = '' }
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++
      row.push(cell); cell = ''
      table.push(row); row = []
    } else cell += c
  }
  if (cell !== '' || row.length) { row.push(cell); table.push(row) }
  const [head, ...body] = table
  return body.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ''])))
}

const readText = (p) => readFileSync(p, 'utf8')
const csv = (rel) => parseCsv(readText(join(DATA, rel)))
const json = (rel) => JSON.parse(readText(join(DATA, rel)))
const num = (s) => (s === '' || s == null ? null : Number(s))

const pulled = json('pulled.json')
const markets = csv('markets.csv')
const companies = csv('companies.csv')
const hooks = json('hooks.json')
const rosterRows = csv('roster.csv').length
const peopleRows = csv('people.csv').length
const winning = { '24h': csv('winning-posts-24h.csv'), '7d': csv('winning-posts-7d.csv'), '30d': csv('winning-posts-30d.csv') }
const teamFiles = existsSync(join(DATA, 'teams')) ? readdirSync(join(DATA, 'teams')).filter((f) => f.endsWith('.json')).sort() : []

const toPost = (r) => ({
  id: r.id, url: r.url, postedAt: r.postedAt, handle: r.authorHandle, followers: num(r.authorFollowers),
  company: r.company, slug: r.companySlug, market: r.market, views: num(r.views), likes: num(r.likes),
  x: num(r.timesTheirUsual), format: r.format, length: r.length, opening: r.opening || null, text: r.text,
})

const postRowsByMarket = {}
const listed = [] // every post in data/posts, once
for (const m of markets) {
  const f = `posts/${m.id}.csv`
  postRowsByMarket[m.id] = existsSync(join(DATA, f)) ? csv(f).map(toPost) : []
  listed.push(...postRowsByMarket[m.id])
}
const winning30 = winning['30d'].map(toPost)

// The pool every pattern is counted from: each post in the team lists, plus any post that is only in the 30-day winning list.
const pool = new Map()
for (const p of [...listed, ...winning30]) if (!pool.has(p.id)) pool.set(p.id, p)
const allPosts = [...pool.values()]

// ---------------------------------------------------------------------------------------------
// Small helpers
// ---------------------------------------------------------------------------------------------

const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0)
const fmt = (n) => (n == null || Number.isNaN(n) ? 'n/a' : String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ','))
const mult = (x) => `${x >= 100 ? fmt(x) : x.toFixed(1)}x`
const pct = (a, b) => (b ? `${((a / b) * 100).toFixed(1)}%` : 'n/a')
const median = (xs) => {
  if (!xs.length) return null
  const s = [...xs].sort((a, b) => a - b)
  const h = s.length >> 1
  return s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2
}
const band = (f) => (f == null ? 'unknown' : f < 1000 ? 'under 1k' : f < 10000 ? '1k to 10k' : f < 100000 ? '10k to 100k' : f < 1000000 ? '100k to 1M' : '1M and over')
const isOut = (p) => p.x != null && p.x >= OUTLIER
const rated = (list) => list.filter((p) => p.x != null)
const sum = (xs) => xs.reduce((a, b) => a + b, 0)
const sgn = (n) => (n == null ? 'n/a' : `${n > 0 ? '+' : ''}${fmt(n)}%`)

// Text from strangers goes into markdown, so it is escaped: no emphasis, no tables, no links or tags.
const esc = (s) => String(s)
  .replace(/\s+/g, ' ').trim()
  .replace(/[\\`*_|~<>]/g, (c) => (c === '<' ? '&lt;' : c === '>' ? '&gt;' : `\\${c}`))
  .replace(/\]\(/g, ']\\(')
const cutChars = (s, n) => { const a = Array.from(s); return a.length <= n ? s : `${a.slice(0, n).join('').trimEnd()}...` }
const firstLine = (text) => {
  for (const l of String(text).split(/\r?\n/)) { const t = l.replace(/\s+/g, ' ').trim(); if (t) return cutChars(t, FIRST_LINE_MAX) }
  return ''
}
const usable = (p) => {
  const l = firstLine(p.text)
  return l.length >= 8 && /[\p{L}\p{N}]/u.test(l) && /^https:\/\/x\.com\/[^\s<>()]+$/.test(p.url)
}
const exampleLine = (p) => `- "${esc(firstLine(p.text))}" (${esc(p.company)}, ${band(p.followers)} followers, ${mult(p.x)} their usual, ${fmt(p.views)} views) <${p.url}>`

// The highest-viewed posts of a list, one per company, no first line twice.
function pickExamples(list, k) {
  const seenCo = new Set(), seenLine = new Set(), out = []
  const sorted = [...list].filter(usable).sort((a, b) => b.views - a.views || cmp(a.id, b.id))
  for (const p of sorted) {
    const l = firstLine(p.text).toLowerCase()
    if (seenCo.has(p.slug) || seenLine.has(l)) continue
    seenCo.add(p.slug); seenLine.add(l); out.push(p)
    if (out.length === k) break
  }
  return out
}

function groupBy(list, keyf) {
  const m = new Map()
  for (const p of list) { const k = keyf(p); if (!m.has(k)) m.set(k, []); m.get(k).push(p) }
  return m
}

function groupStats(list) {
  const r = rated(list), o = r.filter(isOut)
  return { posts: r.length, outliers: o.length, share: pct(o.length, r.length), median: median(r.map((p) => p.x)), companies: new Set(o.map((p) => p.slug)).size }
}

function dimTable(list, keyf, label) {
  const rows = [...groupBy(rated(list), keyf)].map(([k, v]) => ({ k, ...groupStats(v) }))
    .sort((a, b) => b.outliers - a.outliers || b.posts - a.posts || cmp(a.k, b.k))
  const lines = [`| ${label} | Posts | Outlier posts | Outlier share | Median multiple | Companies with an outlier |`, '|---|---:|---:|---:|---:|---:|']
  for (const r of rows) lines.push(`| ${esc(r.k)} | ${fmt(r.posts)} | ${fmt(r.outliers)} | ${r.share} | ${mult(r.median)} | ${fmt(r.companies)} |`)
  return lines.join('\n')
}

// Pairs of a classified opening and a format that appear in enough outlier posts from enough companies.
function patternsOf(list) {
  const r = rated(list)
  const all = groupBy(r.filter((p) => p.opening), (p) => `${p.opening}\u0000${p.format}`)
  const found = []
  for (const [k, posts] of all) {
    const outs = posts.filter(isOut)
    const companiesWith = new Set(outs.map((p) => p.slug)).size
    if (outs.length < PATTERN_MIN_POSTS || companiesWith < PATTERN_MIN_COMPANIES) continue
    const [opening, format] = k.split('\u0000')
    found.push({ opening, format, posts: posts.length, outs, companies: companiesWith, median: median(posts.map((p) => p.x)) })
  }
  return found.sort((a, b) => b.outs.length - a.outs.length || cmp(a.opening, b.opening) || cmp(a.format, b.format))
}

// ---------------------------------------------------------------------------------------------
// Facts the limits section states, computed from the data so they stay true
// ---------------------------------------------------------------------------------------------

const slugCount = {}
for (const p of listed) slugCount[p.slug] = (slugCount[p.slug] || 0) + 1
const teamsWithPosts = Object.keys(slugCount).length
const listLens = companies.map((c) => slugCount[c.slug] || 0).sort((a, b) => b - a)
const postsClaimed = sum(companies.map((c) => num(c.posts30d) || 0))
const maxList = listLens[0]
const atMax = listLens.filter((n) => n === maxList).length
const tenth = listLens[9]
const shorter = companies.filter((c) => (slugCount[c.slug] || 0) > 0 && (slugCount[c.slug] || 0) < (num(c.posts30d) || 0)).length
const equal = companies.filter((c) => (slugCount[c.slug] || 0) > 0 && (slugCount[c.slug] || 0) === (num(c.posts30d) || 0)).length
const longer = companies.filter((c) => (slugCount[c.slug] || 0) > (num(c.posts30d) || 0)).length
const partial = companies.filter((c) => (slugCount[c.slug] || 0) > 0 && (slugCount[c.slug] || 0) < (num(c.posts30d) || 0))
const listedViews = {}
for (const p of listed) listedViews[p.slug] = (listedViews[p.slug] || 0) + (p.views || 0)
const partialListed = sum(partial.map((c) => slugCount[c.slug]))
const partialReported = sum(partial.map((c) => num(c.posts30d) || 0))
const partialListedViews = sum(partial.map((c) => listedViews[c.slug] || 0))
const partialReportedViews = sum(partial.map((c) => num(c.views30d) || 0))
const skew = `For the ${fmt(partial.length)} teams whose list is shorter than their reported count, the posts returned are ${pct(partialListed, partialReported)} of the posts those teams report (${fmt(partialListed)} of ${fmt(partialReported)}) and carry ${pct(partialListedViews, partialReportedViews)} of the views they report (${fmt(partialListedViews)} of ${fmt(partialReportedViews)}), so the returned posts skew large`
const noneListedNoPosts = companies.filter((c) => !slugCount[c.slug] && !(num(c.posts30d) > 0)).length
const noneListedHadPosts = companies.filter((c) => !slugCount[c.slug] && num(c.posts30d) > 0).length
const biggest = [...companies].sort((a, b) => (num(b.posts30d) || 0) - (num(a.posts30d) || 0) || cmp(a.slug, b.slug))[0]
const maxTextLen = Math.max(...listed.map((p) => Array.from(p.text).length))
const unclassified = rated(allPosts).filter((p) => !p.opening).length
const unrated = allPosts.length - rated(allPosts).length
const replacedSurrogates = (pulled.loneSurrogatesReplaced || []).reduce((a, b) => a + b.count, 0)

const limits = [
  'Views are public X view counts on original and quote posts (not replies or reposts). They show reach, not revenue, signups or customers.',
  `The winning-post lists hold each window's biggest posts and biggest outliers, not every post (${fmt(winning['24h'].length)} for 24 hours, ${fmt(winning['7d'].length)} for 7 days, ${fmt(winning['30d'].length)} for 30 days). The source leaves out posts that look promoted.`,
  `The per-team post lists are what the API returned for the 30-day window: ${fmt(listed.length)} posts across ${fmt(teamsWithPosts)} of ${fmt(companies.length)} teams, against ${fmt(postsClaimed)} posts the teams' own posts30d counters add up to. The lists are not complete: for ${fmt(shorter)} teams the list is shorter than the team's posts30d, for ${fmt(equal)} it is equal, for ${fmt(longer)} it is longer; ${fmt(noneListedNoPosts)} teams report no posts and ${fmt(noneListedHadPosts)} report posts but returned none.`,
  `There is no single cap on a team list. The longest list is ${fmt(maxList)} posts (${fmt(atMax)} teams) and the ten longest hold ${fmt(tenth)} to ${fmt(maxList)}, while the busiest team, ${esc(biggest.name)}, reports ${fmt(num(biggest.posts30d))} posts and returned ${fmt(slugCount[biggest.slug] || 0)}. The API documents no cap and the data does not show the rule it used, so read a team list as the posts the API chose to return, never as a count of how much a team posts.`,
  `${skew}. That is an observation about this pull, not a rule the source states: a share counted over these lists is probably higher than it would be over every post.`,
  `Post text in the lists is cut at ${fmt(maxTextLen)} characters, so a long post ends mid-sentence. ${replacedSurrogates ? `${fmt(replacedSurrogates)} lone surrogate characters (the broken half of an emoji, left where the cut fell) were replaced with the Unicode replacement character; that is the only change made to any text.` : 'No text was changed.'}`,
  'Rosters come from each company\'s official X affiliates and public bios, so a person can be missing. people.csv (the people the API listed with 30-day numbers) and roster.csv (each team\'s roster) hold different sets of people and were not reconciled.',
  `The multiple (timesTheirUsual) is a post's views divided by the author's own typical post, as the source computes it; ${fmt(unrated)} posts in the analysis have none and are left out of every count that uses it. The opening label is the source's reading of a post's first words; ${fmt(unclassified)} of the ${fmt(rated(allPosts).length)} posts counted in patterns.md have no label.`,
  `The snapshot is the 30 days ending on the pull date, ${pulled.pulledOn}, and goes stale. The source's data was last refreshed ${pulled.dataUpdatedAt}.`,
  'This folder reports what posts got. A pattern here is a count in a sample the API chose, not a cause.',
]

// ---------------------------------------------------------------------------------------------
// Pages
// ---------------------------------------------------------------------------------------------

const gen = `> Generated by \`${SCRIPT}\` from the EGC Tracker snapshot of ${pulled.pulledOn}. Do not edit by hand: change \`data/\` or the script and run the build again.`
const page = (title, summary, body) => `---\ntitle: ${title}\nsummary: ${summary}\n---\n\n${gen}\n\n${body.trim()}\n`

const outlierPosts = rated(allPosts).filter(isOut)
const overallShare = pct(outlierPosts.length, rated(allPosts).length)
const marketName = Object.fromEntries(markets.map((m) => [m.id, m.name]))
const files = new Map()

// ---- patterns.md ----------------------------------------------------------------------------
{
  const pats = patternsOf(allPosts)
  const lines = []
  lines.push('# What the posts in this snapshot got on X, across the 14 markets', '')
  lines.push('Counts of what posts got in the snapshot, by how a post opens, what it carries and how long it is. It says what happened to these posts, nothing about why.', '')
  lines.push('## How to read it', '')
  lines.push(`- **Posts counted:** ${fmt(rated(allPosts).length)} posts, the team lists in \`data/posts/\` plus any post that is only in \`data/winning-posts-30d.csv\`, each once. ${fmt(unrated)} more have no multiple and are left out.`)
  lines.push(`- **Outlier:** a post at ${OUTLIER} or more times its author's usual views (\`timesTheirUsual\` of ${OUTLIER} or above). This is the source's own line: its hooks lists count "posts over 5x usual". By that line ${fmt(outlierPosts.length)} of ${fmt(rated(allPosts).length)} posts are outliers (${overallShare}); that share is the baseline every row below is read against.`)
  lines.push('- **Median multiple:** the middle value of `timesTheirUsual` over every counted post in the row.')
  lines.push(`- **Pattern:** an opening and a format that together hold at least ${PATTERN_MIN_POSTS} outlier posts from at least ${PATTERN_MIN_COMPANIES} different companies. This is the source's hook-lab rule. Posts with no opening label are not patterns.`)
  lines.push(`- **Examples:** the ${EXAMPLES_PER_PATTERN} highest-viewed outlier posts of a pattern, one per company, first line only, cut at ${FIRST_LINE_MAX} characters. The follower band is the author's followers when the post was pulled.`)
  lines.push('- **Count against rate:** a pattern with many outlier posts but an outlier rate below the baseline is a common way to post, not a strong one. Read the count with the rate.')
  lines.push('- **Two "One-liner" labels:** the source uses One-liner both as an opening label and as a length label. They are different fields; a heading such as "One-liner + Text only" is the opening and the format.')
  lines.push(`- **Bias to remember:** the team lists are not a random sample. ${skew}. The source states no rule for which posts it returns, so this is what the pull shows and nothing more; a share here is probably higher than it would be over every post. Compare rows with each other, not with the whole of X.`, '')
  lines.push(`Outlier counts by market are on each market page: ${markets.map((m) => `[${m.id}](markets/${m.id}.md)`).join(', ')}. Where the data came from and its limits are in [index](index.md).`, '')

  lines.push('## By opening', '', dimTable(allPosts, (p) => p.opening || 'Unclassified', 'Opening'), '')
  lines.push('## By format', '', dimTable(allPosts, (p) => p.format, 'Format'), '')
  lines.push('## By length', '', dimTable(allPosts, (p) => p.length, 'Length'), '')

  lines.push('## By market', '')
  lines.push('| Market | Posts | Outlier posts | Outlier share | Median multiple | Opening with most outlier posts |', '|---|---:|---:|---:|---:|---|')
  for (const m of markets) {
    const list = allPosts.filter((p) => p.market === m.id)
    const s = groupStats(list)
    const top = [...groupBy(rated(list).filter((p) => p.opening && isOut(p)), (p) => p.opening)].map(([k, v]) => [k, v.length]).sort((a, b) => b[1] - a[1] || cmp(a[0], b[0]))[0]
    lines.push(`| [${esc(m.name)}](markets/${m.id}.md) | ${fmt(s.posts)} | ${fmt(s.outliers)} | ${s.share} | ${s.median == null ? 'n/a' : mult(s.median)} | ${top ? `${esc(top[0])} (${fmt(top[1])})` : 'none'} |`)
  }
  lines.push('')

  lines.push(`## Patterns that clear the bar (${fmt(pats.length)})`, '')
  lines.push(`Each is an opening and a format with at least ${PATTERN_MIN_POSTS} outlier posts from at least ${PATTERN_MIN_COMPANIES} companies, most outlier posts first. "Outlier rate" is the share of posts with that opening and format that are outliers; the baseline is ${overallShare}.`, '')
  for (const p of pats) {
    lines.push(`### ${esc(p.opening)} + ${esc(p.format)}`, '')
    lines.push(`${fmt(p.outs.length)} outlier posts from ${fmt(p.companies)} companies. ${fmt(p.posts)} posts with this opening and format, outlier rate ${pct(p.outs.length, p.posts)}, median multiple ${mult(p.median)}.`, '')
    for (const e of pickExamples(p.outs, EXAMPLES_PER_PATTERN)) lines.push(exampleLine(e))
    lines.push('')
  }
  files.set('patterns.md', page('x-evidence patterns', `Which openings, formats and lengths produced outlier posts across 14 markets in the ${pulled.pulledOn} snapshot, with counts and first lines.`, lines.join('\n')))
}

// ---- markets/<id>.md ------------------------------------------------------------------------
for (const m of markets) {
  const h30 = hooks[`${m.id}_30d`]
  const list = allPosts.filter((p) => p.market === m.id)
  const s = groupStats(list)
  const outs = rated(list).filter(isOut)
  const pats = patternsOf(list)
  const lines = []
  lines.push(`# ${esc(m.name)} on X`, '')
  lines.push(`Market id \`${m.id}\`. ${fmt(num(m.companies))} companies, ${fmt(num(m.peopleTracked))} people tracked, ${fmt(num(m.views30d))} views in 30 days and ${fmt(num(m.views7d))} in the last 7. Cross-market counts are in [patterns](../patterns.md); where the numbers come from is in [index](../index.md).`, '')

  lines.push('## Benchmarks', '')
  if (h30) {
    const b = h30.benchmarks || {}
    lines.push(`- Posts per week from the market's top people: ${b.postsPerWeekTopPeople ?? 'n/a'}`)
    lines.push(`- Typical post views: ${fmt(b.typicalPostViews)}`)
    lines.push(`- Reach per follower: ${b.reachPerFollowerPct == null ? 'n/a' : `${b.reachPerFollowerPct}%`}`)
    lines.push(`- Breakout posts the source kept for this market: ${['24h', '7d', '30d'].map((w) => `${fmt(hooks[`${m.id}_${w}`]?.meta?.postsCounted)} for ${w}`).join(', ')}`)
  } else lines.push('No hooks entry for this market in the snapshot.')
  lines.push('')

  lines.push('## The source\'s counts of its breakout posts (30 days)', '')
  if (h30) {
    lines.push(`The source counts the ${fmt(h30.meta?.postsCounted)} breakout posts it kept for this market, not every post. "Over 5x" is posts at 5 or more times their author's usual views.`, '')
    lines.push('| Opening | Posts | Average views | Over 5x usual | Share over 5x |', '|---|---:|---:|---:|---:|')
    for (const o of [...h30.openings].sort((a, b) => b.postsOver5xUsual - a.postsOver5xUsual || cmp(a.opening, b.opening))) lines.push(`| ${esc(o.opening)} | ${fmt(o.posts)} | ${fmt(o.avgViews)} | ${fmt(o.postsOver5xUsual)} | ${pct(o.postsOver5xUsual, o.posts)} |`)
    lines.push('', '| Format | Posts | Average views | Over 5x usual | Share over 5x |', '|---|---:|---:|---:|---:|')
    for (const f of [...h30.formats].sort((a, b) => b.postsOver5xUsual - a.postsOver5xUsual || cmp(a.format, b.format))) lines.push(`| ${esc(f.format)} | ${fmt(f.posts)} | ${fmt(f.avgViews)} | ${fmt(f.postsOver5xUsual)} | ${pct(f.postsOver5xUsual, f.posts)} |`)
    lines.push('', '| Length | Posts | Average views |', '|---|---:|---:|')
    for (const l of [...h30.lengths].sort((a, b) => b.posts - a.posts || cmp(a.length, b.length))) lines.push(`| ${esc(l.length)} | ${fmt(l.posts)} | ${fmt(l.avgViews)} |`)
  }
  lines.push('')

  lines.push('## Outliers in the snapshot\'s posts', '')
  lines.push(`${fmt(s.outliers)} of ${fmt(s.posts)} posts counted for this market are outliers (${OUTLIER}x their author's usual or more), ${s.share}, against ${overallShare} across all markets.`)
  if (pats.length) {
    // Every pair, never a slice: a run reads a missing row as the evidence being silent. Highest rate first, since a row leads on its rate and never on its count.
    const byRate = [...pats].sort((a, b) => b.outs.length / b.posts - a.outs.length / a.posts || b.posts - a.posts || cmp(a.opening, b.opening) || cmp(a.format, b.format))
    const gap = (p) => { const d = Number(((p.outs.length / p.posts) * 100).toFixed(1)) - Number(s.share.replace('%', '')); return `${d > 0 ? '+' : ''}${d.toFixed(1)} points` }
    lines.push('', `Every opening and format pair with at least ${PATTERN_MIN_POSTS} outlier posts from at least ${PATTERN_MIN_COMPANIES} companies in this market, ${fmt(byRate.length)} in all, highest outlier rate first. "Posts in the pair" is every counted post with that opening and format, and the outlier rate is the outlier posts over it. The market's baseline is ${s.share}. One post moves a pair's rate by 100 divided by its posts, so under ${THIN_PAIR} posts one post moves it by more than 5 points.`, '')
    lines.push(`| Opening and format | Outlier posts | Companies | Posts in the pair | Outlier rate | Against the ${s.share} baseline |`, '|---|---:|---:|---:|---:|---:|')
    const before = lines.length
    for (const p of byRate) lines.push(`| ${esc(p.opening)} + ${esc(p.format)} | ${fmt(p.outs.length)} | ${fmt(p.companies)} | ${fmt(p.posts)} | ${pct(p.outs.length, p.posts)} | ${gap(p)} |`)
    if (lines.length - before !== pats.length) die(`markets/${m.id}.md says it lists every pair (${pats.length}) and lists ${lines.length - before}`)
  } else {
    lines.push('', `No opening and format pair reaches ${PATTERN_MIN_POSTS} outlier posts from ${PATTERN_MIN_COMPANIES} companies in this market, so this page does not claim a pattern for it. Use the source's counts above with care and [patterns](../patterns.md) for the cross-market view.`)
  }
  lines.push('')

  lines.push('## Plays the source found', '')
  if (h30?.plays?.length) {
    lines.push('Each is from the team named, as the source wrote it.', '')
    for (const p of h30.plays) lines.push(`- ${esc(p.company)}: ${esc(p.title)}. ${esc(p.what)}`)
  } else lines.push('The source lists no plays for this market.')
  lines.push('', '## Post templates the source found', '')
  if (h30?.postTemplates?.length) {
    lines.push('Each is a template written from the team named. The brackets are the source\'s blanks.', '')
    for (const t of h30.postTemplates) lines.push(`- ${esc(t.company)}, ${esc(t.name)}: "${esc(t.text)}"`)
  } else lines.push('The source lists no post templates for this market.')
  lines.push('')

  lines.push('## Example first lines', '')
  const ex = pickExamples(outs, EXAMPLES_PER_MARKET)
  if (ex.length < 5) lines.push(`Only ${fmt(ex.length)} outlier ${ex.length === 1 ? 'post' : 'posts'} in this market can be shown, so there are fewer than five examples.`, '')
  else lines.push(`The ${fmt(ex.length)} highest-viewed outlier posts in this market, one per company.`, '')
  for (const e of ex) lines.push(exampleLine(e))
  lines.push('')

  lines.push('## Top companies by 30-day views', '')
  lines.push('| Company | 30-day views | Posts | 7-day change | Team page |', '|---|---:|---:|---:|---|')
  const top = companies.filter((c) => c.market === m.id).sort((a, b) => (num(b.views30d) || 0) - (num(a.views30d) || 0) || cmp(a.slug, b.slug)).slice(0, TOP_COMPANIES_PER_MARKET)
  for (const c of top) lines.push(`| ${esc(c.name)} | ${fmt(num(c.views30d))} | ${fmt(num(c.posts30d))} | ${sgn(num(c.growth7dPct))} | [json](../data/teams/${c.slug}.json) |`)
  lines.push('', `Every post listed for this market is in [data/posts/${m.id}.csv](../data/posts/${m.id}.csv).`)
  files.set(`markets/${m.id}.md`, page(`x-evidence market ${m.id}`, `Benchmarks, outlier counts by opening and format, plays, templates and example first lines for ${m.name} on X in the ${pulled.pulledOn} snapshot.`, lines.join('\n')))
}

// ---- teams.md -------------------------------------------------------------------------------
{
  const ranked = [...companies].sort((a, b) => (num(b.views30d) || 0) - (num(a.views30d) || 0) || cmp(a.slug, b.slug)).slice(0, TOP_TEAMS)
  const lines = []
  lines.push(`# The ${TOP_TEAMS} teams with the most views in 30 days`, '')
  lines.push('Each entry gives the source\'s headline for the team and, where the source wrote one, its plays and what to steal, quoted as the source wrote them. A team\'s full page, with its roster and the posts it analysed, is the linked file. Views are public view counts and show reach, not revenue.', '')
  let nullStrategy = 0
  ranked.forEach((c, i) => {
    const t = json(`teams/${c.slug}.json`)
    const st = t.strategy
    lines.push(`## ${i + 1}. ${esc(c.name).replace(/[.,;:!?]+$/, "")}`, '')
    lines.push(`${esc(marketName[c.market] || c.market)}. ${fmt(num(c.views30d))} views from ${fmt(num(c.posts30d))} posts in 30 days, ${sgn(num(c.growth7dPct))} over the previous 7 days. [Team page](data/teams/${c.slug}.json), [market](markets/${c.market}.md).`, '')
    const headline = (st && st.headline) || c.headline || 'none given'
    lines.push(`Headline: ${esc(headline)}`, '')
    if (st) {
      if (st.plays?.length) {
        lines.push('Plays:')
        for (const p of st.plays) lines.push(`- ${esc(p.title)}. ${esc(p.what)}`)
        lines.push('')
      }
      if (st.whatToSteal?.length) {
        lines.push('What to steal:')
        for (const s of st.whatToSteal) lines.push(`- ${esc(s)}`)
        lines.push('')
      }
      if (!st.plays?.length && !st.whatToSteal?.length) lines.push('The source gives this team a strategy entry with no plays and nothing to steal.', '')
    } else { nullStrategy++; lines.push('The source has no strategy breakdown for this team (its strategy is null), so there are no plays or steals to quote.', '') }
  })
  const summary = nullStrategy ? `${fmt(nullStrategy)} of these ${TOP_TEAMS} teams have no strategy breakdown in the source.` : `All ${TOP_TEAMS} teams have a strategy breakdown in the source.`
  files.set('teams.md', page('x-evidence teams', `The ${TOP_TEAMS} teams with the most 30-day views in the ${pulled.pulledOn} snapshot: headline, plays and what to steal.`, `${lines[0]}\n\n${lines[2]}\n\n${summary}\n\n${lines.slice(4).join('\n')}`))
}

// ---- snapshot.json --------------------------------------------------------------------------
const fileCounts = {
  'data/markets.csv': markets.length,
  'data/companies.csv': companies.length,
  'data/roster.csv': rosterRows,
  'data/people.csv': peopleRows,
  'data/winning-posts-24h.csv': winning['24h'].length,
  'data/winning-posts-7d.csv': winning['7d'].length,
  'data/winning-posts-30d.csv': winning['30d'].length,
  'data/hooks.json': Object.keys(hooks).length,
  'data/teams/<slug>.json': teamFiles.length,
}
for (const m of markets) fileCounts[`data/posts/${m.id}.csv`] = postRowsByMarket[m.id].length
const snapshot = {
  source: { name: 'EGC Tracker', url: 'https://egctracker.com', api: pulled.api },
  pulledOn: pulled.pulledOn,
  dataUpdatedAt: pulled.dataUpdatedAt,
  generatedBy: SCRIPT,
  counts: {
    markets: markets.length,
    companies: companies.length,
    teamFiles: teamFiles.length,
    rosterRows,
    people: peopleRows,
    winningPosts24h: winning['24h'].length,
    winningPosts7d: winning['7d'].length,
    winningPosts30d: winning['30d'].length,
    hookEntries: Object.keys(hooks).length,
    teamPosts: listed.length,
    teamsWithPosts,
  },
  analysis: { outlierThreshold: OUTLIER, postsCounted: rated(allPosts).length, outlierPosts: outlierPosts.length, postsWithoutMultiple: unrated },
  files: fileCounts,
  limits,
}
files.set('snapshot.json', JSON.stringify(snapshot, null, 2) + '\n')

// ---- index.md -------------------------------------------------------------------------------
{
  const L = []
  L.push('# X evidence: a dated snapshot of how tech companies do on X', '')
  L.push(`A reference copy of the public [EGC Tracker](${snapshot.source.url}) dataset, kept in this skill so a hook, a format or a length can be argued from posts that happened, with no API call and no key. EGC Tracker is a read-only database of how tech companies do on X through posts by their founders and employees: ${fmt(markets.length)} markets, ${fmt(companies.length)} companies and ${fmt(rosterRows)} roster entries.`, '')
  L.push(`**Source:** EGC Tracker, <${snapshot.source.url}>, pulled from its public API (<${snapshot.source.api}>) on ${pulled.pulledOn}. The API said its data was last refreshed ${pulled.dataUpdatedAt}. The dataset is EGC Tracker's work: credit it when you quote it, and read its terms before reusing the data outside this skill.`, '')
  L.push('## Read in this order', '')
  L.push('1. [patterns](patterns.md): what the snapshot\'s posts got across all markets, by opening, format and length, and the patterns that clear the source\'s three-company bar.')
  L.push('2. [markets](markets/): one page for each of the 14 markets, with its benchmarks, every opening and format pair that clears the bar there, plays, templates and example first lines.')
  L.push(`3. [teams](teams.md): the ${TOP_TEAMS} teams with the most 30-day views and what the source says to copy from each.`)
  L.push('4. `data/`: the raw snapshot, for anything the pages do not answer. Search a market\'s post file with grep before you open it whole.', '')
  L.push('## Counts', '')
  L.push('| What | Rows |', '|---|---:|')
  const c = snapshot.counts
  for (const [k, v] of [['Markets', c.markets], ['Companies', c.companies], ['Team pages', c.teamFiles], ['Roster rows', c.rosterRows], ['People', c.people], ['Winning posts, 24 hours', c.winningPosts24h], ['Winning posts, 7 days', c.winningPosts7d], ['Winning posts, 30 days', c.winningPosts30d], ['Hooks entries (14 markets by 3 windows)', c.hookEntries], ['Team posts, 30 days', c.teamPosts], ['Teams with posts listed', c.teamsWithPosts]]) L.push(`| ${k} | ${fmt(v)} |`)
  L.push('', `\`snapshot.json\` holds the same counts for every file, [snapshot.json](snapshot.json).`, '')
  L.push('## Map of every file', '')
  L.push('| File | What it holds | Rows |', '|---|---|---:|')
  const row = (path, what, n) => L.push(`| [${path}](${path}) | ${what} | ${fmt(n)} |`)
  row('data/pulled.json', 'Source, pull date, the API\'s own refresh time, the text repairs made', 1)
  row('data/markets.csv', 'The 14 markets: companies, people, views', markets.length)
  row('data/companies.csv', 'One row per company: market, rank, views and posts for 24 hours, 7 and 30 days, headline', companies.length)
  row('data/roster.csv', 'Every team\'s roster: handle, role, followers, 30-day numbers', rosterRows)
  row('data/people.csv', 'People the API listed with 30-day numbers', peopleRows)
  row('data/winning-posts-24h.csv', 'The window\'s biggest posts and outliers, 24 hours', winning['24h'].length)
  row('data/winning-posts-7d.csv', 'The same for 7 days', winning['7d'].length)
  row('data/winning-posts-30d.csv', 'The same for 30 days', winning['30d'].length)
  row('data/hooks.json', 'Openings, formats, lengths, benchmarks, plays and post templates for each market and window, as the API sent them (nested, so JSON)', Object.keys(hooks).length)
  L.push(`| \`data/teams/<slug>.json\` | One full team page each: numbers, strategy, activity, roster, posts to study (nested, so JSON). The slug is the team id in \`companies.csv\` | ${fmt(teamFiles.length)} |`)
  L.push(`| \`data/posts/<market-id>.csv\` | Every team's listed 30-day posts, split by market, one file per market (below) | ${fmt(listed.length)} |`)
  L.push(`| [snapshot.json](snapshot.json) | Source, dates, counts per file, the limits | 1 |`)
  L.push(`| [patterns.md](patterns.md), [teams.md](teams.md), \`markets/<id>.md\` | The generated pages | ${fmt(2 + markets.length)} |`, '')
  L.push('Columns: posts carry `authorHandle`, `authorName`, `authorRole`, `authorFollowers` where the API nests an `author`; `media` and any other nested field are JSON inside the cell. An empty cell is a null or an empty string.', '')
  L.push('## The 14 markets', '')
  L.push('| Market | Companies | People tracked | Posts listed | Outlier posts | Page | Posts file |', '|---|---:|---:|---:|---:|---|---|')
  for (const m of markets) {
    const list = allPosts.filter((p) => p.market === m.id)
    L.push(`| ${esc(m.name)} | ${fmt(num(m.companies))} | ${fmt(num(m.peopleTracked))} | ${fmt(postRowsByMarket[m.id].length)} | ${fmt(groupStats(list).outliers)} | [${m.id}](markets/${m.id}.md) | [data/posts/${m.id}.csv](data/posts/${m.id}.csv) |`)
  }
  L.push('', '## Limits', '')
  for (const l of limits) L.push(`- ${l}`)
  L.push('', '## Keeping it current', '')
  L.push(`The pages are generated and must not be edited by hand. \`${REFRESH}\` pulls a new snapshot into \`data/\` (it needs a free EGC Tracker key in the \`EGC_KEY\` environment variable; people who only read this folder never need one), and \`${SCRIPT}\` rewrites \`snapshot.json\` and every page from \`data/\`; \`${SCRIPT} --check\` fails when a page no longer matches the data.`)
  files.set('index.md', page('x-evidence', `A dated copy of the EGC Tracker dataset on how tech companies do on X, pulled ${pulled.pulledOn}: what it holds, where it came from, its limits and a map of every file.`, L.join('\n')))
}

// ---------------------------------------------------------------------------------------------
// Write or check
// ---------------------------------------------------------------------------------------------

const norm = (s) => s.replace(/\r\n/g, '\n')
const expected = new Set(files.keys())
const stale = existsSync(join(ROOT, 'markets')) ? readdirSync(join(ROOT, 'markets')).filter((f) => f.endsWith('.md') && !expected.has(`markets/${f}`)).map((f) => `markets/${f}`) : []

if (CHECK) {
  const bad = []
  for (const [rel, text] of files) {
    const p = join(ROOT, rel)
    if (!existsSync(p)) bad.push(`${rel}: missing`)
    else if (norm(readText(p)) !== text) bad.push(`${rel}: differs from what data/ produces`)
  }
  for (const rel of stale) bad.push(`${rel}: not produced by the current data`)
  if (bad.length) {
    for (const b of bad) console.error(b)
    console.error(`x-evidence-build --check failed: ${bad.length} file(s) out of date. Run node ${SCRIPT}.`)
    process.exit(1)
  }
  console.log(`x-evidence-build --check passed: ${files.size} generated files match the data of ${pulled.pulledOn}`)
} else {
  for (const rel of stale) rmSync(join(ROOT, rel))
  for (const [rel, text] of files) {
    const p = join(ROOT, rel)
    mkdirSync(dirname(p), { recursive: true })
    writeFileSync(p, text, 'utf8')
  }
  console.log(`x-evidence-build wrote ${files.size} files from the data of ${pulled.pulledOn}`)
}
