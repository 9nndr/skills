import path from 'node:path';
import {
  paths,
  loadSkillMeta,
  validateWithSchema,
  schemaFiles,
  dumpYaml,
  writeFileIfChanged,
  writeJson,
  block,
} from '@php-skills/core';
import { knownSkills, graphDeps } from '@php-skills/graph';
import { listRecipes, loadRecipe, loadAllRecipes, recipeNodeIds } from './load.mjs';

function allSkillPaths(recipe) {
  const req = (recipe.skills?.required || []).map((s) => s.path);
  const opt = (recipe.skills?.optional || []).map((s) => s.path);
  return { req, opt, all: [...req, ...opt] };
}

/** Validate all recipes: schema + E021–E024. */
export function validateRecipes() {
  const errors = [];
  const skills = knownSkills();
  const recipeIds = new Set(listRecipes());
  const add = (code, message) => errors.push({ code, message });

  for (const recipe of loadAllRecipes()) {
    const clean = { ...recipe };
    delete clean._file;
    const { valid, errors: schemaErrors } = validateWithSchema(schemaFiles.recipe, clean);
    if (!valid) {
      for (const e of schemaErrors) add('E021', `${recipe.id}: ${e}`);
      continue;
    }

    const { req, all } = allSkillPaths(recipe);

    // E021: referenced skills exist
    for (const p of [...all, ...(recipe['load-order'] || [])]) {
      if (!skills.has(p)) add('E021', `${recipe.id}: references non-existent skill ${p}`);
    }

    // E023: required skills must be stable/lts
    for (const p of req) {
      const meta = loadSkillMeta(p);
      if (meta && !['stable', 'lts'].includes(meta.maturity)) {
        add('E023', `${recipe.id}: required skill ${p} has maturity '${meta.maturity}' (need stable/lts)`);
      }
    }

    // E022: load-order respects depends-on
    const order = recipe['load-order'] || [];
    const pos = new Map(order.map((s, i) => [s, i]));
    for (const s of order) {
      if (!skills.has(s)) continue;
      const deps = graphDeps(s, { depth: 4, type: 'depends-on' }).map((d) => d.skill);
      for (const d of deps) {
        if (pos.has(d) && pos.get(d) > pos.get(s)) {
          add('E022', `${recipe.id}: load-order puts ${s} before its prerequisite ${d}`);
        }
      }
    }

    // E024: extends parent exists + no cycle
    const seen = new Set();
    let cur = recipe;
    while (cur && cur.extends) {
      if (seen.has(cur.id)) {
        add('E024', `${recipe.id}: circular recipe inheritance via ${cur.extends}`);
        break;
      }
      seen.add(cur.id);
      if (!recipeIds.has(cur.extends)) {
        add('E024', `${recipe.id}: extends missing recipe ${cur.extends}`);
        break;
      }
      cur = loadRecipe(cur.extends);
    }
  }
  return errors;
}

/** Resolve a recipe to its full skill set + topological load-order. */
export function resolveRecipe(id) {
  const recipe = loadRecipe(id);
  if (!recipe) throw new Error(`recipe ${id} not found`);
  let skills = [];
  const chain = [];
  let cur = recipe;
  const seen = new Set();
  while (cur) {
    chain.unshift(cur.id);
    if (seen.has(cur.id)) break;
    seen.add(cur.id);
    cur = cur.extends ? loadRecipe(cur.extends) : null;
  }
  // Merge required skills from parent → child, dedupe
  for (const rid of chain) {
    const r = loadRecipe(rid);
    for (const s of r.skills?.required || []) if (!skills.includes(s.path)) skills.push(s.path);
  }
  const order = (recipe['load-order'] || []).filter((s) => skills.includes(s));
  const rest = skills.filter((s) => !order.includes(s));
  return { id, chain, skills, loadOrder: [...order, ...rest] };
}

/** Compile all recipes → RECIPE.md + recipes/index.json. */
export function compileRecipes() {
  const written = [];
  const catalog = [];
  for (const recipe of loadAllRecipes()) {
    const md = renderRecipeMd(recipe);
    if (writeFileIfChanged(path.join(paths.recipes, recipe.id, 'RECIPE.md'), md)) written.push(recipe.id);
    catalog.push({
      id: recipe.id,
      title: recipe.title,
      status: recipe.status,
      version: recipe.version,
      skillsRequired: (recipe.skills?.required || []).map((s) => s.path),
      extends: recipe.extends || null,
      tags: recipe.metadata?.tags || [],
    });
  }
  writeJson(paths.recipesIndex, {
    generated: 'deterministic',
    count: catalog.length,
    recipes: catalog.sort((a, b) => a.id.localeCompare(b.id)),
  });
  return written;
}

function renderRecipeMd(recipe) {
  const req = recipe.skills?.required || [];
  const fmMeta = {
    type: 'solution-recipe',
    version: recipe.version,
    status: recipe.status,
    'skills-required': req.map((s) => s.path),
  };
  const L = [];
  L.push('---');
  L.push(`name: ${recipe.id}`);
  L.push('description: >-');
  for (const line of wrapText(recipe.description, 90)) L.push(`  ${line}`);
  L.push('license: MIT');
  L.push('metadata:');
  L.push(`  type: ${fmMeta.type}`);
  L.push(`  version: "${fmMeta.version}"`);
  L.push(`  status: ${fmMeta.status}`);
  L.push(`  skills-required: [${fmMeta['skills-required'].join(', ')}]`);
  L.push('---');
  L.push('');
  L.push(`<!-- generated: source recipes/${recipe.id}/recipe.yaml — do not edit -->`);
  L.push('');
  L.push(`# ${recipe.title}`, '');
  if (recipe['when-to-use']?.length) {
    L.push('## When to use', '');
    for (const w of recipe['when-to-use']) L.push(`- ${w}`);
    L.push('');
  }
  if (recipe['when-not-to-use']?.length) {
    L.push('## When NOT to use', '');
    for (const w of recipe['when-not-to-use']) L.push(`- ${w}`);
    L.push('');
  }
  L.push('## Bundled skills (load in order)', '');
  const order = recipe['load-order'] || req.map((s) => s.path);
  const roleOf = new Map(req.map((s) => [s.path, s.role]));
  order.forEach((p, i) => L.push(`${i + 1}. **${p}**${roleOf.get(p) ? ` — ${roleOf.get(p)}` : ''}`));
  L.push('');
  if (recipe.skills?.optional?.length) {
    L.push('## Optional skills', '');
    for (const s of recipe.skills.optional) L.push(`- **${s.path}** — ${s.role}${s.when ? ` _(when: ${s.when})_` : ''}`);
    L.push('');
  }
  if (recipe.wiring?.length) {
    L.push('## Integration wiring', '');
    for (const w of recipe.wiring) L.push(`- **${w.skills.join(' + ')}** — ${block(w.integration)}`);
    L.push('');
  }
  if (recipe.alternatives?.length) {
    L.push('## Alternatives', '');
    for (const a of recipe.alternatives) L.push(`- [${a}](../${a}/RECIPE.md)`);
    L.push('');
  }
  if (recipe.checklist?.length) {
    L.push('## Production checklist', '');
    for (const c of recipe.checklist) L.push(`- [ ] ${c}`);
    L.push('');
  }
  return L.join('\n').replace(/\n{3,}/g, '\n\n').trimEnd() + '\n';
}

function wrapText(text, width) {
  const words = String(text).replace(/\s+/g, ' ').trim().split(' ');
  const lines = [];
  let cur = '';
  for (const w of words) {
    if ((cur + ' ' + w).trim().length > width) {
      lines.push(cur.trim());
      cur = w;
    } else cur = `${cur} ${w}`;
  }
  if (cur.trim()) lines.push(cur.trim());
  return lines;
}

/** Emit graph/fragments/_recipes.yaml (recipe nodes → skills / recipes). */
export function writeRecipeGraphFragment() {
  const edges = [];
  for (const recipe of loadAllRecipes()) {
    const from = `recipe/${recipe.id}`;
    for (const s of recipe.skills?.required || []) {
      edges.push({ from, to: s.path, type: 'includes', reason: `Recipe ${recipe.id} bundles ${s.path}` });
    }
    for (const alt of recipe.alternatives || []) {
      edges.push({ from, to: `recipe/${alt}`, type: 'alternative', reason: `Alternative full-stack recipe` });
    }
    if (recipe.extends) {
      edges.push({ from, to: `recipe/${recipe.extends}`, type: 'recipe-extends', reason: `Extends ${recipe.extends}` });
    }
  }
  const doc = { recipeEdges: true, graphVersion: 1, schemaVersion: '1.0', edges };
  return writeFileIfChanged(
    paths.recipesGraphFragment,
    '# GENERATED by `php-skills recipes compile` — recipe graph nodes. Do not hand-edit.\n' + dumpYaml(doc),
  );
}

export function recipeInfo(id) {
  return loadRecipe(id);
}

export { listRecipes, recipeNodeIds };
