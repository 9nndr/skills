import fs from 'node:fs';
import path from 'node:path';
import {
  paths,
  readYaml,
  walkFiles,
  listSkills,
  listDirs,
  validateWithSchema,
  schemaFiles,
} from '@php-skills/core';

/** slugify a skill path for stable edge ids: php/enums -> php-enums */
export function slug(skillPath) {
  return skillPath.replace(/[/.]/g, '-');
}

const TYPE_SHORT = {
  'depends-on': 'depends-on',
  related: 'related',
  alternative: 'alternative',
  supersedes: 'supersedes',
  extends: 'extends',
  'composes-with': 'composes-with',
  'conflicts-with': 'conflicts-with',
  'see-also': 'see-also',
  includes: 'includes',
  constrains: 'constrains',
  'recipe-extends': 'recipe-extends',
};

export function edgeId(from, type, to) {
  return `${slug(from)}-${TYPE_SHORT[type] || type}-${slug(to)}`;
}

/** Load every graph fragment file (special-casing _pack.yaml and _recipes.yaml). */
export function loadFragments() {
  const files = walkFiles(paths.graphFragments, ['.yaml', '.yml']);
  const fragments = [];
  const packDefaults = [];
  const recipeEdges = [];
  for (const file of files) {
    const data = readYaml(file);
    const base = path.basename(file);
    if (base === '_pack.yaml') {
      packDefaults.push({ ...data, _file: file });
    } else if (base === '_recipes.yaml' || data?.recipeEdges) {
      recipeEdges.push(...(data.edges || []));
    } else {
      fragments.push({ ...data, _file: file });
    }
  }
  return { fragments, packDefaults, recipeEdges };
}

/** Recipe node ids ("recipe/{id}") discovered from the recipes/ directory. */
export function knownRecipes() {
  const out = new Set();
  for (const d of listDirs(paths.recipes)) {
    if (d === 'schemas') continue;
    if (fs.existsSync(path.join(paths.recipes, d, 'recipe.yaml'))) out.add(`recipe/${d}`);
  }
  return out;
}

/** Validate a fragment file against the fragment JSON Schema. Returns error strings. */
export function validateFragment(fragment, file) {
  const clone = { ...fragment };
  delete clone._file;
  const { valid, errors } = validateWithSchema(schemaFiles.graphFragment, clone);
  return valid ? [] : errors.map((e) => `${file}: ${e}`);
}

/** Set of all known skill paths (source of truth = _skill.yaml manifests). */
export function knownSkills() {
  return new Set(listSkills());
}

/** Load the merged relations.yaml if present. */
export function loadRelations() {
  if (!fs.existsSync(paths.relationsYaml)) return null;
  return readYaml(paths.relationsYaml);
}
