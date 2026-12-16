// Copies shared files into every skill folder that needs them.
// `npx skills add` installs each skills/<name>/ folder on its own, so a skill
// can't link to the repo root or to another skill. Edit the source, then run:
//   node scripts/sync-shared.mjs          write the copies
//   node scripts/sync-shared.mjs --check  fail if a copy is out of date

import fs from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..")

export const SHARED = [
  { from: "RULES.md", to: ["skills/audit-desktop-feel/RULES.md", "skills/review-desktop-ui/RULES.md"] },
  { from: "skills/desktop-native/RECIPES.md", to: ["skills/audit-desktop-feel/RECIPES.md"] },
  { from: "skills/desktop-native/DIAGNOSE.md", to: ["skills/webview-quirks/DIAGNOSE.md", "skills/review-desktop-ui/DIAGNOSE.md"] },
]

export function expected(from) {
  const body = fs.readFileSync(path.join(ROOT, from), "utf8")
  return `<!-- Copied from ${from} by scripts/sync-shared.mjs. Edit the source, not this file. -->\n\n${body}`
}

export function outdated() {
  const stale = []
  for (const { from, to } of SHARED) {
    const want = expected(from)
    for (const target of to) {
      const file = path.join(ROOT, target)
      if (!fs.existsSync(file) || fs.readFileSync(file, "utf8") !== want) stale.push(target)
    }
  }
  return stale
}

if (import.meta.url === `file://${process.argv[1]}`) {
  if (process.argv.includes("--check")) {
    const stale = outdated()
    if (stale.length) {
      console.error(`Out of date, run node scripts/sync-shared.mjs:\n  ${stale.join("\n  ")}`)
      process.exit(1)
    }
    console.log("Shared files are in sync.")
  } else {
    for (const { from, to } of SHARED) for (const target of to) fs.writeFileSync(path.join(ROOT, target), expected(from))
    console.log(`Synced ${SHARED.reduce((n, s) => n + s.to.length, 0)} files.`)
  }
}
