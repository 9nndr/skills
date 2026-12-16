import path from 'node:path';
import { paths, readYaml, walkFiles } from '@php-skills/core';
import { resolve as resolveProfile } from '@php-skills/resolver';
import { resolveRecipe } from '@php-skills/recipes';
import { planFromRecipe, validatePlan } from './plan.mjs';
import { runPlan } from './run.mjs';

const EXEC_SCENARIOS = path.join(paths.evalScenarios, 'execution');

function runScenario(sc) {
  try {
    if (sc.assert === 'plan-valid') {
      const plan = planFromRecipe(sc.recipe);
      const { errors } = validatePlan(plan);
      if (errors.length) return { ok: false, detail: `plan errors: ${errors.map((e) => e.code).join(',')}` };
      const state = runPlan(plan);
      return { ok: state.status === 'done', detail: `${state.summary.passed}/${state.summary.steps} steps, ${state.status}` };
    }
    if (sc.assert === 'resolver-blocks') {
      const profile = readYaml(path.join(paths.resolver, 'profiles', 'examples', sc.profile));
      const manifest = resolveProfile(profile);
      const blocked = manifest.blocked.some((b) => b.id === sc['blocked-feature']);
      const sub = manifest.substitutes.some((s) => s.blocked === sc['blocked-feature']);
      return { ok: blocked && sub, detail: `blocked=${blocked} substitute=${sub}` };
    }
    if (sc.assert === 'bundles') {
      const resolved = resolveRecipe(sc.recipe);
      const ok = resolved.skills.length >= (sc['min-skills'] || 3);
      return { ok, detail: `${resolved.skills.length} skills bundled` };
    }
    return { ok: false, detail: `unknown assert ${sc.assert}` };
  } catch (e) {
    return { ok: false, detail: e.message };
  }
}

/** Run execution eval scenarios (§35.8.3). Returns { total, passed, rate, scenarios }. */
export function runExecutionEval() {
  const files = walkFiles(EXEC_SCENARIOS, ['.yaml', '.yml']);
  const results = [];
  for (const file of files) {
    const doc = readYaml(file);
    for (const sc of doc.scenarios || []) {
      const r = runScenario(sc);
      results.push({ id: sc.id, ok: r.ok, detail: r.detail });
    }
  }
  const passed = results.filter((r) => r.ok).length;
  return { total: results.length, passed, rate: results.length ? passed / results.length : 1, scenarios: results };
}
