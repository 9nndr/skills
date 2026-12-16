import fs from 'node:fs';
import path from 'node:path';
import { paths, atomDir, ensureDir, dumpYaml } from '@php-skills/core';

/** Scaffold a new skill: _skill.yaml + starter atoms + graph fragment + eval scenario. */
export function initSkill(skill) {
  const [pack, name] = skill.split('/');
  if (!pack || !name) throw new Error('skill must be <pack>/<name>');
  const dir = atomDir(skill);
  ensureDir(dir);

  const metaFile = path.join(dir, '_skill.yaml');
  if (!fs.existsSync(metaFile)) {
    fs.writeFileSync(
      metaFile,
      dumpYaml({
        name,
        pack,
        tier: '1',
        maturity: 'draft',
        version: '0.1.0',
        title: name.replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
        summary: `TODO: one-sentence WHAT for ${skill}.`,
        author: 'php-skills/maintainers',
        'review-by': '2027-01-01',
        php: '>=8.1',
        tags: [pack, name],
      }),
    );
  }

  const triggerFile = path.join(dir, `${name}.trigger-basic.yaml`);
  if (!fs.existsSync(triggerFile)) {
    fs.writeFileSync(
      triggerFile,
      dumpYaml({
        atomVersion: 3,
        id: `${name}.trigger-basic`,
        title: `Trigger: user works with ${name}`,
        type: 'trigger',
        layer: 1,
        skill,
        rule: `TODO: activation scenario for ${skill}`,
        why: 'Activation context',
        tags: [name, 'activation'],
        confidence: 'high',
        'compile-target': 'skill-md',
      }),
    );
  }

  const fragFile = path.join(paths.graphFragments, `${skill}.yaml`);
  ensureDir(path.dirname(fragFile));
  if (!fs.existsSync(fragFile)) {
    fs.writeFileSync(
      fragFile,
      dumpYaml({ skill, graphVersion: 1, schemaVersion: '1.0', edges: [] }),
    );
  }

  const evalFile = path.join(paths.evalScenarios, `${skill}.yaml`);
  ensureDir(path.dirname(evalFile));
  if (!fs.existsSync(evalFile)) {
    fs.writeFileSync(
      evalFile,
      dumpYaml({
        skill,
        evalVersion: 1,
        scenarios: [
          { prompt: `TODO positive prompt for ${name}`, 'must-activate': true },
          { prompt: `TODO another ${name} prompt`, 'must-activate': true },
          { prompt: 'Unrelated request about something else', 'must-activate': false },
        ],
      }),
    );
  }

  return { skill, dir };
}
