import fs from 'node:fs';
import { yaml, parseYaml } from './yaml.mjs';

const FM_RE = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/;

/** Parse a SKILL.md string into { frontmatter, body }. */
export function parseSkillMd(text, filename) {
  const m = text.match(FM_RE);
  if (!m) return { frontmatter: null, body: text, hasFrontmatter: false };
  return {
    frontmatter: parseYaml(m[1], filename) || {},
    body: m[2],
    hasFrontmatter: true,
  };
}

export function readSkillMd(file) {
  return parseSkillMd(fs.readFileSync(file, 'utf8'), file);
}

/** Render a frontmatter object as a fenced YAML block (no trailing newline). */
export function renderFrontmatter(obj) {
  const body = yaml.dump(obj, { lineWidth: 100, noRefs: true, sortKeys: false }).trimEnd();
  return `---\n${body}\n---`;
}
