import fs from 'node:fs';
import { paths, readYaml, listSkills, loadAllAtoms } from '@php-skills/core';
import { validateGraph } from '@php-skills/graph';
import { validateAtoms } from './atoms.mjs';
import { validateSkill } from './skill.mjs';
import { lintSkill } from './linter.mjs';

/**
 * Full validation: atoms (E014/E027), graph (E017–E020), skills (E001–E045 subset).
 * Returns { errors, warnings }.
 */
export function validateAll({ lint = true } = {}) {
  const errors = [];
  const warnings = [];

  errors.push(...validateAtoms());

  const graph = validateGraph();
  errors.push(...graph.errors);

  const all = loadAllAtoms();
  for (const skill of listSkills()) {
    const r = validateSkill(skill, all);
    errors.push(...r.errors);
    warnings.push(...r.warnings);
    if (lint) warnings.push(...lintSkill(skill).map((m) => ({ code: 'W-LINT', message: m, skill })));
  }

  return { errors, warnings };
}

export function validateSkillPaths(skills, { lint = true } = {}) {
  const errors = [];
  const warnings = [];
  const all = loadAllAtoms();
  for (const skill of skills) {
    const r = validateSkill(skill, all);
    errors.push(...r.errors);
    warnings.push(...r.warnings);
    if (lint) warnings.push(...lintSkill(skill).map((m) => ({ code: 'W-LINT', message: m, skill })));
  }
  return { errors, warnings };
}

/**
 * E026 ADR gate: fail if changed paths overlap constitutional paths without an
 * ADR reference in the PR body.
 */
export function adrGate({ changedFiles = [], prBody = '' }) {
  const errors = [];
  if (!fs.existsSync(paths.governance)) return { errors };
  const gov = readYaml(paths.governance);
  const patterns = (gov.constitutional?.paths || []).map(globToRegExp);
  const touched = changedFiles.filter((f) => patterns.some((re) => re.test(f)));
  if (touched.length) {
    const hasAdr = /adr[:\s-]*\d{4}/i.test(prBody) || /Status:\s*Accepted/i.test(prBody);
    if (!hasAdr)
      errors.push({
        code: 'E026',
        message: `constitutional paths changed without ADR reference: ${touched.join(', ')}`,
      });
  }
  return { errors };
}

function globToRegExp(glob) {
  const esc = glob
    .replace(/[.+^${}()|[\]\\]/g, '\\$&')
    .replace(/\*\*/g, '§DS§')
    .replace(/\*/g, '[^/]*')
    .replace(/§DS§/g, '.*');
  return new RegExp('^' + esc);
}
