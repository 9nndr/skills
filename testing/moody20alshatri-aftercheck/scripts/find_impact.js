#!/usr/bin/env node
/**
 * find_impact.js  (v2 — DI-aware, confidence-scored, hotspot-aware)
 *
 * Deterministic helper for the "aftercheck" skill.
 *
 * What it does:
 *   1. Finds files changed vs a base git ref (default: last commit, or
 *      uncommitted working-tree changes if there are any).
 *   2. For each changed file, extracts symbols using regex heuristics:
 *        - C# (.cs): public/protected classes (+ the interfaces they
 *                     implement, e.g. "class OrderService : IOrderService"),
 *                     public/protected methods.
 *        - TS/TSX:   exported functions, consts, classes, default exports,
 *                     Next.js page/route files.
 *   3. Searches the rest of the repo for references to each symbol,
 *      INCLUDING the interface name (so DI-resolved usages like
 *      `IOrderService` constructor params are caught, not just direct
 *      `OrderService` references).
 *   4. Assigns each symbol a confidence level (high/medium/low) based on
 *      how likely the text match is to be a real reference vs. a
 *      generic-name false positive.
 *   5. If a history.json (written by record_history.js) exists, attaches
 *      a "hotspot" score to each changed file — how often it has shown up
 *      in past regression runs, especially past failures.
 *
 * This is still a heuristic (regex + text search), not a real call graph.
 * It WILL still miss dynamic calls, reflection, and non-conventional DI
 * patterns. It is meant to narrow down where a human/agent should look
 * and how much to trust each finding — not to replace judgment.
 *
 * Usage:
 *   node find_impact.js [baseRef]
 */

const { execSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const REPO_ROOT = execSync("git rev-parse --show-toplevel").toString().trim();
const baseRef = process.argv[2] || null;
const HISTORY_PATH = path.join(REPO_ROOT, ".agents/skills/aftercheck/history.json");

const EXCLUDED_DIRS = new Set([
  "node_modules", "bin", "obj", ".git", ".next", "dist", "build", ".vs",
]);

// Generic names that tend to produce noisy false-positive matches when
// searched for across a whole codebase. Not exhaustive — just enough to
// downgrade confidence rather than hide the result entirely.
const GENERIC_NAMES = new Set([
  "id", "name", "data", "type", "value", "get", "set", "create", "update",
  "delete", "list", "item", "result", "response", "request", "model",
  "service", "controller", "handler", "manager", "base", "index", "main",
  "run", "execute", "process", "handle", "init", "load", "save",
]);

function getChangedFiles() {
  let out;
  if (baseRef) {
    out = execSync(`git diff --name-only ${baseRef}...HEAD`, { cwd: REPO_ROOT }).toString();
  } else {
    const unstaged = execSync("git diff --name-only", { cwd: REPO_ROOT }).toString();
    const staged = execSync("git diff --cached --name-only", { cwd: REPO_ROOT }).toString();
    out = (unstaged + "\n" + staged).trim();
    if (!out.trim()) {
      out = execSync("git diff --name-only HEAD~1...HEAD", { cwd: REPO_ROOT }).toString();
    }
  }
  return out
    .split("\n")
    .map((f) => f.trim())
    .filter((f) => f && (f.endsWith(".cs") || f.endsWith(".ts") || f.endsWith(".tsx")))
    .filter((f) => fs.existsSync(path.join(REPO_ROOT, f)));
}

/**
 * C# extraction: classes (+ any ISomething interfaces they declare),
 * and public/protected methods. Interfaces are emitted as their own
 * symbol entries of type "interface" so DI-based usages get searched too.
 */
function extractSymbolsFromCs(content) {
  const symbols = []; // { name, kind: 'class'|'interface'|'method', implementsOf?: string }

  for (const m of content.matchAll(
    /\b(?:public|protected)\s+(?:partial\s+)?class\s+(\w+)(?:\s*:\s*([\w,\s<>]+))?/g
  )) {
    const className = m[1];
    symbols.push({ name: className, kind: "class" });

    const baseList = m[2];
    if (baseList) {
      for (const rawBase of baseList.split(",").map((s) => s.trim())) {
        const baseName = rawBase.split("<")[0].trim(); // strip generics like IRepo<Order>
        // Convention: interfaces start with capital I followed by another capital/letter
        if (/^I[A-Z]\w*$/.test(baseName)) {
          symbols.push({ name: baseName, kind: "interface", implementsOf: className });
        }
      }
    }
  }

  for (const m of content.matchAll(
    /\b(?:public|protected)\s+(?:static\s+)?(?:async\s+)?[\w<>\[\],\s]+\s+(\w+)\s*\(/g
  )) {
    const name = m[1];
    if (!["if", "for", "foreach", "while", "switch", "using", "catch"].includes(name)) {
      symbols.push({ name, kind: "method" });
    }
  }

  // de-dupe by name+kind
  const seen = new Set();
  return symbols.filter((s) => {
    const key = `${s.kind}:${s.name}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function extractSymbolsFromTs(content, filePath) {
  const symbols = [];
  for (const m of content.matchAll(/export\s+(?:default\s+)?(?:async\s+)?function\s+(\w+)/g))
    symbols.push({ name: m[1], kind: "function" });
  for (const m of content.matchAll(/export\s+(?:const|class)\s+(\w+)/g))
    symbols.push({ name: m[1], kind: "export" });
  for (const m of content.matchAll(/export\s+default\s+(\w+)/g))
    symbols.push({ name: m[1], kind: "default-export" });

  if (/[\\/](pages|app)[\\/].*\.(tsx?|jsx?)$/.test(filePath)) {
    symbols.push({ name: `__ROUTE__:${filePath}`, kind: "route" });
  }
  return symbols;
}

function searchRepoFor(symbolName, excludeFile) {
  if (symbolName.startsWith("__ROUTE__")) return [];
  const pattern = symbolName.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  let raw;
  try {
    raw = execSync(
      `grep -rl --include=*.cs --include=*.ts --include=*.tsx -w "${pattern}" .`,
      { cwd: REPO_ROOT, maxBuffer: 1024 * 1024 * 20 }
    ).toString();
  } catch (e) {
    raw = e.stdout ? e.stdout.toString() : "";
  }
  return raw
    .split("\n")
    .map((f) => f.replace(/^\.\//, "").trim())
    .filter((f) => f && !excludeFile.endsWith(f) && ![...EXCLUDED_DIRS].some((d) => f.includes(`${d}/`)));
}

/**
 * Confidence heuristic:
 *  - interface matches (DI-style) with few hits         -> high (very specific, deliberate signal)
 *  - class/function name, not generic, few hits          -> high
 *  - name is short (<=3 chars) or in GENERIC_NAMES list   -> low (likely false positives)
 *  - reference count is very large (>10 files)            -> low (probably a common utility name)
 *  - otherwise                                            -> medium
 */
function scoreConfidence(symbol, referencedIn) {
  const lowerName = symbol.name.toLowerCase();
  if (symbol.name.length <= 3 || GENERIC_NAMES.has(lowerName)) return "low";
  if (referencedIn.length > 10) return "low";
  if (symbol.kind === "interface") return "high";
  if (referencedIn.length === 0) return "n/a"; // nothing to be confident about
  if (referencedIn.length <= 3) return "high";
  return "medium";
}

function loadHotspots() {
  if (!fs.existsSync(HISTORY_PATH)) return {};
  let history;
  try {
    history = JSON.parse(fs.readFileSync(HISTORY_PATH, "utf8"));
  } catch (e) {
    return {};
  }
  const scores = {}; // file -> { timesChanged, timesFailed }
  for (const entry of history) {
    const failed = (entry.checks || []).some((c) => c.status === "fail");
    for (const file of entry.changedFiles || []) {
      if (!scores[file]) scores[file] = { timesChanged: 0, timesFailed: 0 };
      scores[file].timesChanged += 1;
      if (failed) scores[file].timesFailed += 1;
    }
  }
  return scores;
}

function main() {
  const changed = getChangedFiles();
  if (changed.length === 0) {
    console.log(JSON.stringify({ changedFiles: [], note: "No changed .cs/.ts/.tsx files detected." }, null, 2));
    return;
  }

  const hotspots = loadHotspots();

  const report = [];
  for (const file of changed) {
    const fullPath = path.join(REPO_ROOT, file);
    const content = fs.readFileSync(fullPath, "utf8");
    const symbols = file.endsWith(".cs")
      ? extractSymbolsFromCs(content)
      : extractSymbolsFromTs(content, file);

    const symbolReport = symbols.map((sym) => {
      const referencedIn = searchRepoFor(sym.name, file);
      return {
        name: sym.name,
        kind: sym.kind,
        implementsOf: sym.implementsOf,
        referencedIn,
        confidence: scoreConfidence(sym, referencedIn),
      };
    });

    const hotspot = hotspots[file] || null;

    report.push({
      changedFile: file,
      hotspot: hotspot
        ? {
            timesChanged: hotspot.timesChanged,
            timesFailed: hotspot.timesFailed,
            note:
              hotspot.timesFailed > 0
                ? `⚠️ This file has been linked to ${hotspot.timesFailed} past regression(s) — treat as high priority even for small changes.`
                : `Changed ${hotspot.timesChanged} time(s) before with no recorded regressions.`,
          }
        : null,
      symbols: symbolReport,
    });
  }

  console.log(JSON.stringify({ changedFiles: changed, impact: report }, null, 2));
}

main();
