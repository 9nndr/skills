import fs from 'node:fs';
import { paths, loadSkillMeta } from '@php-skills/core';
import { loadContract } from '@php-skills/contracts';
import { graphDeps } from '@php-skills/graph';

function loadSlotIndex() {
  if (!fs.existsSync(paths.contractsIndex)) return {};
  return JSON.parse(fs.readFileSync(paths.contractsIndex, 'utf8')).slots || {};
}

function producersOf(slotId, index) {
  return (index[slotId] || []).filter((e) => e.direction === 'output').map((e) => e.skill);
}

/**
 * Auto-compose a skill set from terminal output slots (§5.6.4).
 * Backchains required inputs to producer skills, merges depends-on closure.
 * Returns { skills, order, unresolved }.
 */
export function composeGoal(terminalSlots) {
  const index = loadSlotIndex();
  const selected = new Set();
  const unresolved = [];
  const queue = [];

  // 1. terminal skill selection — pick highest-confidence producer per slot
  for (const slot of terminalSlots) {
    const producers = producersOf(slot, index);
    if (!producers.length) { unresolved.push(slot); continue; }
    const best = producers
      .map((s) => ({ s, conf: confidenceOf(s) }))
      .sort((a, b) => b.conf - a.conf)[0].s;
    selected.add(best);
    queue.push(best);
  }

  // 2. input backchain (recursive)
  while (queue.length) {
    const skill = queue.shift();
    const contract = loadContract(skill);
    if (!contract) continue;
    for (const input of contract.inputs || []) {
      if (input.required === false) continue;
      let producer = producersOf(input.id, index).find((p) => p !== skill);
      if (!producer && input['satisfied-by']) producer = input['satisfied-by'].find((p) => loadSkillMeta(p));
      if (producer && !selected.has(producer)) { selected.add(producer); queue.push(producer); }
      else if (!producer) unresolved.push(input.id);
    }
  }

  // 3. graph merge — add depends-on + constrains closure
  for (const skill of [...selected]) {
    for (const d of graphDeps(skill, { depth: 4, type: 'depends-on' })) selected.add(d.skill);
  }

  const order = topoOrder([...selected]);
  return { skills: [...selected].sort(), order, unresolved: [...new Set(unresolved)] };
}

function confidenceOf(skill) {
  const c = loadContract(skill)?.confidence;
  if (c === undefined) return 0.5;
  return typeof c === 'number' ? c : c.score ?? 0.5;
}

function topoOrder(skills) {
  const set = new Set(skills);
  const visited = new Set();
  const order = [];
  const visit = (s) => {
    if (visited.has(s)) return;
    visited.add(s);
    for (const d of graphDeps(s, { depth: 1, type: 'depends-on' })) if (set.has(d.skill)) visit(d.skill);
    order.push(s);
  };
  for (const s of skills) visit(s);
  return order;
}

/** Build a plan from a goal expressed as terminal output slots. */
export function planFromGoal(goal, terminalSlots) {
  const { skills, order, unresolved } = composeGoal(terminalSlots);
  const scaffold = {
    id: 'scaffold',
    steps: [{ id: 'load-core', type: 'load-skills', skills: order, parallel: true, 'depends-on': [] }],
  };
  const implement = {
    id: 'implement',
    steps: order.map((s) => ({ id: 'impl-' + s.replace(/[/.]/g, '-'), type: 'run-recipe', skill: s, 'depends-on': ['load-core'] })),
  };
  const validate = {
    id: 'validate',
    steps: [{ id: 'validate-all', type: 'validate', validators: ['resolver-check', 'recipe-checklist'], 'depends-on': implement.steps.map((s) => s.id) }],
  };
  return {
    plan: {
      schema: 'php-skills-execution-plan/1.0',
      id: 'goal/composed',
      goal,
      phases: [scaffold, implement, validate],
      'on-failure': { default: 'retry-then-escalate', 'max-retries': 2 },
    },
    composition: { skills, order, unresolved },
  };
}
