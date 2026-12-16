import fs from 'node:fs';
import path from 'node:path';
import { paths, listSkills, loadSkillMeta, writeJson } from '@php-skills/core';
import { buildContext, runSkill } from '@php-skills/eval';
import { listRecipes, loadRecipe } from '@php-skills/recipes';

function loadSeed() {
  const file = path.join(paths.telemetry, 'events', 'seed.json');
  if (!fs.existsSync(file)) return { 'loads-30d': {}, 'loads-90d': {}, 'activation-trend-30d': {} };
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function recipeInclusionMap() {
  const map = {};
  for (const id of listRecipes()) {
    const r = loadRecipe(id);
    for (const s of r.skills?.required || []) map[s.path] = (map[s.path] || 0) + 1;
  }
  return map;
}

function qualityOf(skill) {
  const [pack, name] = skill.split('/');
  const file = path.join(paths.quality, pack, `${name}.json`);
  if (!fs.existsSync(file)) return 0;
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8')).skillQuality || 0;
  } catch {
    return 0;
  }
}

function healthLabel({ loads30, loads90, trend, activation, inRecipe, health }) {
  if (activation < 0.6) return 'failing';
  if (loads30 === 0 && loads90 === 0 && !inRecipe) return 'dead';
  if (loads30 === 0) return 'unused';
  if (trend < -0.05 || (health >= 40 && health < 70)) return 'declining';
  if (health >= 70) return 'healthy';
  return 'declining';
}

/** Compute rollups + health from seed + current eval. Returns per-skill records. */
export function rollup() {
  const seed = loadSeed();
  const loads = seed['loads-30d'] || {};
  const loads90 = seed['loads-90d'] || {};
  const trends = seed['activation-trend-30d'] || {};
  const inclusions = recipeInclusionMap();
  const ctx = buildContext();

  const skills = {};
  for (const skill of listSkills()) {
    const meta = loadSkillMeta(skill);
    const evalRes = runSkill(skill, ctx);
    const activation = evalRes.error ? 0 : evalRes.precision;
    const quality = qualityOf(skill);
    const inRecipe = (inclusions[skill] || 0) > 0;
    const measured = Object.prototype.hasOwnProperty.call(loads, skill);

    if (!measured) {
      // No usage telemetry yet — do not misreport foundational skills as dead.
      skills[skill] = {
        'loads-30d': null,
        'activation-accuracy': Number(activation.toFixed(2)),
        'recipe-inclusions': inclusions[skill] || 0,
        quality,
        health: null,
        label: 'unmeasured',
      };
      continue;
    }

    const l30 = loads[skill];
    const l90 = loads90[skill] ?? l30;
    const trend = trends[skill] ?? 0;
    const loadScore = Math.min(1, l30 / 200);
    const decisionScore = meta && meta.tier !== '1' ? activation : 1;
    const health = Math.round(
      100 * (0.25 * loadScore + 0.25 * activation + 0.2 * decisionScore + 0.15 * 1 + 0.15 * (quality / 100)),
    );
    const label = healthLabel({ loads30: l30, loads90: l90, trend, activation, inRecipe, health });

    skills[skill] = {
      'loads-30d': l30,
      'loads-90d': l90,
      'activation-accuracy': Number(activation.toFixed(2)),
      'activation-trend-30d': trend,
      'recipe-inclusions': inclusions[skill] || 0,
      quality,
      health,
      label,
    };
  }

  writeJson(path.join(paths.telemetryRollups, 'skills.json'), {
    schema: 'php-skills-telemetry-skill-rollup/1.0',
    period: 'seed',
    generated: 'deterministic',
    skills,
  });
  writeJson(paths.evalHistory, {
    schema: 'php-skills-eval-history/1.0',
    snapshots: [
      {
        period: 'seed',
        activation: Object.fromEntries(
          Object.entries(skills).map(([s, r]) => [s, r['activation-accuracy']]),
        ),
      },
    ],
  });
  writeJson(path.join(paths.telemetryHealth, 'latest.json'), {
    schema: 'php-skills-telemetry-health/1.0',
    generated: 'deterministic',
    skills: Object.fromEntries(Object.entries(skills).map(([s, r]) => [s, { health: r.health, label: r.label }])),
  });
  return skills;
}

/** Human-readable health report (§32.6). */
export function healthReport(skills = null) {
  const s = skills || readRollup();
  const by = (label) => Object.entries(s).filter(([, r]) => r.label === label).map(([k]) => k);
  const top = Object.entries(s)
    .filter(([, r]) => typeof r['loads-30d'] === 'number')
    .sort((a, b) => b[1]['loads-30d'] - a[1]['loads-30d'])
    .slice(0, 3)
    .map(([k, r]) => `${k} (${r['loads-30d']})`);
  const L = [];
  const measured = Object.values(s).filter((r) => r.label !== 'unmeasured').length;
  L.push('Skill Health Report — seed period');
  L.push('─────────────────────────────────────');
  L.push(`measured: ${measured} / ${Object.keys(s).length} skills (rest: no telemetry yet)`);
  L.push(`🔴 dead:       ${by('dead').length}  ${by('dead').join(', ')}`);
  L.push(`🟡 unused:     ${by('unused').length}  ${by('unused').join(', ')}`);
  L.push(`🟠 declining:  ${by('declining').length}  ${by('declining').join(', ')}`);
  L.push(`❌ failing:    ${by('failing').length}  ${by('failing').join(', ')}`);
  L.push(`🟢 healthy:    ${by('healthy').length}`);
  L.push(`⭐ top loaded: ${top.join(', ')}`);
  return L.join('\n');
}

function readRollup() {
  const file = path.join(paths.telemetryRollups, 'skills.json');
  if (!fs.existsSync(file)) return {};
  return JSON.parse(fs.readFileSync(file, 'utf8')).skills || {};
}

/** Learning loop: health → actions.json (§32.7.3). */
export function factoryLearn(skills = null) {
  const s = skills || readRollup();
  const actions = [];
  for (const [skill, r] of Object.entries(s)) {
    if (r.label === 'declining')
      actions.push({ type: 'work-order', skill, reason: `declining-activation (${r['activation-trend-30d']})`, layer: 3 });
    else if (r.label === 'unused')
      actions.push({ type: 'deprioritize', skill, reason: 'unused-30d', health: r.health, suggestion: 'Lower roadmap priority; consider merge or §33 deprecation if superseded.' });
    else if (r.label === 'dead')
      actions.push({ type: 'lifecycle-advance-suggested', skill, reason: 'dead-90d', suggestion: 'Begin §33 deprecation if a superseding skill exists.' });
    else if (r.label === 'failing')
      actions.push({ type: 'eval-fix', skill, reason: `activation-accuracy-${r['activation-accuracy']}`, 'scenarios-to-add': 2 });
  }
  actions.sort((a, b) => a.skill.localeCompare(b.skill));
  writeJson(path.join(paths.telemetryHealth, 'actions.json'), {
    schema: 'php-skills-telemetry-actions/1.0',
    generated: 'deterministic',
    actions,
  });
  return actions;
}
