import fs from 'node:fs';
import path from 'node:path';
import {
  paths,
  readYaml,
  dumpYaml,
  listDirs,
  listSkills,
  currentVersions,
  isSupported,
  validateWithSchema,
  schemaFiles,
  ensureDir,
} from '@php-skills/core';
import { compilePack } from '@php-skills/compiler';

// Packs owned by core (reserved) — a plugin MUST NOT redeclare these.
function corePacks() {
  return new Set(listSkills().map((s) => s.split('/')[0]));
}

export function listPlugins() {
  return listDirs(paths.plugins)
    .filter((d) => fs.existsSync(path.join(paths.plugins, d, 'plugin.yaml')))
    .sort();
}

/**
 * Resolve a plugin argument to its root dir. Accepts: a bare pack-dir name
 * (`phpstan`), a repo-relative path (`plugins/phpstan`), a cwd-relative path,
 * or an absolute path.
 */
export function resolvePluginRoot(dir) {
  if (path.isAbsolute(dir)) return dir;
  const candidates = [
    path.join(paths.plugins, dir), // bare name: plugins/<dir>
    path.resolve(paths.root, dir), // repo-relative: plugins/phpstan
    path.resolve(process.cwd(), dir),
  ];
  for (const c of candidates) if (fs.existsSync(path.join(c, 'plugin.yaml'))) return c;
  return path.join(paths.plugins, dir);
}

export function loadPlugin(dir) {
  const root = resolvePluginRoot(dir);
  const file = path.join(root, 'plugin.yaml');
  if (!fs.existsSync(file)) return null;
  return { ...readYaml(file), _root: root };
}

/** Validate a plugin tree: schema + E028/E030/E032 (+E031 warn). */
export function validatePlugin(dir) {
  const errors = [];
  const warnings = [];
  const plugin = loadPlugin(dir);
  if (!plugin) return { errors: [{ code: 'E030', message: `${dir}: plugin.yaml not found` }], warnings };

  const clean = { ...plugin };
  delete clean._root;
  const { valid, errors: schemaErrors } = validateWithSchema(schemaFiles.plugin, clean);
  if (!valid) for (const e of schemaErrors) errors.push({ code: 'E030', message: `${plugin.id}: ${e}` });

  // E030: atomVersion supported by installed core
  if (plugin.requires && !isSupported('atomVersion', plugin.requires.atomVersion)) {
    errors.push({ code: 'E030', message: `${plugin.id}: requires.atomVersion ${plugin.requires?.atomVersion} not supported by core` });
  }

  // E028: pack collision with another plugin (core-shared packs for first-party are allowed)
  const seen = new Map();
  for (const other of listPlugins()) {
    const op = loadPlugin(other);
    if (!op || op.id === plugin.id) continue;
    for (const p of op.packs || []) seen.set(p, op.id);
  }
  for (const p of plugin.packs || []) {
    if (seen.has(p)) errors.push({ code: 'E028', message: `${plugin.id}: pack '${p}' collides with plugin ${seen.get(p)}` });
  }

  // E032: non-core plugin must not claim the @php-skills/skills core package id
  if (plugin.id === '@php-skills/skills') {
    errors.push({ code: 'E032', message: `${plugin.id}: plugin cannot claim the core package namespace` });
  }

  return { errors, warnings };
}

/** Compile a plugin's packs (first-party monorepo model: atoms in the main tree). */
export function compilePlugin(dir) {
  const plugin = loadPlugin(dir);
  if (!plugin) throw new Error(`plugin.yaml not found in ${dir}`);
  const results = [];
  for (const pack of plugin.packs || []) results.push(...compilePack(pack));
  return { plugin: plugin.id, packs: plugin.packs, results };
}

/** Type-safe manifest builder for plugin authors. */
export function definePlugin(manifest) {
  return manifest;
}

/** Scaffold a new plugin tree under plugins/{name}. */
export function scaffoldPlugin(id, packs = []) {
  const name = id.replace(/^@[^/]+\//, '').replace(/[^a-z0-9-]/g, '-');
  const root = path.join(paths.plugins, name);
  ensureDir(path.join(root, 'knowledge', 'atoms'));
  ensureDir(path.join(root, 'graph', 'fragments'));
  const v = currentVersions();
  const manifest = {
    id,
    version: '0.1.0',
    license: 'MIT',
    requires: { core: '>=1.0.0 <2.0.0', atomVersion: v.atomVersion, graphVersion: v.graphVersion },
    packs: packs.length ? packs : [name],
    provides: { skills: 0 },
  };
  const file = path.join(root, 'plugin.yaml');
  if (!fs.existsSync(file)) fs.writeFileSync(file, `# schema: php-skills-plugin/1.0\n${dumpYaml(manifest)}`);
  return { id, root };
}

export { corePacks };
