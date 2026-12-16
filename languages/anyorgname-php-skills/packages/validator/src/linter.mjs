import fs from 'node:fs';
import path from 'node:path';
import { skillDir, parseSkillMd } from '@php-skills/core';

/** Lightweight markdown lint of a compiled file body. Returns warning strings. */
export function lintMarkdown(body, label) {
  const warnings = [];
  const lines = body.split('\n');

  // Heading hierarchy (no skipped levels)
  let lastLevel = 0;
  let inFence = false;
  for (const line of lines) {
    if (/^```/.test(line)) inFence = !inFence;
    if (inFence) continue;
    const h = line.match(/^(#{1,6})\s/);
    if (h) {
      const level = h[1].length;
      if (lastLevel && level > lastLevel + 1)
        warnings.push(`${label}: heading level jumps from ${lastLevel} to ${level}`);
      lastLevel = level;
    }
  }

  // Code fences must have language tags
  inFence = false;
  for (const line of lines) {
    const f = line.match(/^```(\S*)/);
    if (f) {
      if (!inFence && !f[1]) warnings.push(`${label}: code fence without language tag`);
      inFence = !inFence;
    }
  }

  // External links must be HTTPS
  const re = /\]\((http:\/\/[^)]+)\)/g;
  let m;
  while ((m = re.exec(body))) warnings.push(`${label}: non-HTTPS link ${m[1]}`);

  return warnings;
}

export function lintSkill(skill) {
  const warnings = [];
  const dir = skillDir(skill);
  const skillMd = path.join(dir, 'SKILL.md');
  if (fs.existsSync(skillMd)) {
    const { body } = parseSkillMd(fs.readFileSync(skillMd, 'utf8'), skillMd);
    warnings.push(...lintMarkdown(body, `${skill}/SKILL.md`));
  }
  const refDir = path.join(dir, 'references');
  if (fs.existsSync(refDir)) {
    for (const f of fs.readdirSync(refDir).filter((x) => x.endsWith('.md'))) {
      const { body } = parseSkillMd(fs.readFileSync(path.join(refDir, f), 'utf8'), f);
      warnings.push(...lintMarkdown(body, `${skill}/references/${f}`));
    }
  }
  return warnings;
}
