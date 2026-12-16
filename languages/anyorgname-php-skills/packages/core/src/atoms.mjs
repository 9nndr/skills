import path from 'node:path';
import { readYaml } from './yaml.mjs';
import { paths } from './paths.mjs';
import { walkFiles } from './util.mjs';
import { validateWithSchema, schemaFiles } from './schema.mjs';
import { isSupported } from './registry.mjs';
import { SKILL_META_FILE } from './skills.mjs';

/** Skill path implied by an atom's file location: atoms/{pack}/{skill}/{id}.yaml */
export function skillFromAtomFile(file) {
  const rel = path.relative(paths.atoms, file);
  const parts = rel.split(path.sep);
  if (parts.length < 3) return null;
  return `${parts[0]}/${parts[1]}`;
}

/** Atom YAML files under knowledge/atoms, excluding per-skill manifests. */
export function listAtomFiles() {
  return walkFiles(paths.atoms, ['.yaml', '.yml']).filter(
    (f) => path.basename(f) !== SKILL_META_FILE,
  );
}

/** Load every atom file with parsed content + provenance metadata. */
export function loadAllAtoms() {
  return listAtomFiles().map((file) => {
    const data = readYaml(file);
    return { ...data, _file: file, _dirSkill: skillFromAtomFile(file) };
  });
}

/** All atoms targeting a given skill path (via `skill` or `skills[]`). */
export function atomsForSkill(skill, all = null) {
  const atoms = all || loadAllAtoms();
  return atoms.filter((a) => a.skill === skill || (Array.isArray(a.skills) && a.skills.includes(skill)));
}

/** Distinct skill paths that have at least one atom directory. */
export function listAtomSkills() {
  const skills = new Set();
  for (const file of listAtomFiles()) {
    const s = skillFromAtomFile(file);
    if (s) skills.add(s);
  }
  return [...skills].sort();
}

/**
 * Validate a single atom: JSON Schema (E014), version support (E027),
 * and file/skill placement consistency.
 * Returns list of { code, message }.
 */
export function validateAtom(atom, file) {
  const errors = [];
  const { valid, errors: schemaErrors } = validateWithSchema(schemaFiles.atom, stripMeta(atom));
  if (!valid) {
    for (const e of schemaErrors) errors.push({ code: 'E014', message: `${file}: ${e}` });
  }
  if (atom.atomVersion !== undefined && !isSupported('atomVersion', atom.atomVersion)) {
    errors.push({
      code: 'E027',
      message: `${file}: atomVersion ${atom.atomVersion} not in supported registry`,
    });
  }
  const dirSkill = skillFromAtomFile(file);
  const targets = atom.skill ? [atom.skill] : atom.skills || [];
  if (dirSkill && targets.length && !targets.includes(dirSkill)) {
    errors.push({
      code: 'E014',
      message: `${file}: atom skill [${targets.join(', ')}] does not match directory skill '${dirSkill}'`,
    });
  }
  return errors;
}

function stripMeta(atom) {
  const clone = { ...atom };
  delete clone._file;
  delete clone._dirSkill;
  return clone;
}
