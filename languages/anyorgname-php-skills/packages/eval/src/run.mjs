import fs from 'node:fs';
import path from 'node:path';
import {
  paths,
  readYaml,
  walkFiles,
  loadAllAtoms,
  atomsForSkill,
  validateWithSchema,
  schemaFiles,
} from '@php-skills/core';
import { graphDeps, graphEdgesFor, mergeGraph } from '@php-skills/graph';
import { buildIndex, activates } from './activation.mjs';

export function scenarioFileFor(skill) {
  return path.join(paths.evalScenarios, `${skill}.yaml`);
}

// Subdirectories with their own dedicated runners (not skill-activation scenarios).
const NON_SKILL_DIRS = new Set(['resolver', 'recipes', 'execution']);

export function listScenarioFiles() {
  return walkFiles(paths.evalScenarios, ['.yaml', '.yml']).filter((f) => {
    const rel = path.relative(paths.evalScenarios, f);
    return !NON_SKILL_DIRS.has(rel.split(path.sep)[0]);
  });
}

function reachable(from, targets, edges) {
  // reachable via depends-on OR extends
  const deps = new Set([
    ...graphDeps(from, { depth: 4, type: 'depends-on' }).map((d) => d.skill),
    ...graphDeps(from, { depth: 4, type: 'extends' }).map((d) => d.skill),
  ]);
  return targets.every((t) => deps.has(t));
}

function hasAlternative(from, to) {
  return graphEdgesFor(from, ['alternative']).some((e) => e.to === to);
}

function connected(a, b, edges) {
  return edges.some(
    (e) => (e.from === a && e.to === b) || (e.from === b && e.to === a),
  );
}

function decisionOutcomeExists(skill, outcome, atoms) {
  const needle = String(outcome).toLowerCase();
  return atomsForSkill(skill, atoms).some((at) => {
    if (at.type === 'decision-tree-node' && at.outcome)
      return at.outcome.toLowerCase().includes(needle);
    if (at.type === 'priority-matrix-row' && at.option)
      return at.option.toLowerCase().includes(needle);
    if (at.type === 'decision-table-row' && at.action)
      return at.action.toLowerCase().includes(needle);
    // T1 skills carry decisions as decision-rule atoms (no formal engine).
    if (at.type === 'decision-rule')
      return `${at.title} ${at.rule}`.toLowerCase().includes(needle);
    return false;
  });
}

function atomExists(id, atoms) {
  return atoms.some((a) => a.id === id);
}

/** Run all scenarios for one skill. */
export function runSkill(skill, ctx) {
  const { index, atoms, edges } = ctx;
  const file = scenarioFileFor(skill);
  if (!fs.existsSync(file)) {
    return { skill, error: 'missing scenario file', total: 0, passed: 0, precision: 0, scenarios: [] };
  }
  const doc = readYaml(file);
  const { valid, errors } = validateWithSchema(schemaFiles.evalScenario, doc);
  if (!valid) {
    return { skill, error: `schema: ${errors.join('; ')}`, total: 0, passed: 0, precision: 0, scenarios: [] };
  }

  const results = [];
  for (const sc of doc.scenarios) {
    const checks = [];
    const activated = activates(sc.prompt, skill, index);
    const activationOk = activated === sc['must-activate'];
    checks.push({ name: 'activation', ok: activationOk, detail: `expected ${sc['must-activate']}, got ${activated}` });

    if (sc['graph-chain']) {
      const ok = reachable(skill, sc['graph-chain'], edges);
      checks.push({ name: 'graph-chain', ok, detail: sc['graph-chain'].join(',') });
    }
    if (sc['graph-alternative']) {
      const ok = hasAlternative(skill, sc['graph-alternative']);
      checks.push({ name: 'graph-alternative', ok, detail: sc['graph-alternative'] });
    }
    if (sc['decision-outcome']) {
      const ok = decisionOutcomeExists(skill, sc['decision-outcome'], atoms);
      checks.push({ name: 'decision-outcome', ok, detail: sc['decision-outcome'] });
    }
    if (sc['decision-table-row']) {
      const ok = atomExists(sc['decision-table-row'], atoms);
      checks.push({ name: 'decision-table-row', ok, detail: sc['decision-table-row'] });
    }
    if (sc['must-co-load']) {
      const ok = sc['must-co-load'].every((c) => connected(skill, c, edges));
      checks.push({ name: 'must-co-load', ok, detail: sc['must-co-load'].join(',') });
    }

    const pass = checks.every((c) => c.ok);
    results.push({ prompt: sc.prompt, mustActivate: sc['must-activate'], activated, pass, checks });
  }

  const passed = results.filter((r) => r.pass).length;
  const activationPassed = results.filter((r) => r.checks[0].ok).length;
  return {
    skill,
    total: results.length,
    passed,
    precision: results.length ? activationPassed / results.length : 0,
    scenarios: results,
  };
}

export function buildContext() {
  const atoms = loadAllAtoms();
  const index = buildIndex(atoms);
  const { edges } = mergeGraph();
  return { atoms, index, edges };
}

/** Run every skill that has a scenario file. */
export function runAll() {
  const ctx = buildContext();
  const skills = listScenarioFiles().map((f) => {
    const rel = path.relative(paths.evalScenarios, f).replace(/\.ya?ml$/, '');
    return rel;
  });
  return skills.map((s) => runSkill(s, ctx));
}

export function runSkills(skills) {
  const ctx = buildContext();
  return skills.map((s) => runSkill(s, ctx));
}
