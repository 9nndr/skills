import fs from 'node:fs';
import path from 'node:path';

/** Recursively list files under `dir` matching one of `exts` (e.g. ['.yaml']). */
export function walkFiles(dir, exts = null) {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walkFiles(full, exts));
    } else if (!exts || exts.includes(path.extname(entry.name))) {
      out.push(full);
    }
  }
  return out.sort();
}

/** Immediate subdirectory names, sorted. */
export function listDirs(dir) {
  if (!fs.existsSync(dir)) return [];
  return fs
    .readdirSync(dir, { withFileTypes: true })
    .filter((e) => e.isDirectory())
    .map((e) => e.name)
    .sort();
}

export function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

/** Write file only if content differs; returns true if written. */
export function writeFileIfChanged(file, content) {
  ensureDir(path.dirname(file));
  if (fs.existsSync(file) && fs.readFileSync(file, 'utf8') === content) return false;
  fs.writeFileSync(file, content);
  return true;
}

/** Deterministic JSON (2-space, trailing newline). */
export function stableJson(obj) {
  return JSON.stringify(obj, null, 2) + '\n';
}

export function writeJson(file, obj) {
  return writeFileIfChanged(file, stableJson(obj));
}

/** Rough token estimate (~4 chars/token) — good enough for budget gates. */
export function estimateTokens(text) {
  return Math.ceil(text.length / 4);
}

export function countLines(text) {
  return text.split('\n').length;
}

export function unique(arr) {
  return [...new Set(arr)];
}

/** Group array items by a key function into a Map preserving insertion order. */
export function groupBy(arr, keyFn) {
  const map = new Map();
  for (const item of arr) {
    const key = keyFn(item);
    if (!map.has(key)) map.set(key, []);
    map.get(key).push(item);
  }
  return map;
}
