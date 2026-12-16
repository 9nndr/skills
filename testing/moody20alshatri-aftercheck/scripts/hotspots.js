#!/usr/bin/env node
/**
 * hotspots.js
 *
 * Reads history.json (built by record_history.js) and prints a ranked
 * list of files most often implicated in changes and, more importantly,
 * in past regressions. Useful to run once at the start of a work session
 * ("what parts of this codebase are historically risky?") independent of
 * any single diff.
 *
 * Usage:
 *   node hotspots.js [--top 10]
 */

const { execSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const REPO_ROOT = execSync("git rev-parse --show-toplevel").toString().trim();
const HISTORY_PATH = path.join(REPO_ROOT, ".agents/skills/aftercheck/history.json");

function parseArgs() {
  const args = process.argv.slice(2);
  let top = 10;
  const i = args.indexOf("--top");
  if (i > -1) top = parseInt(args[i + 1], 10) || top;
  return { top };
}

function main() {
  const { top } = parseArgs();

  if (!fs.existsSync(HISTORY_PATH)) {
    console.log(JSON.stringify({ note: "No history.json yet — run record_history.js after a few verification runs first.", hotspots: [] }, null, 2));
    return;
  }

  const history = JSON.parse(fs.readFileSync(HISTORY_PATH, "utf8"));
  const scores = {};

  for (const entry of history) {
    const failed = (entry.checks || []).some((c) => c.status === "fail");
    for (const file of entry.changedFiles || []) {
      if (!scores[file]) scores[file] = { timesChanged: 0, timesFailed: 0, lastSeen: entry.timestamp };
      scores[file].timesChanged += 1;
      if (failed) scores[file].timesFailed += 1;
      scores[file].lastSeen = entry.timestamp;
    }
  }

  const ranked = Object.entries(scores)
    .map(([file, s]) => ({ file, ...s, riskScore: s.timesFailed * 3 + s.timesChanged }))
    .sort((a, b) => b.riskScore - a.riskScore)
    .slice(0, top);

  console.log(JSON.stringify({ totalRuns: history.length, hotspots: ranked }, null, 2));
}

main();
