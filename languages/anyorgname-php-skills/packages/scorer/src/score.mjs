import path from 'node:path';
import { paths, loadAllAtoms, listSkills, writeJson } from '@php-skills/core';
import { graphEdgesFor } from '@php-skills/graph';
import { buildContext, runSkill } from '@php-skills/eval';
import { scoreSkill } from './dimensions.mjs';

const SCORER_VERSION = '1.0.0';

function evalStatsFor(skill, evalCtx) {
  const res = runSkill(skill, evalCtx);
  const decisionTests = (res.scenarios || []).filter((s) =>
    (s.checks || []).some((c) => c.name === 'decision-outcome' || c.name === 'decision-table-row'),
  ).length;
  return { total: res.total || 0, precision: res.precision || 0, decisionTests };
}

function toRecord(scored) {
  const record = {
    skill: scored.skill,
    skillQuality: scored.skillQuality,
    maxScore: 100,
    display: `${scored.skillQuality} / 100`,
    computedAt: 'deterministic',
    scorerVersion: SCORER_VERSION,
    dimensions: scored.dimensions,
    notApplicable: scored.notApplicable,
  };
  return record;
}

export function scoreOneSkill(skill, allAtoms, evalCtx) {
  const edgeCount = graphEdgesFor(skill).length;
  const evalStats = evalStatsFor(skill, evalCtx);
  const scored = scoreSkill(skill, allAtoms, { edgeCount, evalStats });
  return scored;
}

export function writeScore(scored) {
  const [pack, name] = scored.skill.split('/');
  writeJson(path.join(paths.quality, pack, `${name}.json`), toRecord(scored));
}

export function scoreAll() {
  const all = loadAllAtoms();
  const evalCtx = buildContext();
  const skills = listSkills();
  const scored = skills.map((s) => scoreOneSkill(s, all, evalCtx));
  for (const sc of scored) writeScore(sc);
  writeIndex(scored);
  return scored;
}

export function scoreSkills(skills) {
  const all = loadAllAtoms();
  const evalCtx = buildContext();
  return skills.map((s) => {
    const sc = scoreOneSkill(s, all, evalCtx);
    writeScore(sc);
    return sc;
  });
}

function median(nums) {
  if (!nums.length) return 0;
  const s = [...nums].sort((a, b) => a - b);
  const mid = Math.floor(s.length / 2);
  return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
}

export function writeIndex(scored) {
  const skills = scored
    .map((s) => ({ skill: s.skill, skillQuality: s.skillQuality, display: `${s.skillQuality} / 100`, tier: s.tier }))
    .sort((a, b) => a.skill.localeCompare(b.skill));
  writeJson(paths.qualityIndex, {
    generated: 'deterministic',
    count: skills.length,
    median: median(skills.map((s) => s.skillQuality)),
    skills,
  });
}
