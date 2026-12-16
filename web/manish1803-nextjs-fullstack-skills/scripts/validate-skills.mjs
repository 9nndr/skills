#!/usr/bin/env node
// Validates every skills/**/SKILL.md against repo conventions.
// Run: node scripts/validate-skills.mjs
// Exits non-zero (and lists every problem) if anything fails — used by CI.
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, relative } from 'node:path';

const ROOT = new URL('..', import.meta.url).pathname;
const SKILLS_DIR = join(ROOT, 'skills');
const MAX_LINES = 500;
const MAX_DESC_LENGTH = 1024; // generous ceiling, catches accidental essay-length descriptions

let errors = [];
let warnings = [];

function parseFrontmatter(text) {
  const match = text.match(/^---\n([\s\S]*?)\n---/);
  if (!match) return null;
  const lines = match[1].split('\n');
  const data = {};
  let currentKey = null;
  for (const line of lines) {
    const kv = line.match(/^(\w[\w-]*):\s*(.*)$/);
    if (kv) {
      currentKey = kv[1];
      data[currentKey] = kv[2].trim();
    } else if (currentKey && line.trim()) {
      data[currentKey] += ' ' + line.trim();
    }
  }
  return data;
}

function findSkillFiles(dir) {
  const results = [];
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    if (!statSync(full).isDirectory()) continue;
    const skillFile = join(full, 'SKILL.md');
    if (existsSync(skillFile)) {
      results.push(skillFile);
    } else {
      results.push(...findSkillFiles(full));
    }
  }
  return results;
}

const skillFiles = findSkillFiles(SKILLS_DIR).sort();

if (skillFiles.length === 0) {
  errors.push('No SKILL.md files found under skills/ — is the directory structure correct?');
}

for (const file of skillFiles) {
  const rel = relative(ROOT, file);
  const raw = readFileSync(file, 'utf8');
  const dirName = file.split('/').slice(-2, -1)[0];

  const fm = parseFrontmatter(raw);
  if (!fm) {
    errors.push(`${rel}: missing or malformed YAML frontmatter (must start with '---' block containing name/description)`);
    continue;
  }

  if (!fm.name) {
    errors.push(`${rel}: frontmatter missing 'name' field`);
  } else if (fm.name !== dirName) {
    errors.push(`${rel}: frontmatter name '${fm.name}' does not match folder name '${dirName}'`);
  }

  if (!fm.description) {
    errors.push(`${rel}: frontmatter missing 'description' field`);
  } else {
    if (fm.description.length > MAX_DESC_LENGTH) {
      warnings.push(`${rel}: description is ${fm.description.length} chars — consider tightening (soft ceiling ${MAX_DESC_LENGTH})`);
    }
    if (!/use (whenever|when|this)/i.test(fm.description)) {
      warnings.push(`${rel}: description doesn't contain an explicit "Use when(ever)..." trigger clause — verify it's trigger-focused, not just a summary`);
    }
  }

  const lineCount = raw.split('\n').length;
  if (lineCount > MAX_LINES) {
    warnings.push(`${rel}: ${lineCount} lines — over the ${MAX_LINES}-line guideline, consider moving detail into references/`);
  }

  // Check any relative markdown links to references/ actually resolve
  const dir = file.replace(/\/SKILL\.md$/, '');
  const linkMatches = [...raw.matchAll(/\]\((references\/[^)]+)\)/g)];
  for (const [, linkPath] of linkMatches) {
    if (!existsSync(join(dir, linkPath))) {
      errors.push(`${rel}: broken reference link -> ${linkPath}`);
    }
  }
}

console.log(`Checked ${skillFiles.length} SKILL.md files.\n`);

if (warnings.length) {
  console.log(`⚠ ${warnings.length} warning(s):`);
  warnings.forEach((w) => console.log(`  - ${w}`));
  console.log('');
}

if (errors.length) {
  console.log(`✖ ${errors.length} error(s):`);
  errors.forEach((e) => console.log(`  - ${e}`));
  process.exit(1);
}

console.log('✔ All skills valid.');
