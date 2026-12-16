import fs from 'node:fs';
import Ajv from 'ajv';
import { paths } from './paths.mjs';

const ajv = new Ajv({ allErrors: true, strict: false });
const compiledCache = new Map();

function loadSchema(file) {
  if (!compiledCache.has(file)) {
    const schema = JSON.parse(fs.readFileSync(file, 'utf8'));
    compiledCache.set(file, ajv.compile(schema));
  }
  return compiledCache.get(file);
}

/**
 * Validate `data` against the JSON Schema at `schemaFile`.
 * Returns { valid, errors } where errors is a list of readable strings.
 */
export function validateWithSchema(schemaFile, data) {
  const validate = loadSchema(schemaFile);
  const valid = validate(data);
  const errors = valid
    ? []
    : (validate.errors || []).map((e) => {
        const where = e.instancePath || '(root)';
        return `${where} ${e.message}${e.params && Object.keys(e.params).length ? ' ' + JSON.stringify(e.params) : ''}`;
      });
  return { valid, errors };
}

export const schemaFiles = {
  atom: paths.atomSchema,
  graphFragment: paths.graphFragmentSchema,
  evalScenario: paths.evalScenarioSchema,
  recipe: paths.recipeSchema,
  contract: paths.contractSchema,
  profile: paths.profileSchema,
  manifest: paths.manifestSchema,
  plugin: paths.pluginSchema,
  plan: paths.planSchema,
  runState: paths.runStateSchema,
};
