import fs from 'node:fs';
import path from 'node:path';
import {
  paths,
  skillDir,
  loadSkillMeta,
  listSkills,
  loadAllAtoms,
  writeFileIfChanged,
  ensureDir,
  writeJson,
} from '@php-skills/core';
import { routeAtoms } from './route.mjs';
import { buildReferences } from './references.mjs';
import { buildSkillMd } from './skill-md.mjs';

/** Render a skill's artifacts in memory (no disk writes). */
export function renderSkill(skill, allAtoms = null) {
  const meta = loadSkillMeta(skill);
  if (!meta) throw new Error(`No _skill.yaml manifest for ${skill}`);
  const routed = routeAtoms(skill, allAtoms);
  const refFiles = buildReferences(skill, meta, routed);
  const skillMd = buildSkillMd(skill, meta, routed, refFiles);
  return { meta, routed, refFiles, skillMd };
}

/** Compile a single skill: atoms + graph + meta -> SKILL.md + references. */
export function compileSkill(skill, allAtoms = null) {
  const { refFiles, skillMd } = renderSkill(skill, allAtoms);

  const dir = skillDir(skill);
  ensureDir(dir);
  const written = [];

  if (writeFileIfChanged(path.join(dir, 'SKILL.md'), skillMd)) written.push('SKILL.md');

  const refDir = path.join(dir, 'references');
  ensureDir(refDir);
  const wanted = new Set(Object.keys(refFiles).map((k) => path.basename(k)));
  // Remove stale generated reference files
  if (fs.existsSync(refDir)) {
    for (const f of fs.readdirSync(refDir)) {
      if (f.endsWith('.md') && !wanted.has(f)) fs.rmSync(path.join(refDir, f));
    }
  }
  for (const [rel, content] of Object.entries(refFiles)) {
    if (writeFileIfChanged(path.join(dir, rel), content)) written.push(rel);
  }
  if (!fs.readdirSync(refDir).length) fs.rmdirSync(refDir);

  return { skill, written };
}

export function compilePack(pack) {
  const all = loadAllAtoms();
  return listSkills()
    .filter((s) => s.startsWith(`${pack}/`))
    .map((s) => compileSkill(s, all));
}

export function compileAll() {
  const all = loadAllAtoms();
  return listSkills().map((s) => compileSkill(s, all));
}

/** Rebuild knowledge/index.json (atom id -> skill, type, tags, layer, versions). */
export function buildAtomIndex() {
  const all = loadAllAtoms();
  const entries = all
    .map((a) => ({
      id: a.id,
      skill: a.skill || (a.skills ? a.skills[0] : a._dirSkill),
      type: a.type,
      layer: a.layer,
      tags: a.tags || [],
      atomVersion: a.atomVersion,
    }))
    .sort((x, y) => x.id.localeCompare(y.id));
  writeJson(paths.knowledgeIndex, {
    generated: 'deterministic',
    count: entries.length,
    atoms: entries,
  });
  return entries.length;
}
