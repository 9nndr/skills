import fs from 'node:fs';
import path from 'node:path';
import {
  paths,
  skillDir,
  skillMetaPath,
  loadSkillMeta,
  validateSkillMeta,
  listSkills,
  loadAllAtoms,
  atomsForSkill,
  validateAtom,
  parseSkillMd,
  isSupported,
  estimateTokens,
  countLines,
} from '@php-skills/core';
import { graphSupersededBy } from '@php-skills/graph';
import { renderSkill } from '@php-skills/compiler';

const MAX_LINES = 500;
const MAX_TOKENS = 5000;
const SOFT_LINES = 350;

function loadQuality(skill) {
  const [pack, name] = skill.split('/');
  const file = path.join(paths.quality, pack, `${name}.json`);
  if (!fs.existsSync(file)) return null;
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch {
    return null;
  }
}

/** Validate a single skill (compiled artifacts + manifest + atoms). */
export function validateSkill(skill, allAtoms = null) {
  const errors = [];
  const warnings = [];
  const add = (code, message) => errors.push({ code, message, skill });
  const warn = (code, message) => warnings.push({ code, message, skill });

  const [pack, name] = skill.split('/');
  const dir = skillDir(skill);
  const meta = loadSkillMeta(skill);

  // E002: manifest present + schema-valid
  if (!meta) {
    add('E002', `${skill}: missing _skill.yaml manifest`);
    return { errors, warnings };
  }
  for (const e of validateSkillMeta(meta, skillMetaPath(skill))) add('E002', e);

  // E001: name matches directory
  if (meta.name !== name) add('E001', `${skill}: manifest name '${meta.name}' != directory '${name}'`);
  if (meta.pack !== pack) add('E002', `${skill}: manifest pack '${meta.pack}' != directory '${pack}'`);

  // E015: at least one atom
  const atoms = atomsForSkill(skill, allAtoms);
  if (atoms.length === 0) add('E015', `${skill}: zero atoms`);

  // E014/E027: this skill's atoms must pass the atom schema + version registry
  for (const atom of atoms) {
    for (const e of validateAtom(atom, atom._file)) add(e.code, e.message);
  }

  // E044: maturity present + valid (schema enforces enum; double-check present)
  if (!meta.maturity) add('E044', `${skill}: metadata.maturity missing`);

  const stable = meta.maturity === 'stable' || meta.maturity === 'lts';

  // E033: deprecated/archived skill must have an inbound supersedes edge (unless migrate-*/audit-*)
  if (['deprecated', 'archived'].includes(meta.maturity)) {
    const exempt = name.startsWith('migrate-') || pack === 'audit';
    const dep = meta.deprecation || {};
    if (!exempt && !graphSupersededBy(skill) && !dep['superseded-by'])
      add('E033', `${skill}: maturity ${meta.maturity} without a supersedes inbound edge`);
  }

  // E016: T2+ stable must have full Decision Engine
  if (stable && meta.tier !== '1') {
    const tree = atoms.filter((a) => a.type === 'decision-tree-node').length;
    const matrix = atoms.filter((a) => a.type === 'priority-matrix-row').length;
    const table = atoms.filter((a) => a.type === 'decision-table-row').length;
    if (tree < 4 || matrix < 3 || table < 5)
      add('E016', `${skill}: Decision Engine incomplete (tree=${tree}/4, matrix=${matrix}/3, table=${table}/5)`);
  }

  // E043: stable requires exactly one complete canonical example
  if (stable) {
    const examples = atoms.filter((a) => a.type === 'example' && a.canonical === true);
    if (examples.length !== 1)
      add('E043', `${skill}: expected exactly 1 canonical example, found ${examples.length}`);
    else {
      const ex = examples[0];
      if (!ex.good || !ex.wrong || !ex.why)
        add('E043', `${skill}: canonical example missing good/wrong/why`);
    }
  }

  // Compiled SKILL.md checks
  const skillMdPath = path.join(dir, 'SKILL.md');
  if (!fs.existsSync(skillMdPath)) {
    add('E013', `${skill}: SKILL.md not compiled (run \`compile\`)`);
  } else {
    const raw = fs.readFileSync(skillMdPath, 'utf8');
    const { frontmatter, body } = parseSkillMd(raw, skillMdPath);

    // E011: license MIT
    if (!frontmatter || frontmatter.license !== 'MIT')
      add('E011', `${skill}: license must be exactly MIT`);

    // E027: skillSchemaVersion supported
    const ssv = frontmatter?.metadata?.skillSchemaVersion;
    if (!isSupported('skillVersion', ssv))
      add('E027', `${skill}: skillSchemaVersion ${ssv} not supported`);

    // E004: token / line budget
    const lines = countLines(raw);
    const tokens = estimateTokens(raw);
    if (lines > MAX_LINES) add('E004', `${skill}: SKILL.md ${lines} lines > ${MAX_LINES}`);
    if (tokens > MAX_TOKENS) add('E004', `${skill}: SKILL.md ~${tokens} tokens > ${MAX_TOKENS}`);
    if (lines > SOFT_LINES) warn('W-LINES', `${skill}: SKILL.md ${lines} lines > soft budget ${SOFT_LINES}`);

    // E005: relative links resolve
    for (const target of relativeLinks(body)) {
      const resolved = path.resolve(dir, target.split('#')[0]);
      if (!fs.existsSync(resolved)) add('E005', `${skill}: broken link -> ${target}`);
    }

    // E013: drift — recompile in memory and compare
    try {
      const { skillMd } = renderSkill(skill, allAtoms);
      if (skillMd !== raw) add('E013', `${skill}: SKILL.md out of sync with atoms (recompile)`);
    } catch (e) {
      add('E013', `${skill}: render failed: ${e.message}`);
    }
  }

  // E006: reference file headers
  const refDir = path.join(dir, 'references');
  if (fs.existsSync(refDir)) {
    for (const f of fs.readdirSync(refDir).filter((x) => x.endsWith('.md'))) {
      const txt = fs.readFileSync(path.join(refDir, f), 'utf8');
      const { frontmatter } = parseSkillMd(txt, f);
      if (!frontmatter || !frontmatter['parent-skill'] || !frontmatter.purpose || frontmatter.layer === undefined || !frontmatter['load-when'])
        add('E006', `${skill}: references/${f} missing required header fields`);
    }
  }

  // E045: stable quality gate
  if (stable) {
    const q = loadQuality(skill);
    if (q && q.skillQuality < 85) add('E045', `${skill}: quality ${q.skillQuality} < 85 for maturity ${meta.maturity}`);
    // per-dimension floor (>= 50% of weight unless na)
    if (q) {
      for (const [dim, d] of Object.entries(q.dimensions || {})) {
        if ((q.notApplicable || []).includes(dim)) continue;
        if (d.score < d.max * 0.5) add('E045', `${skill}: dimension ${dim} ${d.score}/${d.max} below 50% floor`);
      }
    }
  }

  return { errors, warnings };
}

function relativeLinks(body) {
  const links = [];
  const re = /\]\(([^)]+)\)/g;
  let m;
  while ((m = re.exec(body))) {
    const target = m[1].trim();
    if (/^https?:\/\//.test(target) || target.startsWith('#')) continue;
    links.push(target);
  }
  return links;
}

export function validateAllSkills() {
  const all = loadAllAtoms();
  const errors = [];
  const warnings = [];
  for (const s of listSkills()) {
    const r = validateSkill(s, all);
    errors.push(...r.errors);
    warnings.push(...r.warnings);
  }
  return { errors, warnings };
}
