import path from 'node:path';
import { paths, readYaml, walkFiles } from '@php-skills/core';
import { resolve } from './index.mjs';

const RESOLVER_SCENARIOS = path.join(paths.evalScenarios, 'resolver');

/** Run resolver eval scenarios (§34.7). Returns per-file results. */
export function runResolverEval() {
  const files = walkFiles(RESOLVER_SCENARIOS, ['.yaml', '.yml']);
  const results = [];
  for (const file of files) {
    const doc = readYaml(file);
    const scenarios = [];
    for (const sc of doc.scenarios || []) {
      const profilePath = path.join(paths.resolver, 'profiles', 'examples', sc.profile);
      const manifest = resolve(readYaml(profilePath));
      const blocked = manifest.blocked.some((b) => b.id === sc['must-not-feature']);
      const hasSub = sc['must-substitute']
        ? manifest.substitutes.some((s) => s.blocked === sc['must-not-feature'])
        : true;
      const pass = blocked && hasSub;
      scenarios.push({ prompt: sc.prompt, feature: sc['must-not-feature'], blocked, hasSub, pass });
    }
    const passed = scenarios.filter((s) => s.pass).length;
    results.push({ file: path.relative(paths.root, file), total: scenarios.length, passed, scenarios });
  }
  return results;
}
