// Builds the desktop-feel site from the skills in this repo.
// Usage: node site/build.mjs   → writes site/dist/
// No dependencies. Reads skills/*/SKILL.md, RULES.md and site/content.json.

import fs from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"
import { execSync } from "node:child_process"
import { outdated } from "../scripts/sync-shared.mjs"

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..")
const SITE = path.join(ROOT, "site")
const OUT = path.join(SITE, "dist")
const read = (p) => fs.readFileSync(path.join(ROOT, p), "utf8")

const content = JSON.parse(read("site/content.json"))
const RULE_ID = /(?:DN|WC|DD|DK|NM|PC|WQ|DI)-\d\d/
const PREFIX_SKILL = {
  DN: "desktop-native", WC: "window-chrome", DD: "desktop-density", DK: "desktop-keyboard",
  NM: "native-menus", PC: "platform-conventions", WQ: "webview-quirks", DI: "desktop-integration",
}

// ---------- parsing ----------

function frontmatter(md) {
  const m = md.match(/^---\n([\s\S]*?)\n---\n/)
  const data = {}
  if (m) for (const line of m[1].split("\n")) {
    const i = line.indexOf(":")
    if (i > 0) data[line.slice(0, i).trim()] = line.slice(i + 1).trim()
  }
  return data
}

function splitRow(line) {
  return line.trim().replace(/^\|/, "").replace(/\|$/, "")
    .split(/(?<!\\)\|/).map((c) => c.trim().replace(/\\\|/g, "|"))
}

function tableAfter(md, heading) {
  const lines = md.split("\n")
  const start = lines.findIndex((l) => l.trim() === heading)
  if (start < 0) return []
  const rows = []
  let inTable = false
  for (const line of lines.slice(start + 1)) {
    if (line.startsWith("|")) { inTable = true; rows.push(splitRow(line)) }
    else if (inTable) break
  }
  return rows.slice(2) // drop header + separator
}

function ruleSections(md) {
  const lines = md.split("\n")
  const out = {}
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(new RegExp(`^#{2,3} (${RULE_ID.source}) (.+)$`))
    if (!m) continue
    const para = []
    for (let j = i + 1; j < lines.length; j++) {
      const l = lines[j]
      if (/^#{1,3} /.test(l)) break
      if (!l.trim()) { if (para.length) break; continue }
      if (l.startsWith("```") || l.startsWith("|") || /^\d+\. |^- /.test(l)) break
      para.push(l.trim())
    }
    out[m[1]] = { title: m[2], why: para.join(" ") }
  }
  return out
}

function rulesIndex() {
  const md = read("RULES.md")
  const rules = []
  for (const line of md.split("\n")) {
    if (!line.startsWith("| ")) continue
    const cells = splitRow(line)
    if (!RULE_ID.test(cells[0]) || cells[0].length !== 5) continue
    rules.push({ id: cells[0], rule: cells[1], detect: cells[2], verify: cells[3], severity: cells[4], skill: PREFIX_SKILL[cells[0].slice(0, 2)] })
  }
  return rules
}

// ---------- html helpers ----------

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;")

function inline(md, skillName) {
  const codes = []
  let s = esc(md).replace(/`([^`]+)`/g, (_, c) => `\u0000${codes.push(c) - 1}\u0000`)
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
  s = s.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, text, href) => {
    const url = /^https?:/.test(href) ? href : `${content.repo}/blob/main/skills/${skillName}/${href}`.replace(/\/\.\.\//g, "/")
    return `<a href="${url}">${text}</a>`
  })
  s = s.replace(new RegExp(`\\b(${RULE_ID.source})\\b`, "g"), (id) => `<a class="rid" href="{{root}}skills/${PREFIX_SKILL[id.slice(0, 2)]}/#${id.toLowerCase()}">${id}</a>`)
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${codes[i]}</code>`)
}

const verifyChips = (v) => v.split(/,| \+ /).map((x) => x.trim()).filter(Boolean)
  .map((x) => `<span class="chip${x === "code" ? " chip-code" : ""}">${esc(x)}</span>`).join("")

// ---------- thumbnails ----------

function thumb(kind) {
  const frame = `
    <rect class="t-win" x="44" y="28" width="232" height="124" rx="9"/>
    <path class="t-line" d="M44 50h232" />
    <circle class="t-dot" cx="58" cy="39" r="3.6"/><circle class="t-dot" cx="70" cy="39" r="3.6"/><circle class="t-dot" cx="82" cy="39" r="3.6"/>`
  const parts = {
    router: `
      <rect class="t-mute" x="64" y="70" width="70" height="10" rx="3"/>
      <path class="t-acc-s" d="M140 75h24M164 75c16 0 16-16 32-16h22M164 75h54M164 75c16 0 16 16 32 16h22" fill="none"/>
      <rect class="t-acc" x="222" y="53" width="36" height="12" rx="3"/><rect class="t-mute" x="222" y="69" width="36" height="12" rx="3"/><rect class="t-mute" x="222" y="85" width="36" height="12" rx="3"/>`,
    cursor: `
      <rect class="t-mute" x="64" y="68" width="96" height="9" rx="3"/><rect class="t-mute" x="64" y="84" width="72" height="9" rx="3"/>
      <rect class="t-btn" x="64" y="106" width="58" height="22" rx="5"/>
      <path class="t-cursor" d="M186 72v44l11-10 8 18 7-3-8-18h15z"/>`,
    window: `
      <circle cx="58" cy="39" r="3.6" fill="#ff5f57"/><circle cx="70" cy="39" r="3.6" fill="#febc2e"/><circle cx="82" cy="39" r="3.6" fill="#28c840"/>
      <rect class="t-side" x="44" y="50" width="62" height="102"/>
      <path class="t-acc-s" d="M230 39h8M248 35v8M266 35l8 8M274 35l-8 8" fill="none"/>
      <rect class="t-mute" x="120" y="66" width="120" height="9" rx="3"/><rect class="t-mute" x="120" y="82" width="88" height="9" rx="3"/>`,
    menu: `
      <rect class="t-menu" x="120" y="58" width="112" height="86" rx="7"/>
      <rect class="t-mute" x="132" y="68" width="60" height="8" rx="3"/>
      <rect class="t-acc" x="126" y="82" width="100" height="16" rx="4"/>
      <rect class="t-mute" x="132" y="106" width="70" height="8" rx="3"/>
      <path class="t-line" d="M128 121h96"/>
      <rect class="t-mute" x="132" y="128" width="52" height="8" rx="3"/>`,
    dock: `
      <rect class="t-mute" x="64" y="66" width="110" height="9" rx="3"/><rect class="t-mute" x="64" y="82" width="80" height="9" rx="3"/>
      <rect class="t-menu" x="92" y="114" width="136" height="30" rx="8"/>
      <rect class="t-btn" x="102" y="120" width="18" height="18" rx="5"/><rect class="t-acc" x="128" y="120" width="18" height="18" rx="5"/><rect class="t-btn" x="154" y="120" width="18" height="18" rx="5"/><rect class="t-btn" x="180" y="120" width="18" height="18" rx="5"/>
      <circle cx="146" cy="120" r="6" fill="#ff453a"/>`,
    density: `
      <rect class="t-ghost" x="64" y="64" width="110" height="34" rx="12"/>
      <rect class="t-ghost" x="64" y="106" width="150" height="34" rx="12"/>
      <rect class="t-acc" x="190" y="66" width="70" height="14" rx="4"/>
      <rect class="t-mute" x="190" y="86" width="70" height="10" rx="3"/><rect class="t-mute" x="190" y="102" width="70" height="10" rx="3"/><rect class="t-mute" x="190" y="118" width="70" height="10" rx="3"/>`,
    keyboard: `
      <rect class="t-key" x="96" y="72" width="54" height="54" rx="9"/><rect class="t-key" x="160" y="72" width="54" height="54" rx="9"/>
      <text class="t-glyph" x="123" y="108" text-anchor="middle">⌘</text><text class="t-glyph" x="187" y="108" text-anchor="middle">K</text>`,
    review: `
      <rect class="t-mute" x="64" y="66" width="130" height="9" rx="3"/><rect class="t-mute" x="64" y="88" width="110" height="9" rx="3"/><rect class="t-mute" x="64" y="110" width="140" height="9" rx="3"/>
      <path class="t-ok" d="M222 70l5 5 9-9" fill="none"/><path class="t-bad" d="M223 87l11 11M234 87l-11 11" fill="none"/><path class="t-ok" d="M222 114l5 5 9-9" fill="none"/>`,
    audit: `
      <rect class="t-mute" x="64" y="64" width="120" height="9" rx="3"/><rect class="t-mute" x="64" y="82" width="96" height="9" rx="3"/><rect class="t-mute" x="64" y="100" width="128" height="9" rx="3"/><rect class="t-mute" x="64" y="118" width="80" height="9" rx="3"/>
      <circle class="t-acc-s" cx="214" cy="96" r="22" fill="none"/><path class="t-acc-s" d="M230 112l16 16" fill="none"/>`,
    platforms: `
      <rect class="t-menu" x="62" y="66" width="60" height="44" rx="6"/><circle cx="70" cy="73" r="2.4" fill="#ff5f57"/><circle cx="78" cy="73" r="2.4" fill="#febc2e"/><circle cx="86" cy="73" r="2.4" fill="#28c840"/>
      <rect class="t-menu" x="130" y="66" width="60" height="44" rx="4"/><path class="t-line" d="M168 73h4M178 70v6M184 70l5 5M189 70l-5 5"/>
      <rect class="t-menu" x="198" y="66" width="60" height="44" rx="6"/><circle class="t-dot" cx="248" cy="73" r="2.4"/><circle class="t-dot" cx="240" cy="73" r="2.4"/>
      <rect class="t-mute" x="62" y="122" width="196" height="9" rx="3"/>`,
    engines: `
      <rect class="t-acc" x="62" y="70" width="58" height="24" rx="6"/><rect class="t-btn" x="131" y="70" width="58" height="24" rx="6"/><rect class="t-btn" x="200" y="70" width="58" height="24" rx="6"/>
      <text class="t-tag t-tag-on" x="91" y="86" text-anchor="middle">WK</text><text class="t-tag" x="160" y="86" text-anchor="middle">WV2</text><text class="t-tag" x="229" y="86" text-anchor="middle">GTK</text>
      <rect class="t-mute" x="62" y="108" width="196" height="9" rx="3"/><rect class="t-mute" x="62" y="124" width="150" height="9" rx="3"/>`,
  }
  const lights = kind === "window" ? "" : frame
  const base = kind === "window" ? `<rect class="t-win" x="44" y="28" width="232" height="124" rx="9"/><path class="t-line" d="M44 50h232"/>` : ""
  return `<svg class="thumb-svg" viewBox="0 0 320 180" aria-hidden="true"><g class="thumb-art" transform="translate(84 46.8) scale(0.475)">${base}${lights}${parts[kind] || ""}</g></svg>`
}

// ---------- data ----------

const skillsData = []
// Installed skills carry copies of shared files; a stale copy would ship wrong rules.
const stale = outdated()
if (stale.length) throw new Error(`Shared skill files are out of date. Run node scripts/sync-shared.mjs:\n  ${stale.join("\n  ")}`)

const allRules = rulesIndex()
for (const r of allRules) if (!["High", "Medium", "Low"].includes(r.severity)) throw new Error(`Missing severity for ${r.id} in RULES.md`)

// Skill names end up in URLs and attributes unescaped; only allow folder-safe names.
const SAFE_NAME = /^[a-z0-9-]+$/
for (const name of [...content.groups.flatMap((g) => g.skills), ...Object.values(content.skills).flatMap((s) => s.pairs)]) {
  if (!SAFE_NAME.test(name)) throw new Error(`Unsafe skill name in site/content.json: ${JSON.stringify(name)}`)
}

for (const group of content.groups) for (const name of group.skills) {
  const md = read(`skills/${name}/SKILL.md`)
  skillsData.push({
    name, group: group.title, ...content.skills[name],
    description: frontmatter(md).description,
    symptoms: tableAfter(md, "## The Symptom Table"),
    situations: tableAfter(md, "## Common situations"),
    sections: ruleSections(md),
    rules: allRules.filter((r) => r.skill === name),
  })
}
const byName = Object.fromEntries(skillsData.map((s) => [s.name, s]))

function lastUpdated() {
  let date = new Date()
  try {
    const out = execSync("git log -1 --format=%cI", { cwd: ROOT, stdio: ["ignore", "pipe", "ignore"] }).toString().trim()
    if (out) date = new Date(out)
  } catch {}
  return date.toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })
}
const UPDATED = lastUpdated()

// ---------- partials ----------

const COPY_ICON = `<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="5" y="5" width="8.5" height="8.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M10.5 3.5V3A1.5 1.5 0 0 0 9 1.5H4A1.5 1.5 0 0 0 2.5 3v5A1.5 1.5 0 0 0 4 9.5h.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>`

function sidebar(root, active) {
  const link = (href, label, key) =>
    `<a class="nav-link${active === key ? " is-active" : ""}" href="${href}"${active === key ? ' aria-current="page"' : ""}>${esc(label)}</a>`
  return `
  <aside class="sidebar" id="sidebar">
    <nav aria-label="Skills">
      <div class="nav-section"><p class="nav-group">Get started</p>${link(root, "Overview", "home")}${link(`${root}rules/`, "All rules", "rules")}</div>
      ${content.groups.map((g) => `<div class="nav-section"><p class="nav-group">${esc(g.title)}</p>${g.skills.map((n) => link(`${root}skills/${n}/`, byName[n].title, n)).join("")}</div>`).join("")}
    </nav>
  </aside>`
}

function searchIndex(root) {
  return JSON.stringify([
    ...skillsData.map((s) => ({ t: s.title, d: s.short, k: "Skill", u: `${root}skills/${s.name}/` })),
    ...allRules.map((r) => ({ t: `${r.id} ${r.rule}`, d: byName[r.skill].title, k: "Rule", u: `${root}skills/${r.skill}/#${r.id.toLowerCase()}` })),
  ]).replace(/</g, "\\u003c")
}

const installBlock = (cmd) =>
  `<div class="install"><code><span class="prompt" aria-hidden="true">$</span>${esc(cmd)}</code><button type="button" class="copy" data-copy="${esc(cmd)}" aria-label="Copy install command">[copy]</button></div>`

const card = (s, root) => `
  <a class="card" href="${root}skills/${s.name}/">
    <span class="thumb">${thumb(s.thumb)}</span>
    <span class="card-body"><span class="card-title">${esc(s.title)}</span><span class="card-text">${esc(s.tagline)}</span></span>
  </a>`

const pairItem = (s, root) => `
  <a class="pair" href="${root}skills/${s.name}/">
    <span class="thumb thumb-xs">${thumb(s.thumb)}</span>
    <span><span class="pair-title">${esc(s.title)}</span><span class="pair-text">${esc(s.short)}</span></span>
  </a>`

function page({ title, description, root, active, body }) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(description)}">
<meta name="color-scheme" content="light dark">
<script>try{var t=localStorage.getItem("df-theme");if(t)document.documentElement.dataset.theme=t}catch(e){}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400..700&family=Geist+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="${root}assets/style.css">
<link rel="icon" href="${root}assets/icon.svg" type="image/svg+xml">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="brand" href="${root}" aria-label="desktop-feel overview"><img src="${root}assets/icon.svg" alt="" width="34" height="34"></a>
  <button class="menu-btn" type="button" aria-controls="sidebar" aria-expanded="false">Menu</button>
  <div class="topbar-actions">
    <button class="icon-btn" type="button" id="theme-toggle" aria-label="Switch color theme">
      <svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true"><path d="M10 3a7 7 0 1 0 0 14V3z" fill="currentColor"/><circle cx="10" cy="10" r="6.25" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
    </button>
    <button class="search-btn" type="button" id="search-open"><svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true"><circle cx="9" cy="9" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13 13l4 4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><span>Search</span><kbd data-mod-label>⌘K</kbd></button>
    <a class="cta" href="${content.repo}">GitHub</a>
  </div>
</header>
<div class="shell">
${sidebar(root, active)}
<main id="main" class="main">
<div class="container">
${body.replace(/\{\{root\}\}/g, root)}
<footer class="footer">
  <p>MIT licensed. The skill format follows <a href="https://github.com/emilkowalski/skills">Emil Kowalski's skills</a>.</p>
</footer>
</div>
</main>
</div>
<div class="search" id="search" hidden>
  <div class="search-panel" role="dialog" aria-modal="true" aria-label="Search skills and rules">
    <input id="search-input" type="search" placeholder="Search skills and rules" autocomplete="off" spellcheck="false" aria-controls="search-results">
    <ul id="search-results" role="listbox" aria-label="Results"></ul>
    <p class="search-empty" hidden>No skill or rule matches. Try a symptom, like “cursor” or “title bar”.</p>
  </div>
</div>
<script type="application/json" id="search-data">${searchIndex(root)}</script>
<script src="${root}assets/app.js" defer></script>
</body>
</html>`
}

// ---------- pages ----------

function home() {
  const root = "./"
  const prompts = skillsData.flatMap((s) => s.prompts.map((p) => ({ text: p.replace(/^\/\S+ /, ""), s })))
  const ticker = prompts.map(({ text, s }) => `<li>&gt; ${esc(text)} <span>→ /${esc(s.name)}</span></li>`).join("")
  const body = `
<section class="hero hero-home">
  <div class="hero-text">
    <p class="meta">Last updated ${UPDATED}</p>
    <h1>Skills for Desktop Apps That Feel Native</h1>
    <p class="lede">For Tauri and Electron apps that still feel like websites. Your agent finds the small tells, like a hand cursor on every button or “Reload” in the right-click menu, and fixes them the way each OS expects.</p>
    ${installBlock(content.install)}
    <dl class="stats">
      <div><dt>${skillsData.length}</dt><dd>Skills</dd></div>
      <div><dt>${allRules.length}</dt><dd>Rules</dd></div>
      <div><dt>3</dt><dd>Platforms</dd></div>
    </dl>
  </div>
  <div class="ticker" aria-hidden="true"><ul>${ticker}${ticker}</ul></div>
</section>


<section class="section" aria-labelledby="skills-heading">
  <h2 id="skills-heading">Available skills <span class="count">${skillsData.length}</span></h2>
  <p class="section-text">Ordered in the way you’d reach for them in an actual project.</p>
  ${content.groups.map((g, i) => `
  <div class="group">
    <div class="group-head">
      <p class="meta">${String(i + 1).padStart(2, "0")}</p>
      <h3>${esc(g.title)}</h3>
      <p>${esc(g.description)}</p>
    </div>
    <div class="cards">${g.skills.map((n) => card(byName[n], root)).join("")}</div>
  </div>`).join("")}
</section>`
  return page({ title: "desktop-feel: skills for web-built desktop apps", description: "Agent skills that make Tauri and Electron apps stop feeling like websites.", root, active: "home", body })
}

function skillPage(s, i) {
  const root = "../../"
  const prev = skillsData[i - 1], next = skillsData[i + 1]
  const fixes = (s.symptoms.length ? s.symptoms : s.situations).map(([problem, solution, rule]) =>
    `<li><span class="li-strong">${inline(problem, s.name)}.</span> ${inline(solution, s.name)}${rule ? ` <span class="li-rule">${inline(rule, s.name)}</span>` : ""}</li>`).join("")
  const rules = s.rules.length ? `
    <section class="block">
      <h2>Rules</h2>
      <p class="block-text">Each rule has a stable ID. Review and audit output link back here.</p>
      <div class="rules">
        ${s.rules.map((r) => {
          const sec = s.sections[r.id] || {}
          return `
        <article class="rule" id="${r.id.toLowerCase()}">
          <h3><a class="rule-id" href="#${r.id.toLowerCase()}">${r.id}</a><span>${inline(sec.title || r.rule, s.name)}</span></h3>
          <p>${inline(sec.why || `${r.rule}.`, s.name)}</p>
          <dl class="rule-meta"><div><dt>Look for</dt><dd>${inline(r.detect, s.name)}</dd></div><div><dt>Verify on</dt><dd>${verifyChips(r.verify)}</dd></div><div><dt>Severity</dt><dd>${r.severity}</dd></div></dl>
        </article>`
        }).join("")}
      </div>
    </section>` : ""
  const body = `
<section class="hero hero-skill">
  <div class="hero-text">
    <p class="meta">/${esc(s.name)}</p>
    <h1>${esc(s.title)}</h1>
    <p class="lede">${esc(s.tagline)}</p>
    ${installBlock(`${content.install} --skill ${s.name}`)}
    <p class="meta meta-after">Tauri, Electron · ${s.rules.length ? `${s.rules.length} rules` : "Router"} · Updated ${UPDATED}</p>
  </div>
  <div class="hero-art"><span class="thumb thumb-lg">${thumb(s.thumb)}</span></div>
</section>

<div class="skill-body">
  <div class="skill-main">
    <section class="block">
      <h2>${s.symptoms.length ? "What it does" : "Common situations"}</h2>
      <ul class="dash-list">${fixes}</ul>
    </section>
    <section class="block">
      <h2>When to use it</h2>
      <p class="block-text">${esc(s.when)}</p>
    </section>
    <section class="block">
      <h2>Example prompts</h2>
      <p class="block-text">You don’t need special wording. Describe the problem the way you’d describe it to a teammate.</p>
      <ul class="prompts">${s.prompts.map((p) => `<li><code>${esc(p)}</code><button type="button" class="copy" data-copy="${esc(p)}" aria-label="Copy prompt">[copy]</button></li>`).join("")}</ul>
    </section>
    ${rules}
    <p class="source"><a href="${content.repo}/blob/main/skills/${s.name}/SKILL.md">Read the full skill on GitHub</a></p>
    <nav class="pager" aria-label="Skill pages">
      ${prev ? `<a href="${root}skills/${prev.name}/"><span>Previous</span>← ${esc(prev.title)}</a>` : "<span></span>"}
      ${next ? `<a class="pager-next" href="${root}skills/${next.name}/"><span>Next</span>${esc(next.title)} →</a>` : "<span></span>"}
    </nav>
  </div>
  <aside class="skill-rail">
    <p class="rail-label">Pairs with</p>
    <div class="pairs">${s.pairs.map((n) => pairItem(byName[n], root)).join("")}</div>
    <p class="rail-label rail-sep">Invoke with</p>
    <div class="invoke"><code>/${esc(s.name)}</code><button type="button" class="copy copy-icon" data-copy="/${esc(s.name)}" aria-label="Copy /${esc(s.name)}">${COPY_ICON}</button></div>
  </aside>
</div>`
  return page({ title: `/${s.name} skill · desktop-feel`, description: s.tagline, root, active: s.name, body })
}

function rulesPage() {
  const root = "../"
  const body = `
<section class="hero">
  <div class="hero-text">
    <p class="meta">/rules</p>
    <h1>All rules</h1>
    <p class="lede">${allRules.length} rules across ${new Set(allRules.map((r) => r.skill)).size} skills. Each one says what to look for in code and where it can be verified.</p>
    <label class="filter"><span class="visually-hidden">Filter rules</span><input type="search" id="rule-filter" placeholder="Filter by ID, symptom or platform" autocomplete="off" spellcheck="false"></label>
  </div>
</section>
<div class="table-wrap">
<table class="rules-table" id="rules-table">
  <thead><tr><th scope="col">Rule</th><th scope="col">What it checks</th><th scope="col">Look for</th><th scope="col">Verify on</th><th scope="col">Severity</th></tr></thead>
  <tbody>
  ${allRules.map((r) => `<tr><td><a class="rule-id" href="${root}skills/${r.skill}/#${r.id.toLowerCase()}">${r.id}</a></td><td>${inline(r.rule, r.skill)}</td><td>${inline(r.detect, r.skill)}</td><td>${verifyChips(r.verify)}</td><td>${r.severity}</td></tr>`).join("")}
  </tbody>
</table>
</div>
<p class="search-empty" id="rule-empty" hidden>No rule matches that filter.</p>`
  return page({ title: "All rules · desktop-feel", description: "Every desktop-feel rule with what to look for and where to verify it.", root, active: "rules", body })
}

// ---------- write ----------

fs.rmSync(OUT, { recursive: true, force: true })
fs.mkdirSync(path.join(OUT, "assets"), { recursive: true })
for (const f of fs.readdirSync(path.join(SITE, "assets"))) fs.copyFileSync(path.join(SITE, "assets", f), path.join(OUT, "assets", f))
fs.writeFileSync(path.join(OUT, "index.html"), home())
fs.mkdirSync(path.join(OUT, "rules"), { recursive: true })
fs.writeFileSync(path.join(OUT, "rules", "index.html"), rulesPage())
skillsData.forEach((s, i) => {
  fs.mkdirSync(path.join(OUT, "skills", s.name), { recursive: true })
  fs.writeFileSync(path.join(OUT, "skills", s.name, "index.html"), skillPage(s, i))
})
console.log(`Built ${skillsData.length} skill pages and ${allRules.length} rules into ${path.relative(ROOT, OUT)}/`)
