import fs from 'node:fs';
import path from 'node:path';
import { paths } from './paths.mjs';
import { readYaml } from './yaml.mjs';
import { listDirs } from './util.mjs';
import { validateWithSchema } from './schema.mjs';

export const SKILL_META_FILE = '_skill.yaml';
export const skillMetaSchema = path.join(paths.schemas, 'skill-meta.schema.json');

export function skillMetaPath(skill) {
  const [pack, name] = skill.split('/');
  return path.join(paths.atoms, pack, name, SKILL_META_FILE);
}

/** A skill "exists" iff its atom directory has a _skill.yaml manifest. */
export function listSkills() {
  const skills = [];
  for (const pack of listDirs(paths.atoms)) {
    for (const name of listDirs(path.join(paths.atoms, pack))) {
      if (fs.existsSync(path.join(paths.atoms, pack, name, SKILL_META_FILE))) {
        skills.push(`${pack}/${name}`);
      }
    }
  }
  return skills.sort();
}

export function loadSkillMeta(skill) {
  const file = skillMetaPath(skill);
  if (!fs.existsSync(file)) return null;
  return readYaml(file);
}

export function validateSkillMeta(meta, file) {
  const { valid, errors } = validateWithSchema(skillMetaSchema, meta);
  return valid ? [] : errors.map((e) => `${file}: ${e}`);
}

export function isStrategySkill(skill, meta = null) {
  const m = meta || loadSkillMeta(skill);
  return skill.startsWith('ai-rules/strategy-') || !!(m && m.strategy);
}
