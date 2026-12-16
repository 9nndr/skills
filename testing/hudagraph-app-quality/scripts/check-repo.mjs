#!/usr/bin/env node
// Guardrail repo ini. Jalankan sebelum membuka PR:
//   node scripts/check-repo.mjs
// Tanpa dependency. Dipakai juga oleh .github/workflows/ci.yml.

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..')
const abs = (p) => path.join(root, p)
const read = (p) => fs.readFileSync(abs(p), 'utf8')
const exists = (p) => fs.existsSync(abs(p))

const SKILLS = fs
  .readdirSync(abs('skills'), { withFileTypes: true })
  .filter((e) => e.isDirectory())
  .map((e) => e.name)

const MANIFESTS = [
  'plugin.json',
  '.claude-plugin/plugin.json',
  '.claude-plugin/marketplace.json',
  '.codex-plugin/plugin.json',
  '.cursor-plugin/plugin.json',
  '.cursor-plugin/marketplace.json',
  '.agents/plugins/marketplace.json',
]

const DOCS = ['README.md', 'README.en.md', 'CONTRIBUTING.md', 'docs/INSTALL.md']

// Batas ukuran SKILL.md: skill ringkas adalah nilai jual utama repo ini.
const MAX_SKILL_BYTES = 12 * 1024

function frontmatter() {
  const errors = []
  for (const skill of SKILLS) {
    const file = `skills/${skill}/SKILL.md`
    if (!exists(file)) {
      errors.push(`${file} tidak ada`)
      continue
    }
    const text = read(file).replace(/\r\n/g, '\n')
    const m = text.match(/^---\n([\s\S]*?)\n---\n/)
    if (!m) {
      errors.push(`${file}: frontmatter YAML tidak ditemukan`)
      continue
    }
    const name = m[1].match(/^name:\s*(.+)$/m)?.[1]?.trim()
    if (name !== skill) errors.push(`${file}: name "${name}" harus sama dengan nama folder "${skill}"`)
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(skill)) errors.push(`${file}: nama folder harus lowercase-hyphenated`)
    if (!/^description:/m.test(m[1])) errors.push(`${file}: description wajib ada`)
  }
  return errors
}

function skillSize() {
  return SKILLS.flatMap((skill) => {
    const file = `skills/${skill}/SKILL.md`
    const size = fs.statSync(abs(file)).size
    return size > MAX_SKILL_BYTES
      ? [`${file}: ${size} byte, melebihi batas ${MAX_SKILL_BYTES}. Pindahkan detail ke references/.`]
      : []
  })
}

function deliveryGate() {
  const errors = []
  const expected = { 'app-quality-standard': 'H', 'game-quality-standard': 'G' }
  for (const [skill, prefix] of Object.entries(expected)) {
    const file = `skills/${skill}/SKILL.md`
    if (!exists(file)) continue
    const text = read(file)
    if (!/## \d+\. Delivery Gate/.test(text)) errors.push(`${file}: bagian Delivery Gate hilang`)
    for (let i = 1; i <= 7; i++) {
      if (!text.includes(`**${prefix}${i} `)) errors.push(`${file}: item Hard Gate ${prefix}${i} hilang`)
    }
  }
  return errors
}

// Script audit dikirim di kedua skill supaya tiap skill tetap mandiri saat dipasang terpisah.
function auditTwins() {
  const a = 'skills/app-quality-standard/scripts/audit.mjs'
  const b = 'skills/game-quality-standard/scripts/audit.mjs'
  if (!exists(a) || !exists(b)) return [`${a} dan ${b} wajib ada`]
  const norm = (p) => read(p).replace(/\r\n/g, '\n')
  return norm(a) === norm(b) ? [] : [`${b} berbeda dari ${a}. Salin ulang: cp ${a} ${b}`]
}

function auditRuns() {
  const errors = []
  const script = abs('skills/app-quality-standard/scripts/audit.mjs')
  try {
    const out = execFileSync(process.execPath, [script, root, '--json'], { encoding: 'utf8' })
    const json = JSON.parse(out)
    if (json.fail !== 0) errors.push(`audit.mjs menemukan ${json.fail} FAIL di repo ini sendiri`)
  } catch (e) {
    errors.push(`audit.mjs gagal dijalankan atau menemukan FAIL: ${e.message.split('\n')[0]}`)
  }
  return errors
}

function manifests() {
  const errors = []
  for (const file of MANIFESTS) {
    if (!exists(file)) {
      errors.push(`${file} tidak ada`)
      continue
    }
    try {
      JSON.parse(read(file))
    } catch (e) {
      errors.push(`${file}: JSON tidak valid (${e.message})`)
    }
  }
  return errors
}

function versions() {
  const files = ['plugin.json', '.claude-plugin/plugin.json', '.claude-plugin/marketplace.json', '.codex-plugin/plugin.json', '.cursor-plugin/plugin.json']
  const found = new Map()
  for (const file of files) {
    if (!exists(file)) continue
    const json = JSON.parse(read(file))
    const v = json.version ?? json.plugins?.[0]?.version
    if (v) found.set(file, v)
  }
  const unique = new Set(found.values())
  return unique.size <= 1
    ? []
    : [`versi tidak seragam: ${[...found].map(([f, v]) => `${f}=${v}`).join(', ')}`]
}

function manifestPaths() {
  const errors = []
  for (const file of ['plugin.json', '.codex-plugin/plugin.json', '.cursor-plugin/plugin.json', '.claude-plugin/plugin.json']) {
    if (!exists(file)) continue
    const json = JSON.parse(read(file))
    const paths = [json.skills, json.icon, json.logo, json.interface?.logo, json.interface?.composerIcon].flat().filter(Boolean)
    for (const p of paths) {
      if (typeof p === 'string' && !p.includes('${') && !exists(p)) errors.push(`${file}: path "${p}" tidak ada`)
    }
  }
  return errors
}

const slug = (heading) =>
  heading
    .trim()
    .toLowerCase()
    .replace(/<[^>]+>/g, '')
    .replace(/[^\p{L}\p{N}\s_-]/gu, '')
    .replace(/\s/g, '-')

function anchorsIn(text) {
  const anchors = new Set()
  const counts = new Map()
  for (const line of text.split(/\r?\n/)) {
    const m = line.match(/^#{1,6}\s+(.+?)\s*#*$/)
    if (!m) continue
    const base = slug(m[1])
    const n = counts.get(base) ?? 0
    counts.set(base, n + 1)
    anchors.add(n === 0 ? base : `${base}-${n}`)
  }
  return anchors
}

function docLinks() {
  const errors = []
  const files = [...DOCS, ...SKILLS.flatMap((s) => {
    const dir = `skills/${s}`
    const list = [`${dir}/SKILL.md`]
    for (const sub of ['references', 'examples']) {
      if (exists(`${dir}/${sub}`)) {
        for (const f of fs.readdirSync(abs(`${dir}/${sub}`))) if (f.endsWith('.md')) list.push(`${dir}/${sub}/${f}`)
      }
    }
    return list
  })]
  for (const file of files) {
    if (!exists(file)) continue
    const text = read(file).replace(/```[\s\S]*?```/g, '')
    const dir = path.dirname(file)
    for (const m of text.matchAll(/\]\(([^)\s]+)\)/g)) {
      const target = m[1]
      if (/^(https?:|mailto:|data:)/.test(target)) continue
      const [p, hash] = target.split('#')
      const resolved = p ? path.posix.normalize(path.posix.join(dir.split(path.sep).join('/'), p)) : file
      if (p && !exists(resolved)) {
        errors.push(`${file}: link ke "${target}" tidak ditemukan`)
        continue
      }
      if (hash && resolved.endsWith('.md') && !anchorsIn(read(resolved)).has(hash)) {
        errors.push(`${file}: anchor "#${hash}" tidak ada di ${resolved}`)
      }
    }
  }
  return errors
}

function noSecretsTracked() {
  try {
    const tracked = execFileSync('git', ['ls-files'], { cwd: root, encoding: 'utf8' }).split('\n')
    return tracked
      .filter((f) => /(^|\/)\.env(\.(?!example$)[\w.-]+)?$/.test(f) || /\.(pem|docx)$/i.test(f))
      .map((f) => `${f} ter-commit, padahal seharusnya di-ignore`)
  } catch {
    return []
  }
}

const CHECKS = [
  ['setiap skill punya frontmatter yang valid', frontmatter],
  ['setiap SKILL.md tetap ringkas (hemat token)', skillSize],
  ['setiap skill punya Delivery Gate lengkap', deliveryGate],
  ['salinan audit.mjs di kedua skill identik', auditTwins],
  ['audit.mjs jalan dan repo ini lolos audit sendiri', auditRuns],
  ['setiap manifest plugin adalah JSON valid', manifests],
  ['versi plugin seragam di semua manifest', versions],
  ['setiap path di manifest plugin ada', manifestPaths],
  ['setiap link relatif & anchor di dokumen valid', docLinks],
  ['tidak ada file rahasia/draft yang ter-commit', noSecretsTracked],
]

let failed = 0
for (const [label, check] of CHECKS) {
  const errors = check()
  if (errors.length === 0) {
    console.log(`ok   ${label}`)
  } else {
    failed++
    console.log(`FAIL ${label}`)
    for (const e of errors) console.log(`     - ${e}`)
  }
}
console.log(failed === 0 ? '\nSemua guardrail lolos.' : `\n${failed} guardrail gagal.`)
process.exit(failed === 0 ? 0 : 1)
