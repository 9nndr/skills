import { readYaml } from './yaml.mjs';
import { paths } from './paths.mjs';

let cached = null;

/** Load the canonical schema version registry (knowledge/schemas/versions.yaml). */
export function loadRegistry() {
  if (!cached) cached = readYaml(paths.versionsRegistry);
  return cached;
}

export function currentVersions() {
  return loadRegistry().current;
}

export function supportedVersions() {
  return loadRegistry().supported;
}

/** Is `value` an accepted version for `surface` (e.g. 'atomVersion')? */
export function isSupported(surface, value) {
  const list = supportedVersions()[surface];
  return Array.isArray(list) && list.includes(value);
}
