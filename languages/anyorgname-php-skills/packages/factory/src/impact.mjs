import { listSkills, loadSkillMeta, atomsForSkill, loadAllAtoms } from '@php-skills/core';
import { mergeGraph } from '@php-skills/graph';
import { loadRelease } from '@php-skills/codegen';

function packOf(skill) {
  return skill.split('/')[0];
}

/**
 * Compute blast radius for a release (§30.5). Returns skills classified by layer,
 * a reverse source→skills impact index, and compat targets.
 */
export function computeImpact(release) {
  if (typeof release === 'string') release = loadRelease(release);
  if (!release) throw new Error('release not found');
  const all = loadAllAtoms();
  const skills = listSkills();
  const deltaSkills = new Set(Object.keys(release['l3-atoms'] || {}));
  const packSkills = skills.filter((s) => packOf(s) === release.pack);

  // graph-descendants: skills that depend-on an affected skill (one hop)
  const { edges } = mergeGraph();
  const affected = new Set([...deltaSkills, ...packSkills]);
  for (const e of edges) {
    if (['depends-on', 'extends'].includes(e.type) && affected.has(e.to)) affected.add(e.from);
  }

  const l3 = [];
  const l2 = [];
  const skip = [];
  for (const skill of [...affected].sort()) {
    if (!loadSkillMeta(skill)) continue;
    const atoms = atomsForSkill(skill, all);
    if (deltaSkills.has(skill)) {
      l3.push({ skill, atoms: (release['l3-atoms'][skill] || []).length });
    } else if (packSkills.includes(skill) && atoms.some((a) => a.layer === 2)) {
      l2.push({ skill, atoms: atoms.filter((a) => a.layer === 2).length });
    } else {
      skip.push(skill);
    }
  }

  // reverse impact index: source-id → skills
  const index = {};
  for (const skill of affected) {
    for (const a of atomsForSkill(skill, all)) {
      for (const src of a.sources || []) {
        if (!src.id) continue;
        index[src.id] ??= new Set();
        index[src.id].add(skill);
      }
    }
  }
  const indexOut = Object.fromEntries(Object.entries(index).map(([k, v]) => [k, [...v].sort()]));

  return {
    release: release.id,
    pack: release.pack,
    l3,
    l2,
    skip,
    compat: release['compat-update'] ? 'compat/php-frameworks.json' : null,
    index: indexOut,
    summary: {
      'skills-total': l3.length + l2.length,
      'l3-auto': l3.length,
      'l2-draft': l2.length,
      'l1-skip': skip.length,
    },
  };
}
