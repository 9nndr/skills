import fs from 'node:fs';
import path from 'node:path';
import { skillDir, atomsForSkill, loadSkillMeta } from '@php-skills/core';

const IO_TAGS = new Set([
  'input', 'request', 'http', 'sql', 'injection', 'auth', 'authentication', 'authorization',
  'file', 'upload', 'network', 'session', 'cookie', 'csrf', 'xss', 'io', 'validation', 'api',
]);
const PERF_TAGS = new Set([
  'performance', 'cache', 'caching', 'queue', 'queues', 'redis', 'database', 'db', 'orm', 'query',
  'n+1', 'memory', 'opcache', 'io', 'eager-loading',
]);

function count(atoms, type) {
  return atoms.filter((a) => a.type === type).length;
}

function hasIoSurface(atoms, tags) {
  const all = new Set([...tags, ...atoms.flatMap((a) => a.tags || [])]);
  return [...all].some((t) => IO_TAGS.has(t));
}

function refBodyLines(file) {
  if (!fs.existsSync(file)) return 0;
  const txt = fs.readFileSync(file, 'utf8');
  const body = txt.replace(/^---[\s\S]*?---/, '').replace(/<!--[\s\S]*?-->/g, '');
  return body.split('\n').filter((l) => l.trim()).length;
}

function refFilesWithSubstance(dir) {
  const refDir = path.join(dir, 'references');
  if (!fs.existsSync(refDir)) return 0;
  return fs
    .readdirSync(refDir)
    .filter((f) => f.endsWith('.md') && refBodyLines(path.join(refDir, f)) >= 6).length;
}

function fileHas(dir, name, needle) {
  const file = path.join(dir, name);
  if (!fs.existsSync(file)) return false;
  return fs.readFileSync(file, 'utf8').includes(needle);
}

const clamp = (n, max) => Math.max(0, Math.min(max, n));

/**
 * Score one skill across the 10 dimensions.
 * ctx: { edgeCount, evalStats: {total, precision, decisionTests} }
 */
export function scoreSkill(skill, allAtoms, ctx) {
  const meta = loadSkillMeta(skill);
  const atoms = atomsForSkill(skill, allAtoms);
  const dir = skillDir(skill);
  const t1 = meta.tier === '1';
  const t3 = meta.tier === '3';

  const triggers = count(atoms, 'trigger');
  const antiTriggers = count(atoms, 'anti-trigger');
  const checklist = count(atoms, 'checklist-item');
  const decisionRules = count(atoms, 'decision-rule');
  const pitfalls = count(atoms, 'pitfall');
  const antiPatterns = count(atoms, 'anti-pattern');
  const treeNodes = count(atoms, 'decision-tree-node');
  const matrixRows = count(atoms, 'priority-matrix-row');
  const tableRows = count(atoms, 'decision-table-row');
  const recipeSteps = count(atoms, 'recipe-step');
  const recipeIds = new Set(atoms.filter((a) => a.type === 'recipe-step').map((a) => a['recipe-id'] || 'default'));
  const versionNotes = count(atoms, 'version-note');
  const securityNotes = count(atoms, 'security-note');
  const example = atoms.find((a) => a.type === 'example' && a.canonical === true);
  const edgeCount = ctx.edgeCount || 0;
  const refSubstance = refFilesWithSubstance(dir);
  const io = hasIoSurface(atoms, meta.tags || []);
  const perfRelevant = [...(meta.tags || []), ...atoms.flatMap((a) => a.tags || [])].some((t) =>
    PERF_TAGS.has(t),
  );

  const dims = {};
  const na = [];

  // Coverage (12)
  {
    let s = 12;
    if (triggers < 3) s -= 3;
    if (antiTriggers < 2) s -= 3;
    if (!t1 && checklist < 5) s -= 3;
    if (!t1 && edgeCount < 1) s -= 3;
    dims.coverage = { score: clamp(s, 12), max: 12 };
  }

  // Depth (12)
  {
    let s = 12;
    if (decisionRules < 5) s -= 3;
    if (pitfalls < 3) s -= 3;
    if (!t1 && !fileHas(dir, 'SKILL.md', '## Debugging')) s -= 3;
    if (!t1 && refSubstance < 2) s -= 3;
    dims.depth = { score: clamp(s, 12), max: 12 };
  }

  // Examples (10)
  {
    let s = 0;
    if (example) {
      s = 10;
      if (!example.good || !example.wrong || !example.why) s -= 4;
      const vTagged = /version=/.test(example.good || '') && /version=/.test(example.wrong || '');
      if (!vTagged) s -= 2;
      const ecNeeded = t3 ? 3 : t1 ? 0 : 1;
      const ecHave = (example['edge-cases'] || []).length;
      if (ecHave < ecNeeded) s -= 2;
    }
    dims.examples = { score: clamp(s, 10), max: 10 };
  }

  // Recipes (10)
  {
    const minRecipes = t3 ? 5 : t1 ? 1 : 2;
    let s = 10;
    if (recipeSteps < minRecipes) s -= 6;
    else if (recipeIds.size < (t1 ? 1 : 2)) s -= 3;
    dims.recipes = { score: clamp(s, 10), max: 10 };
  }

  // Decision Trees (12)
  {
    if (t1) {
      dims.decisionTrees = { score: 12, max: 12 };
    } else {
      let s = 12;
      if (treeNodes < 4) s -= 4;
      if (matrixRows < 3) s -= 4;
      if (tableRows < 5) s -= 4;
      dims.decisionTrees = { score: clamp(s, 12), max: 12 };
    }
  }

  // Anti-patterns (10)
  {
    let s = 10;
    if (antiPatterns < 3) s -= 5;
    if (pitfalls < 3) s -= 3;
    dims.antiPatterns = { score: clamp(s, 10), max: 10 };
  }

  // Versioning (10)
  {
    let s = 10;
    if (!meta.php) s -= 5;
    if (versionNotes < 1) s -= 2;
    dims.versioning = { score: clamp(s, 10), max: 10 };
  }

  // Testing (8)
  {
    let s = 8;
    const stats = ctx.evalStats || { total: 0, precision: 0, decisionTests: 0 };
    if (stats.total < 3) s -= 3;
    if (stats.precision < 0.8) s -= 3;
    if (!t1 && stats.decisionTests < 2) s -= 2;
    dims.testing = { score: clamp(s, 8), max: 8 };
  }

  // Performance (8)
  {
    if (!perfRelevant) {
      dims.performance = { score: 8, max: 8 };
      na.push('performance');
    } else {
      const perfNotes = atoms.filter(
        (a) => (a.tags || []).includes('performance') && ['decision-rule', 'pitfall'].includes(a.type),
      ).length;
      dims.performance = { score: perfNotes >= 1 ? 8 : 3, max: 8 };
    }
  }

  // Security (8)
  {
    if (!io) {
      dims.security = { score: 8, max: 8 };
      na.push('security');
    } else {
      dims.security = { score: securityNotes >= 1 ? 8 : 3, max: 8 };
    }
  }

  const skillQuality = Object.values(dims).reduce((sum, d) => sum + d.score, 0);
  return { skill, skillQuality, dimensions: dims, notApplicable: na, tier: meta.tier };
}
