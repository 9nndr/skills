#!/usr/bin/env node
// app-quality audit: pemindai heuristik read-only, tanpa dependency, tanpa akses jaringan.
// Pemakaian:
//   node audit.mjs [root-project] [--profile app|game] [--json]
// Exit code 1 jika ada temuan FAIL, 0 jika tidak. Semua temuan wajib dikonfirmasi manual.
//
// File ini identik di skills/app-quality-standard/scripts dan skills/game-quality-standard/scripts.
// scripts/check-repo.mjs memastikan keduanya tidak berbeda.

import fs from 'node:fs'
import path from 'node:path'
import { execFileSync } from 'node:child_process'

const args = process.argv.slice(2)
const flag = (name) => args.includes(name)
const option = (name, fallback) => {
  const i = args.indexOf(name)
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback
}
const positional = args.filter((a, i) => !a.startsWith('--') && args[i - 1] !== '--profile')

const root = path.resolve(positional[0] ?? '.')
const profile = option('--profile', 'app')
const asJson = flag('--json')

if (!['app', 'game'].includes(profile)) {
  console.error(`audit: --profile harus "app" atau "game", bukan "${profile}".`)
  process.exit(2)
}
if (!fs.existsSync(root) || !fs.statSync(root).isDirectory()) {
  console.error(`audit: folder tidak ditemukan: ${root}`)
  process.exit(2)
}

const IGNORED_DIRS = new Set([
  'node_modules', '.git', 'dist', 'build', 'out', '.next', '.nuxt', '.svelte-kit', '.output',
  'coverage', 'vendor', '.venv', 'venv', '__pycache__', '.turbo', '.vercel', '.cache',
  'target', 'Library', 'Temp', '.godot', '.agents', '.claude', '.cursor',
])
const CODE_EXT = new Set([
  '.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx', '.vue', '.svelte', '.astro', '.html',
  '.py', '.php', '.rb', '.go', '.java', '.kt', '.dart', '.cs', '.gd', '.swift', '.rs',
])
const STYLE_EXT = new Set(['.css', '.scss', '.sass', '.less'])
const CONFIG_EXT = new Set(['.json', '.yml', '.yaml', '.toml', '.xml', '.properties', '.ini'])
const MAX_BYTES = 1024 * 1024
const MAX_FILES = 5000

const isTestFile = (rel) => /(^|[\\/])(__tests__|tests?|spec|e2e|fixtures?|mocks?)([\\/])|\.(test|spec)\.[a-z]+$/i.test(rel)
const isMinified = (name) => /\.min\.(js|css)$/i.test(name)
const isLockFile = (name) => /(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|composer\.lock|Gemfile\.lock|poetry\.lock)$/i.test(name)

function walk(dir, out = []) {
  let entries
  try {
    entries = fs.readdirSync(dir, { withFileTypes: true })
  } catch {
    return out
  }
  for (const e of entries) {
    if (out.length >= MAX_FILES) break
    const full = path.join(dir, e.name)
    if (e.isDirectory()) {
      if (!IGNORED_DIRS.has(e.name)) walk(full, out)
    } else if (e.isFile()) {
      out.push(full)
    }
  }
  return out
}

const findings = []
const add = (level, id, file, line, message) => findings.push({ level, id, file, line, message })

const SECRET_PATTERNS = [
  ['AWS access key', /\bAKIA[0-9A-Z]{16}\b/],
  ['Private key block', /-----BEGIN (RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----/],
  ['OpenAI/Anthropic key', /\bsk-(proj-|ant-)?[A-Za-z0-9_-]{20,}\b/],
  ['Stripe live key', /\b(sk|rk)_live_[A-Za-z0-9]{16,}\b/],
  ['GitHub token', /\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b/],
  ['Slack token', /\bxox[baprs]-[A-Za-z0-9-]{10,}\b/],
  ['Supabase service role / JWT', /\beyJhbGciOi[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\b/],
  [
    'Hardcoded credential',
    /\b(api[_-]?key|secret|client[_-]?secret|password|passwd|auth[_-]?token|access[_-]?token|private[_-]?key)\b["']?\s*[:=]\s*["'`][^"'`\s${}]{12,}["'`]/i,
  ],
]
// Google API key untuk Firebase web memang publik, jadi dilaporkan WARN bukan FAIL.
const GOOGLE_KEY = /\bAIza[0-9A-Za-z_-]{35}\b/
const PLACEHOLDER = /(your[_-]?|example|placeholder|changeme|dummy|xxx+|<[^>]+>|\*{4,}|process\.env|import\.meta\.env)/i

function scanSecrets(rel, lines) {
  lines.forEach((text, i) => {
    if (text.length > 2000) return
    for (const [label, re] of SECRET_PATTERNS) {
      const m = text.match(re)
      if (m && !PLACEHOLDER.test(m[0])) {
        add('FAIL', 'H1', rel, i + 1, `${label} terdeteksi. Pindahkan ke environment variable dan rotasi kuncinya.`)
        return
      }
    }
    if (GOOGLE_KEY.test(text)) {
      add('WARN', 'H1', rel, i + 1, 'Google API key. Aman hanya jika memang key publik (mis. Firebase web) dan dibatasi domain/API di Console.')
    }
  })
}

const SQL_CONCAT = [
  /`[^`]*\b(SELECT\s.+\sFROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM)\b[^`]*\$\{/i,
  /["'][^"']*\b(SELECT\s.+\sFROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM)\b[^"']*["']\s*\+\s*\w/i,
  /\bf["'][^"']*\b(SELECT\s.+\sFROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM)\b[^"']*\{/i,
]

// Isi string "..." dan '...' dikosongkan supaya teks UI/dokumentasi tidak dianggap kode.
// Template literal sengaja dibiarkan karena dipakai untuk mendeteksi SQL yang dirangkai.
const stripStrings = (text) => text.replace(/"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'/g, '""')

function scanCode(rel, ext, lines, ctx) {
  const test = isTestFile(rel)
  // CLI (berawalan shebang) memang mencetak ke terminal, jadi console.log bukan sisa debug.
  const isCli = (lines[0] ?? '').startsWith('#!')
  lines.forEach((text, i) => {
    const line = i + 1
    const trimmed = text.trim()
    if (trimmed.startsWith('//') || trimmed.startsWith('#') || trimmed.startsWith('*')) return
    const code = stripStrings(text)

    if (/\b(local|session)Storage\.setItem\(\s*["'`][^"'`]*(token|jwt|auth|session|access|refresh)[^"'`]*["'`]/i.test(text)) {
      add('FAIL', 'H3', rel, line, 'Token autentikasi disimpan di Web Storage. Gunakan cookie HttpOnly + Secure + SameSite.')
    }
    if (SQL_CONCAT.some((re) => re.test(text))) {
      add('FAIL', 'H2', rel, line, 'Query SQL dirangkai dari variabel. Pakai parameter ($1, ?) atau ORM. Abaikan jika nilainya konstanta internal.')
    }
    if (/\beval\s*\(|new\s+Function\s*\(/.test(code) && !test) {
      add('WARN', 'H2', rel, line, 'eval/new Function: rawan injeksi kode jika menerima input user.')
    }
    if (/dangerouslySetInnerHTML|\.innerHTML\s*=\s*(?!["'`]\s*["'`])[^;]*[\w)]/.test(text)) {
      add('WARN', 'H2', rel, line, 'HTML mentah disisipkan. Pastikan input sudah disanitasi (mis. DOMPurify) atau pakai textContent.')
    }
    if (/\bconsole\.(log|debug)\s*\(/.test(code) && !test && !isCli) {
      ctx.consoleLogs.push({ rel, line })
    }
    if (/process\.env\.|import\.meta\.env\.|os\.environ|getenv\(|Deno\.env/.test(text)) ctx.usesEnv = true

    if (profile === 'game') {
      if (/\bsetInterval\s*\(/.test(code)) {
        add('WARN', 'G1', rel, line, 'setInterval terdeteksi. Jika ini game loop, ganti dengan requestAnimationFrame + deltaTime.')
      }
      if (/devicePixelRatio/.test(code) && !/Math\.min\s*\([^)]*devicePixelRatio|devicePixelRatio[^;]*,\s*2\s*\)/.test(code)) {
        ctx.dprUnclamped.push({ rel, line })
      }
      if (/requestAnimationFrame/.test(text)) ctx.usesRaf = true
      if (/deltaTime|\bdt\b|delta\s*[=*]/.test(text)) ctx.usesDelta = true
      if (/visibilitychange|document\.hidden|onApplicationPause|OnApplicationFocus|NOTIFICATION_APPLICATION_FOCUS_OUT/.test(text)) ctx.handlesPause = true
      if (/getContext\(\s*["'](2d|webgl2?)["']|<canvas/i.test(text)) ctx.usesCanvas = true
    }
  })
}

function gitTracked(file) {
  try {
    const out = execFileSync('git', ['ls-files', '--error-unmatch', file], { cwd: root, stdio: ['ignore', 'pipe', 'ignore'] })
    return out.toString().trim().length > 0
  } catch {
    return false
  }
}

const ctx = {
  consoleLogs: [],
  dprUnclamped: [],
  usesEnv: false,
  usesRaf: false,
  usesDelta: false,
  handlesPause: false,
  usesCanvas: false,
  hasTouchActionNone: false,
}

const files = walk(root)
let scanned = 0

for (const full of files) {
  const rel = path.relative(root, full).split(path.sep).join('/')
  const name = path.basename(full)
  const ext = path.extname(name).toLowerCase()

  if (/^\.env(\.(?!example$|sample$|template$)[\w.-]+)?$/.test(name)) {
    if (gitTracked(rel)) add('FAIL', 'H1', rel, 0, 'File env ter-commit ke git. Hapus dari index (git rm --cached) dan rotasi semua secret di dalamnya.')
    continue
  }
  if (isMinified(name) || isLockFile(name)) continue
  const isCode = CODE_EXT.has(ext)
  const isStyle = STYLE_EXT.has(ext)
  const isConfig = CONFIG_EXT.has(ext)
  if (!isCode && !isStyle && !isConfig) continue

  let stat
  try {
    stat = fs.statSync(full)
  } catch {
    continue
  }
  if (stat.size > MAX_BYTES) continue

  const content = fs.readFileSync(full, 'utf8')
  // Jangan memindai salinan script ini sendiri: pola regex-nya akan terbaca sebagai temuan.
  if (content.startsWith('#!/usr/bin/env node\n// app-quality audit:') || content.startsWith('#!/usr/bin/env node\r\n// app-quality audit:')) continue
  const lines = content.split(/\r?\n/)
  scanned++

  if (!isTestFile(rel)) scanSecrets(rel, lines)
  if (isCode) scanCode(rel, ext, lines, ctx)
  if ((isStyle || ext === '.html' || ext === '.vue' || ext === '.svelte') && /touch-action\s*:\s*none/i.test(content)) {
    ctx.hasTouchActionNone = true
  }
  if (isCode && /touchAction\s*[:=]\s*["']none["']/.test(content)) ctx.hasTouchActionNone = true
}

if (ctx.consoleLogs.length > 0) {
  const sample = ctx.consoleLogs.slice(0, 5).map((c) => `${c.rel}:${c.line}`).join(', ')
  add('WARN', 'R-clean', ctx.consoleLogs[0].rel, ctx.consoleLogs[0].line,
    `${ctx.consoleLogs.length} console.log/debug di kode non-test (contoh: ${sample}). Hapus atau ganti dengan logger.`)
}
if (ctx.usesEnv && !['.env.example', '.env.sample', '.env.template'].some((f) => fs.existsSync(path.join(root, f)))) {
  add('WARN', 'R-env', '.env.example', 0, 'Kode membaca environment variable, tapi tidak ada .env.example di root.')
}
const gitignorePath = path.join(root, '.gitignore')
if (fs.existsSync(path.join(root, '.git'))) {
  const gi = fs.existsSync(gitignorePath) ? fs.readFileSync(gitignorePath, 'utf8') : ''
  if (!/^\s*\.env\b/m.test(gi) && !/^\s*\*\.env\b/m.test(gi)) {
    add('WARN', 'H1', '.gitignore', 0, '.gitignore tidak mengabaikan .env. Tambahkan baris ".env" dan ".env.*" (kecuali .env.example).')
  }
}

if (profile === 'game') {
  for (const d of ctx.dprUnclamped.slice(0, 3)) {
    add('WARN', 'R-dpr', d.rel, d.line, 'devicePixelRatio dipakai tanpa batas. Gunakan Math.min(window.devicePixelRatio || 1, 2).')
  }
  if (ctx.usesCanvas && !ctx.usesRaf) add('WARN', 'G1', '-', 0, 'Canvas terdeteksi tapi tidak ada requestAnimationFrame.')
  if (ctx.usesCanvas && !ctx.usesDelta) add('WARN', 'G1', '-', 0, 'Tidak ditemukan deltaTime/dt. Pastikan gerakan tidak berbasis frame mentah.')
  if (ctx.usesCanvas && !ctx.handlesPause) add('WARN', 'G2', '-', 0, 'Tidak ditemukan handler visibilitychange/blur untuk auto-pause.')
  if (ctx.usesCanvas && !ctx.hasTouchActionNone) add('WARN', 'G3', '-', 0, 'Tidak ditemukan touch-action: none. Wajib jika game ditargetkan ke mobile.')
}

const fails = findings.filter((f) => f.level === 'FAIL')
const warns = findings.filter((f) => f.level === 'WARN')

if (asJson) {
  console.log(JSON.stringify({ root, profile, scannedFiles: scanned, fail: fails.length, warn: warns.length, findings }, null, 2))
} else {
  console.log(`app-quality audit (${profile}) — ${root}`)
  console.log(`${scanned} file dipindai. ${fails.length} FAIL, ${warns.length} WARN.\n`)
  for (const f of [...fails, ...warns]) {
    const loc = f.line ? `${f.file}:${f.line}` : f.file
    console.log(`${f.level.padEnd(4)} ${f.id.padEnd(8)} ${loc}\n     ${f.message}`)
  }
  if (findings.length === 0) console.log('Tidak ada temuan heuristik. Delivery Gate tetap wajib dicek manual.')
  console.log('\nCatatan: ini pemindaian pola, bukan bukti aman. Konfirmasi setiap temuan dengan membaca kodenya.')
}

process.exit(fails.length > 0 ? 1 : 0)
