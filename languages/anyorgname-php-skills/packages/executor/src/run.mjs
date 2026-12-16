import { atomsForSkill, loadAllAtoms, loadSkillMeta } from '@php-skills/core';
import { resolve as resolveProfile } from '@php-skills/resolver';
import { flattenSteps, validatePlan } from './plan.mjs';

function stableHash(str) {
  let h = 0;
  for (let i = 0; i < str.length; i++) h = (Math.imul(31, h) + str.charCodeAt(i)) | 0;
  return (h >>> 0).toString(16).padStart(8, '0');
}

/** Compute antichains (parallel lanes) via Kahn topological levels (§35.6). */
export function schedule(steps) {
  const byId = new Map(steps.map((s) => [s.id, s]));
  const indeg = new Map(steps.map((s) => [s.id, (s['depends-on'] || []).filter((d) => byId.has(d)).length]));
  const levels = [];
  let frontier = steps.filter((s) => indeg.get(s.id) === 0).map((s) => s.id);
  const done = new Set();
  while (frontier.length) {
    levels.push(frontier.slice());
    for (const id of frontier) done.add(id);
    const next = [];
    for (const s of steps) {
      if (done.has(s.id)) continue;
      const deps = (s['depends-on'] || []).filter((d) => byId.has(d));
      if (deps.every((d) => done.has(d)) && !next.includes(s.id) && !frontier.includes(s.id)) next.push(s.id);
    }
    frontier = next;
  }
  return levels;
}

const PARALLEL_SAFE = new Set(['load-skills', 'validate']);

function runValidator(id, step, ctx) {
  switch (id) {
    case 'resolver-check': {
      if (!ctx.manifest) return { id, status: 'pass', note: 'no profile' };
      const exclude = new Set(ctx.manifest['skill-filter']?.exclude || []);
      const used = ctx.planSkills.filter((s) => exclude.has(s));
      return used.length
        ? { id, status: 'fail', note: `excluded skills used: ${used.join(', ')}` }
        : { id, status: 'pass' };
    }
    case 'recipe-checklist': {
      // structural: every T2 run-recipe skill must carry checklist-item atoms
      const bad = ctx.planSkills.filter((s) => {
        const m = loadSkillMeta(s);
        if (!m || m.tier === '1') return false;
        return atomsForSkill(s, ctx.atoms).filter((a) => a.type === 'checklist-item').length === 0;
      });
      return bad.length ? { id, status: 'fail', note: `no checklist: ${bad.join(', ')}` } : { id, status: 'pass' };
    }
    case 'phpstan':
    case 'pest-smoke':
    case 'php-cs-fixer':
    case 'migration-dry-run':
    case 'openapi-diff':
      return { id, status: 'skipped', note: 'requires live project fixture' };
    default:
      return { id, status: 'pass' };
  }
}

/**
 * Simulate an Execution Plan deterministically (no LLM / live repo).
 * Returns run-state with per-step validator outcomes and a summary.
 */
export function runPlan(plan, { profile = null, approvalMode = 'phase-gate' } = {}) {
  const steps = flattenSteps(plan);
  const planSkills = [...new Set(steps.flatMap((s) => s.skills || (s.skill ? [s.skill] : [])))];
  const manifest = profile ? resolveProfile(profile) : null;
  const excludeSkills = manifest ? manifest['skill-filter']?.exclude || [] : [];

  const { errors } = validatePlan(plan, { approvalMode, excludeSkills });
  const runId = stableHash(plan.id + JSON.stringify(planSkills));
  const state = { 'run-id': runId, 'plan-id': plan.id, status: 'running', steps: {}, decisions: {}, retries: {} };

  if (errors.length) {
    state.status = 'failed';
    state.errors = errors;
    return finalize(state, steps, false);
  }

  const ctx = { manifest, planSkills, atoms: loadAllAtoms() };
  const levels = schedule(steps);
  let allPass = true;

  for (const level of levels) {
    for (const id of level) {
      const step = steps.find((s) => s.id === id);
      const rec = { status: 'pass', retries: 0, validators: {} };
      if (step.type === 'resolve-decision' && step.skill) {
        const atoms = atomsForSkill(step.skill, ctx.atoms);
        const opt = atoms.find((a) => a.type === 'priority-matrix-row' && a.rank === 1);
        state.decisions[id] = { skill: step.skill, outcome: opt ? opt.option : 'default' };
      }
      if (step.type === 'validate') {
        for (const v of step.validators || []) {
          const r = runValidator(v, step, ctx);
          rec.validators[v] = r.status + (r.note ? ` (${r.note})` : '');
          if (r.status === 'fail') { rec.status = 'fail'; allPass = false; }
        }
      }
      state.steps[id] = rec;
    }
  }
  return finalize(state, steps, allPass, levels);
}

function finalize(state, steps, allPass, levels = []) {
  state.status = state.status === 'failed' ? 'failed' : allPass ? 'done' : 'failed';
  const parallelLanes = levels.filter((l) => l.length > 1).length;
  state.summary = {
    steps: steps.length,
    passed: Object.values(state.steps).filter((s) => s.status === 'pass').length,
    decisions: Object.keys(state.decisions).length,
    parallelLanes,
    result: state.status,
  };
  return state;
}
