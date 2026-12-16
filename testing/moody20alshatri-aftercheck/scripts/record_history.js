#!/usr/bin/env node
/**
 * record_history.js
 *
 * Appends one entry to history.json after a verification run, so
 * find_impact.js (v2) can later compute hotspot scores — files that keep
 * showing up in regression checks, especially ones that have actually
 * failed before, get flagged as high priority automatically in future
 * runs even if the change looks small.
 *
 * Usage:
 *   node record_history.js \
 *     --changed "Controllers/OrderController.cs,pages/checkout.tsx" \
 *     --check "POST /api/orders:pass" \
 *     --check "/checkout page:pass" \
 *     --check "/admin/orders:fail" \
 *     --notes "NullReferenceException in OrderService.GetAll"
 *
 * Each --check is "label:pass" or "label:fail". Repeat --check for
 * multiple checks in the same run.
 *
 * History is stored at:
 *   .agents/skills/aftercheck/history.json
 * relative to the repo root, as a plain JSON array — safe to commit so
 * the whole team's history builds shared hotspot knowledge, or gitignore
 * it if you'd rather keep it local. Either is a reasonable choice; this
 * script doesn't decide that for you.
 */

const { execSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const REPO_ROOT = execSync("git rev-parse --show-toplevel").toString().trim();
const HISTORY_DIR = path.join(REPO_ROOT, ".agents/skills/aftercheck");
const HISTORY_PATH = path.join(HISTORY_DIR, "history.json");

function parseArgs() {
  const args = process.argv.slice(2);
  const out = { changed: [], checks: [] };
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--changed") out.changed = args[++i].split(",").map((s) => s.trim()).filter(Boolean);
    else if (a === "--check") out.checks.push(args[++i]);
    else if (a === "--notes") out.notes = args[++i];
  }
  return out;
}

function main() {
  const opts = parseArgs();
  if (opts.changed.length === 0) {
    console.error("Missing --changed (comma-separated list of changed files)");
    process.exit(2);
  }

  const checks = opts.checks.map((c) => {
    const idx = c.lastIndexOf(":");
    return { label: c.slice(0, idx), status: c.slice(idx + 1) };
  });

  const entry = {
    timestamp: new Date().toISOString(),
    changedFiles: opts.changed,
    checks,
    notes: opts.notes || undefined,
  };

  fs.mkdirSync(HISTORY_DIR, { recursive: true });
  let history = [];
  if (fs.existsSync(HISTORY_PATH)) {
    try {
      history = JSON.parse(fs.readFileSync(HISTORY_PATH, "utf8"));
    } catch (e) {
      console.error(`⚠️  Could not parse existing history.json (${e.message}) — starting a fresh one, old file kept as history.json.bak`);
      fs.copyFileSync(HISTORY_PATH, `${HISTORY_PATH}.bak`);
      history = [];
    }
  }

  history.push(entry);
  fs.writeFileSync(HISTORY_PATH, JSON.stringify(history, null, 2));

  const failed = checks.filter((c) => c.status === "fail").length;
  console.log(`✅ Recorded run: ${opts.changed.length} file(s), ${checks.length} check(s), ${failed} failed. History now has ${history.length} entries.`);
}

main();
