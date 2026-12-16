import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

/**
 * Walk up from `start` until we find the repo root — the directory whose
 * package.json declares `"name": "php-skills"`. Falls back to cwd.
 */
export function findRepoRoot(start = process.cwd()) {
  let dir = path.resolve(start);
  while (true) {
    const pkg = path.join(dir, 'package.json');
    if (fs.existsSync(pkg)) {
      try {
        const json = JSON.parse(fs.readFileSync(pkg, 'utf8'));
        if (json.name === 'php-skills') return dir;
      } catch {
        /* ignore malformed package.json while walking up */
      }
    }
    const parent = path.dirname(dir);
    if (parent === dir) break;
    dir = parent;
  }
  // Fallback: this file lives at packages/core/src/paths.mjs → up 3.
  const here = path.dirname(fileURLToPath(import.meta.url));
  return path.resolve(here, '..', '..', '..');
}

export const ROOT = findRepoRoot();

export const paths = {
  root: ROOT,
  atoms: path.join(ROOT, 'knowledge', 'atoms'),
  schemas: path.join(ROOT, 'knowledge', 'schemas'),
  versionsRegistry: path.join(ROOT, 'knowledge', 'schemas', 'versions.yaml'),
  atomSchema: path.join(ROOT, 'knowledge', 'schemas', 'atom.schema.json'),
  knowledgeIndex: path.join(ROOT, 'knowledge', 'index.json'),
  graph: path.join(ROOT, 'graph'),
  graphFragments: path.join(ROOT, 'graph', 'fragments'),
  graphFragmentSchema: path.join(ROOT, 'graph', 'schemas', 'fragment.schema.json'),
  relationsYaml: path.join(ROOT, 'graph', 'relations.yaml'),
  relationsJson: path.join(ROOT, 'graph', 'relations.json'),
  graphYaml: path.join(ROOT, 'graph', 'graph.yaml'),
  adjacencyJson: path.join(ROOT, 'graph', 'adjacency.json'),
  skills: path.join(ROOT, 'skills'),
  quality: path.join(ROOT, 'quality', 'scores'),
  qualityIndex: path.join(ROOT, 'quality', 'scores', 'index.json'),
  eval: path.join(ROOT, 'eval'),
  evalScenarios: path.join(ROOT, 'eval', 'scenarios'),
  evalScenarioSchema: path.join(ROOT, 'eval', 'schemas', 'scenario.schema.json'),
  evalResults: path.join(ROOT, 'eval', 'results'),
  compat: path.join(ROOT, 'compat'),
  adr: path.join(ROOT, 'docs', 'adr'),
  governance: path.join(ROOT, 'docs', 'adr', 'governance.yaml'),
  // Phase 2 surfaces
  recipes: path.join(ROOT, 'recipes'),
  recipeSchema: path.join(ROOT, 'recipes', 'schemas', 'recipe.schema.json'),
  recipesIndex: path.join(ROOT, 'recipes', 'index.json'),
  recipesGraphFragment: path.join(ROOT, 'graph', 'fragments', '_recipes.yaml'),
  contracts: path.join(ROOT, 'contracts'),
  contractsFragments: path.join(ROOT, 'contracts', 'fragments'),
  contractSchema: path.join(ROOT, 'contracts', 'schemas', 'contract.schema.json'),
  contractsMerged: path.join(ROOT, 'contracts', 'merged.yaml'),
  contractsIndex: path.join(ROOT, 'contracts', 'index.json'),
  resolver: path.join(ROOT, 'resolver'),
  resolverRules: path.join(ROOT, 'resolver', 'rules'),
  profileSchema: path.join(ROOT, 'resolver', 'schemas', 'profile.schema.json'),
  manifestSchema: path.join(ROOT, 'resolver', 'schemas', 'manifest.schema.json'),
  pluginSchema: path.join(ROOT, 'packages', 'validator', 'schemas', 'plugin.schema.json'),
  plugins: path.join(ROOT, 'plugins'),
  // Phase 3 surfaces
  execution: path.join(ROOT, 'execution'),
  executionPlans: path.join(ROOT, 'execution', 'plans', 'recipes'),
  planSchema: path.join(ROOT, 'execution', 'schemas', 'plan.schema.json'),
  runStateSchema: path.join(ROOT, 'execution', 'schemas', 'run-state.schema.json'),
  selfHeal: path.join(ROOT, 'execution', 'hooks', 'self-heal'),
  telemetry: path.join(ROOT, 'telemetry'),
  telemetryConfig: path.join(ROOT, 'telemetry', 'config.yaml'),
  telemetryRollups: path.join(ROOT, 'telemetry', 'rollups'),
  telemetryHealth: path.join(ROOT, 'telemetry', 'health'),
  evalHistory: path.join(ROOT, 'telemetry', 'eval-history.json'),
  archive: path.join(ROOT, 'archive'),
  // Phase 4 surfaces
  factory: path.join(ROOT, 'factory'),
  factoryImpactRules: path.join(ROOT, 'factory', 'impact-rules.yaml'),
  factoryPrPolicy: path.join(ROOT, 'factory', 'pr-policy.yaml'),
  factoryRoadmap: path.join(ROOT, 'factory', 'roadmap.yaml'),
  factoryWorkOrders: path.join(ROOT, 'factory', 'work-orders'),
  factorySnapshots: path.join(ROOT, 'factory', 'snapshots'),
  factoryMetrics: path.join(ROOT, 'factory', 'metrics'),
  generators: path.join(ROOT, 'generators'),
};

export function skillDir(skill) {
  const [pack, name] = skill.split('/');
  return path.join(paths.skills, pack, name);
}

export function atomDir(skill) {
  const [pack, name] = skill.split('/');
  return path.join(paths.atoms, pack, name);
}
