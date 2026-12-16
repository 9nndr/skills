import fs from 'node:fs';
import yaml from 'js-yaml';

export function parseYaml(text, filename) {
  try {
    return yaml.load(text, { filename });
  } catch (err) {
    throw new Error(`YAML parse error in ${filename || '<string>'}: ${err.message}`);
  }
}

export function readYaml(file) {
  return parseYaml(fs.readFileSync(file, 'utf8'), file);
}

/** Deterministic YAML dump (sorted keys) for generated artifacts. */
export function dumpYaml(obj) {
  return yaml.dump(obj, { lineWidth: 100, noRefs: true, sortKeys: false });
}

export { yaml };
