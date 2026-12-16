#!/usr/bin/env node
// Regenerates SKILLS.md by scanning every skills/**/SKILL.md frontmatter.
// Run: node scripts/generate-index.mjs   (no dependencies required)
import { readFileSync, writeFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const ROOT = new URL('..', import.meta.url).pathname;
const SKILLS_DIR = join(ROOT, 'skills');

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
    } else if (currentKey) {
      data[currentKey] += ' ' + line.trim();
    }
  }
  return data;
}

function findSkillDirs(dir) {
  const results = [];
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    if (!statSync(full).isDirectory()) continue;
    const skillFile = join(full, 'SKILL.md');
    if (existsSync(skillFile)) {
      results.push(full);
    } else {
      results.push(...findSkillDirs(full));
    }
  }
  return results;
}

const categories = readdirSync(SKILLS_DIR)
  .filter((d) => statSync(join(SKILLS_DIR, d)).isDirectory())
  .sort();

let out = `# Skills Index

Auto-generated from every \`skills/**/SKILL.md\` frontmatter — do not edit by hand, run \`node scripts/generate-index.mjs\` after adding or editing a skill.

`;

let totalCount = 0;

for (const category of categories) {
  const categoryDir = join(SKILLS_DIR, category);
  const skillDirs = findSkillDirs(categoryDir).sort();
  if (skillDirs.length === 0) continue;

  const title = category.replace(/^\d+-/, '').replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
  out += `## ${title}\n\n| Skill | Description |\n|---|---|\n`;

  for (const dir of skillDirs) {
    const raw = readFileSync(join(dir, 'SKILL.md'), 'utf8');
    const fm = parseFrontmatter(raw);
    if (!fm) continue;
    const name = fm.name || dir.split('/').pop();
    const hasRefs = existsSync(join(dir, 'references'));
    const desc = (fm.description || '').split('. ')[0] + '.'; // first sentence only for the table
    out += `| \`${name}\`${hasRefs ? ' 📚' : ''} | ${desc} |\n`;
    totalCount++;
  }
  out += '\n';
}

out += `---\n\n**Total: ${totalCount} skills.** 📚 = includes a \`references/\` folder for deeper, on-demand detail.\n`;

writeFileSync(join(ROOT, 'SKILLS.md'), out);
console.log(`Wrote SKILLS.md with ${totalCount} skills across ${categories.length} categories.`);
