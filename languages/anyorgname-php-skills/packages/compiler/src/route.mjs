import { atomsForSkill, groupBy } from '@php-skills/core';

/** Group a skill's atoms by role for the compiler. */
export function routeAtoms(skill, allAtoms = null) {
  const atoms = atomsForSkill(skill, allAtoms);
  const byType = (t) => atoms.filter((a) => a.type === t);

  const recipeSteps = byType('recipe-step');
  const recipeGroups = [...groupBy(recipeSteps, (a) => a['recipe-id'] || 'default').entries()].map(
    ([id, steps]) => ({
      id,
      steps: steps.slice().sort((a, b) => (a['step-order'] || 0) - (b['step-order'] || 0)),
    }),
  );

  const engineGroups = [
    ...groupBy(
      atoms.filter((a) =>
        ['decision-tree-node', 'priority-matrix-row', 'decision-table-row'].includes(a.type),
      ),
      (a) => a['engine-id'] || 'default',
    ).entries(),
  ].map(([id, items]) => ({
    id,
    nodes: items.filter((a) => a.type === 'decision-tree-node'),
    matrix: items
      .filter((a) => a.type === 'priority-matrix-row')
      .sort((a, b) => (a.rank || 0) - (b.rank || 0)),
    table: items.filter((a) => a.type === 'decision-table-row'),
  }));

  const target = (t) => atoms.filter((a) => a.type === 'decision-rule' && a['compile-target'] === t);

  return {
    all: atoms,
    triggers: byType('trigger'),
    antiTriggers: byType('anti-trigger'),
    decisionRules: byType('decision-rule'),
    coreRules: target('references/core.md'),
    skillMdRules: atoms.filter(
      (a) =>
        a.type === 'decision-rule' &&
        (!a['compile-target'] || a['compile-target'] === 'skill-md'),
    ),
    recipeGroups,
    engineGroups,
    antiPatterns: byType('anti-pattern'),
    pitfalls: byType('pitfall'),
    checklist: byType('checklist-item'),
    versionNotes: byType('version-note'),
    securityNotes: byType('security-note'),
    behaviorStrategies: byType('behavior-strategy'),
    example: byType('example').find((a) => a.canonical === true) || null,
  };
}
