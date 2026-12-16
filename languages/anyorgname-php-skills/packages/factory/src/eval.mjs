import { listReleases } from '@php-skills/codegen';
import { runFactory } from './run.mjs';

/**
 * Factory e2e eval (§30.7.3): for each mock release run the pipeline (dry-run)
 * and assert impact is non-empty and every affected skill verifies.
 * Returns { total, passed, rate, scenarios }.
 */
export function runFactoryEval() {
  const releases = listReleases();
  const scenarios = [];
  for (const id of releases) {
    let ok = false;
    let detail = '';
    try {
      const r = runFactory(id, { apply: false });
      const affected = r.impact.summary['skills-total'];
      ok = affected >= 1 && r.failed === 0;
      detail = `${affected} skills affected, ${r.failed} failed`;
    } catch (e) {
      detail = e.message;
    }
    scenarios.push({ id, ok, detail });
  }
  const passed = scenarios.filter((s) => s.ok).length;
  return { total: scenarios.length, passed, rate: scenarios.length ? passed / scenarios.length : 1, scenarios };
}
