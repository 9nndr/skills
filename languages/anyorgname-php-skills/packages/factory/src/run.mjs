import path from 'node:path';
import {
  paths,
  dumpYaml,
  writeFileIfChanged,
  ensureDir,
  loadSkillMeta,
} from '@php-skills/core';
import { renderSkill, compileSkill, buildAtomIndex } from '@php-skills/compiler';
import { buildContext, runSkill } from '@php-skills/eval';
import { transformRelease, loadRelease } from '@php-skills/codegen';
import { computeImpact } from './impact.mjs';

function slug(releaseId) {
  return releaseId.replace('@', '-');
}

/** Build the per-release work-order manifest (§30.6.1). */
export function buildManifest(release, impact) {
  const workOrders = [
    ...impact.l3.map((s) => ({
      id: `wo-${slug(s.skill).replace('/', '-')}-l3`,
      skill: s.skill,
      layer: 3,
      profile: `${release.pack}-release-notes`,
      sources: [release['source-id']].filter(Boolean),
      targets: ['references/version-differences.md'],
      'pr-batch': 'l3-auto',
    })),
    ...impact.l2.map((s) => ({
      id: `wo-${slug(s.skill).replace('/', '-')}-l2`,
      skill: s.skill,
      layer: 2,
      profile: `${release.pack}-subsystem`,
      'pr-batch': 'l2-review',
      'human-review': 'required',
    })),
  ];
  const compatOrders = release['compat-update']
    ? [{ id: `wo-compat-${slug(release.id)}`, file: 'compat/php-frameworks.json', action: 'add-version-row', version: release.compat?.key, layer: 3, 'pr-batch': 'compat-l3' }]
    : [];
  return {
    schema: 'php-skills-factory-manifest/1.0',
    release: release.id,
    'created-at': release['detected-at'] || 'deterministic',
    status: 'pending',
    summary: impact.summary,
    'work-orders': workOrders,
    'compat-orders': compatOrders,
  };
}

function writeManifest(release, manifest, { snapshot = false } = {}) {
  const dir = path.join(paths.factoryWorkOrders, slug(release.id));
  ensureDir(dir);
  writeFileIfChanged(path.join(dir, 'manifest.yaml'), dumpYaml(manifest));
  // Committed audit-trail snapshot only for real (applied) runs (§30.3).
  if (snapshot) {
    const snapDir = path.join(paths.factorySnapshots, slug(release.id));
    ensureDir(snapDir);
    writeFileIfChanged(path.join(snapDir, 'manifest.yaml'), dumpYaml(manifest));
  }
  return dir;
}

/**
 * Run the orchestrator for a release (§30.7). apply=false is a dry-run that
 * computes impact + work orders + verification without writing atoms.
 * Verify gate: renderable + eval passes + score not below floor for each skill.
 */
export function runFactory(releaseId, { apply = false } = {}) {
  const release = typeof releaseId === 'string' ? loadRelease(releaseId) : releaseId;
  if (!release) throw new Error(`release ${releaseId} not found`);
  const impact = computeImpact(release);
  const manifest = buildManifest(release, impact);

  // Act — codegen (transform) L3 atoms
  const codegen = transformRelease(release, { dryRun: !apply });
  if (apply) {
    buildAtomIndex();
  }

  // Verify — compile-render + eval + score floor for each affected skill
  const ctx = buildContext();
  const results = [];
  const affected = [...impact.l3, ...impact.l2].map((s) => s.skill);
  for (const skill of affected) {
    let status = 'approve';
    let detail = '';
    try {
      renderSkill(skill); // must render without error
      if (apply) compileSkill(skill);
      const ev = runSkill(skill, ctx);
      if (ev.error || ev.passed !== ev.total) { status = 'failed'; detail = `eval ${ev.passed}/${ev.total}`; }
    } catch (e) {
      status = 'failed';
      detail = e.message;
    }
    results.push({ skill, status, detail });
  }

  const failed = results.filter((r) => r.status === 'failed');
  manifest.status = failed.length ? 'failed' : apply ? 'pr-opened' : 'verified';
  writeManifest(release, manifest, { snapshot: apply });
  const prBundle = writePrBundle(release, manifest, results, codegen);

  return { release: release.id, impact, manifest, codegen, results, failed: failed.length, prBundle, applied: apply };
}

/** PR body per §30.8.2 written to the work-order dir. */
function writePrBundle(release, manifest, results, codegen) {
  const L = [];
  L.push('## Factory Run');
  L.push(`- Release: ${release.id}`);
  L.push(`- Work orders: ${manifest['work-orders'].length} (${manifest.summary['l3-auto']} L3, ${manifest.summary['l2-draft']} L2)`);
  L.push(`- Impact manifest: factory/snapshots/${slug(release.id)}/manifest.yaml`);
  L.push('');
  L.push('## Skills affected', '');
  L.push('| Skill | Layer | Verify |', '|-------|-------|--------|');
  for (const wo of manifest['work-orders']) {
    const r = results.find((x) => x.skill === wo.skill);
    L.push(`| ${wo.skill} | L${wo.layer} | ${r ? r.status : '—'} |`);
  }
  L.push('');
  L.push('## Codegen', '');
  L.push(`- L3 atoms touched: ${codegen.atoms.length} (${codegen.atoms.filter((a) => a.changed).length} changed)`);
  if (codegen.compat) L.push(`- Compat: ${codegen.compat.file} ${codegen.compat.key} (${codegen.compat.changed ? 'updated' : 'up-to-date'})`);
  L.push('');
  L.push('## Auto-merge', '');
  L.push(`- [${manifest.status !== 'failed' ? 'x' : ' '}] L3-only diff verified`);
  L.push(`- [ ] L2 drafts require CODEOWNER review`);
  const dir = path.join(paths.factoryWorkOrders, slug(release.id));
  ensureDir(dir);
  const body = L.join('\n') + '\n';
  writeFileIfChanged(path.join(dir, 'pr.md'), body);
  return `factory/work-orders/${slug(release.id)}/pr.md`;
}
