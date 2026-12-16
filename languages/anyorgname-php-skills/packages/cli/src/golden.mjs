import fs from 'node:fs';
import path from 'node:path';
import { paths } from '@php-skills/core';
import { buildContext, runSkill } from '@php-skills/eval';

/** The 10 Golden Skills — Phase 1 exit gate (§14.4). */
export const GOLDEN_SKILLS = [
  'php/attributes',
  'php/enums',
  'php/migrate-php74-to-php80',
  'laravel/eloquent-relationships',
  'laravel/queues',
  'symfony/dependency-injection',
  'bitrix/kernel-main-module',
  'bitrix/cache-layers',
  'security/sql-injection-prevention',
  'testing/pest-basics',
];

const GOLDEN_MIN = 95;

function loadQuality(skill) {
  const [pack, name] = skill.split('/');
  const file = path.join(paths.quality, pack, `${name}.json`);
  if (!fs.existsSync(file)) return null;
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch {
    return null;
  }
}

/** Evaluate golden gate. Returns { complete, total, rows }. */
export function goldenStatus() {
  const ctx = buildContext();
  const rows = GOLDEN_SKILLS.map((skill) => {
    const q = loadQuality(skill);
    const evalRes = runSkill(skill, ctx);
    const evalOk = !evalRes.error && evalRes.total > 0 && evalRes.passed === evalRes.total;
    const score = q ? q.skillQuality : 0;
    // all dimensions >= 90% of weight unless na
    let dimsOk = false;
    if (q) {
      dimsOk = Object.entries(q.dimensions).every(([dim, d]) =>
        (q.notApplicable || []).includes(dim) ? true : d.score >= d.max * 0.9,
      );
    }
    const pass = !!q && score >= GOLDEN_MIN && dimsOk && evalOk;
    return {
      skill,
      score,
      dimsOk,
      evalOk,
      evalPassed: `${evalRes.passed || 0}/${evalRes.total || 0}`,
      pass,
    };
  });
  const complete = rows.filter((r) => r.pass).length;
  return { complete, total: GOLDEN_SKILLS.length, min: GOLDEN_MIN, rows };
}
