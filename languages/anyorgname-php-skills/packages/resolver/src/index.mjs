import fs from 'node:fs';
import path from 'node:path';
import {
  paths,
  readYaml,
  listSkills,
  loadSkillMeta,
  validateWithSchema,
  schemaFiles,
} from '@php-skills/core';
import { knownSkills } from '@php-skills/graph';
import { parseVersion, cmp, gte, fmt } from './version.mjs';

export function loadRules() {
  return readYaml(path.join(paths.resolverRules, 'php-language.yaml'));
}
export function loadSubstitutes() {
  return readYaml(path.join(paths.resolverRules, 'substitutes.yaml'));
}
export function loadProfile(file) {
  return readYaml(file);
}
export function validateProfile(profile) {
  const { valid, errors } = validateWithSchema(schemaFiles.profile, profile);
  return valid ? [] : errors;
}

function loadFrameworks() {
  const file = path.join(paths.compat, 'php-frameworks.json');
  if (!fs.existsSync(file)) return {};
  return JSON.parse(fs.readFileSync(file, 'utf8')).frameworks || {};
}

function frameworkEntry(frameworks, name, version) {
  const fw = frameworks[name];
  if (!fw) return null;
  if (fw[version]) return { key: version, ...fw[version] };
  const want = parseVersion(version);
  for (const [key, val] of Object.entries(fw)) {
    if (want && cmp(parseVersion(key), want) === 0) return { key, ...val };
  }
  return null;
}

/**
 * Resolve a profile into a Constraints Manifest (§34.4).
 * Returns the manifest object (with `errors` populated on invalid stacks).
 */
export function resolve(profile) {
  const strict = profile.constraints?.strict !== false;
  const phpV = parseVersion(profile.php);
  const frameworks = loadFrameworks();
  const errors = [];
  const warnings = [];

  // Step 1 — stack validation (R001)
  let effectivePhp = phpV;
  if (profile.framework?.name && profile.framework?.version) {
    const entry = frameworkEntry(frameworks, profile.framework.name, profile.framework.version);
    if (entry && entry['php-min']) {
      const min = parseVersion(entry['php-min']);
      if (phpV && cmp(phpV, min) < 0) {
        errors.push({
          code: 'R001',
          message: `${cap(profile.framework.name)} ${profile.framework.version} requires PHP >= ${entry['php-min']} (compat/php-frameworks.json)`,
          profile: { php: profile.php, framework: `${profile.framework.name}@${profile.framework.version}` },
          fix: `Raise php to >= ${entry['php-min']} OR downgrade framework`,
        });
      }
    } else if (!entry) {
      warnings.push({ code: 'R002', message: `Unknown framework version ${profile.framework.name}@${profile.framework.version}; skipping stack cross-check` });
    }
  }

  const manifest = {
    schema: 'php-skills-constraints-manifest/1.0',
    'profile-hash': hash(JSON.stringify(profile)),
    effective: {
      php: fmt(effectivePhp),
      framework: profile.framework ? `${profile.framework.name}@${profile.framework.version}` : null,
    },
    errors,
    blocked: [],
    allowed: [],
    substitutes: [],
    warnings,
    'skill-filter': { exclude: [], deprioritize: [] },
  };

  if (errors.length && strict) return manifest; // stop on invalid stack

  // Step 3 — feature resolution
  const rules = loadRules();
  for (const f of rules.features || []) {
    const intro = parseVersion(f.introduced);
    if (phpV && gte(phpV, intro)) manifest.allowed.push(f.id);
    else manifest.blocked.push({ id: f.id, since: f.introduced, reason: `${f.id} requires PHP ${f.introduced}+`, detect: f.detect || [] });
  }

  // Step 4 — substitutes for blocked features
  const subs = loadSubstitutes().substitutes || [];
  const skills = knownSkills();
  const blockedIds = new Set(manifest.blocked.map((b) => b.id));
  for (const s of subs) {
    if (!blockedIds.has(s.blocked)) continue;
    if (s.skill && !skills.has(s.skill)) {
      warnings.push({ code: 'R003', message: `substitute skill ${s.skill} for ${s.blocked} not found in graph` });
    }
    manifest.substitutes.push({ blocked: s.blocked, use: s.summary, skill: s.skill, pattern: s.pattern });
  }

  // Step 5 — skill filter (exclude skills whose min PHP exceeds effective)
  for (const skill of listSkills()) {
    const meta = loadSkillMeta(skill);
    if (!meta?.php) continue;
    const min = parseVersion(meta.php);
    if (phpV && min && cmp(min, phpV) > 0) manifest['skill-filter'].exclude.push(skill);
  }
  manifest['skill-filter'].exclude.sort();

  return manifest;
}

/** Human-readable manifest rendering (§34.8). */
export function formatHuman(manifest) {
  const L = [];
  L.push('Compatibility Resolver — Constraints Manifest');
  L.push('──────────────────────────────────────────────');
  L.push(`Effective: PHP ${manifest.effective.php}${manifest.effective.framework ? ` · ${manifest.effective.framework}` : ''}`);
  L.push('');
  if (manifest.errors.length) {
    L.push('🔴 Stack errors:');
    for (const e of manifest.errors) L.push(`   • [${e.code}] ${e.message}  → ${e.fix}`);
    return L.join('\n');
  }
  L.push(`🔴 Blocked (${manifest.blocked.length}):`);
  for (const b of manifest.blocked.slice(0, 12)) {
    const sub = manifest.substitutes.find((s) => s.blocked === b.id);
    L.push(`   • ${b.id.padEnd(28)} → ${sub ? sub.use : 'no substitute'}${sub?.skill ? ` (${sub.skill})` : ''}`);
  }
  L.push('');
  L.push(`🟢 Allowed (${manifest.allowed.length}): ${manifest.allowed.slice(0, 8).join(', ')}${manifest.allowed.length > 8 ? ', …' : ''}`);
  if (manifest['skill-filter'].exclude.length) {
    L.push('');
    L.push(`⚠️  Skills excluded: ${manifest['skill-filter'].exclude.join(', ')}`);
  }
  return L.join('\n');
}

/** Validate manifest shape against manifest schema. */
export function validateManifest(manifest) {
  const { valid, errors } = validateWithSchema(schemaFiles.manifest, manifest);
  return valid ? [] : errors;
}

function cap(s) {
  return s.charAt(0).toUpperCase() + s.slice(1);
}
function hash(str) {
  let h = 0;
  for (let i = 0; i < str.length; i++) h = (Math.imul(31, h) + str.charCodeAt(i)) | 0;
  return (h >>> 0).toString(16).padStart(8, '0');
}

export { parseVersion, cmp, gte, fmt };
export { runResolverEval } from './eval.mjs';
