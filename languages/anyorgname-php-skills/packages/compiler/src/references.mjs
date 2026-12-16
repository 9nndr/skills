import { mdTable, block, generatedHeader } from '@php-skills/core';
import { renderDecisionEngine } from './decision-engine.mjs';

const LAYER_DEFAULT = {
  'decision-engine': 1,
  core: 2,
  'anti-patterns': 1,
  pitfalls: 2,
  examples: 2,
  'version-differences': 3,
  security: 1,
  recipes: 2,
};

const LOAD_WHEN = {
  'decision-engine': 'Agent must choose between implementation approaches',
  core: 'Agent needs the mental model and key abstractions',
  'anti-patterns': 'Agent needs to avoid known bad patterns',
  pitfalls: 'Agent hits a subtle bug or unexpected behavior',
  examples: 'Agent needs a concrete, contrastive code example',
  'version-differences': 'Agent targets a specific PHP/framework version',
  security: 'Agent handles I/O, auth, or untrusted input',
  recipes: 'Agent follows a step-by-step procedure within the skill',
};

function refHeader(skillName, purpose, layerOverride) {
  const layer = layerOverride ?? LAYER_DEFAULT[purpose] ?? 2;
  return [
    '---',
    `parent-skill: ${skillName}`,
    `purpose: ${purpose}`,
    `layer: ${layer}`,
    `load-when: ${LOAD_WHEN[purpose] || 'Agent needs detail beyond the SKILL.md summary'}`,
    '---',
    '',
  ].join('\n');
}

function wrap(skill, skillName, purpose, bodyLines, layerOverride) {
  const content =
    refHeader(skillName, purpose, layerOverride) +
    generatedHeader(skill) +
    '\n\n' +
    bodyLines.join('\n').trimEnd() +
    '\n';
  return content;
}

/**
 * Build all reference files for a skill from routed atoms.
 * Returns { 'references/x.md': content, ... } only for files with content.
 */
export function buildReferences(skill, meta, routed) {
  const name = meta.name;
  const out = {};

  // decision-engine.md (T2+ with engines)
  const hasEngine = routed.engineGroups.some(
    (g) => g.nodes.length || g.matrix.length || g.table.length,
  );
  if (hasEngine) {
    const layer = 1;
    out['references/decision-engine.md'] =
      refHeader(name, 'decision-engine', layer) +
      generatedHeader(skill) +
      '\n\n' +
      renderDecisionEngine(meta.title, routed.engineGroups);
  }

  // core.md
  if (routed.coreRules.length) {
    const lines = [`# Core guidance: ${meta.title}`, ''];
    for (const r of routed.coreRules) {
      lines.push(`## ${r.title}`, '', block(r.rule), '');
      if (r.why) lines.push(`**Why:** ${block(r.why)}`, '');
    }
    out['references/core.md'] = wrap(skill, name, 'core', lines);
  }

  // recipes.md
  if (routed.recipeGroups.length) {
    const lines = [`# Recipes: ${meta.title}`, ''];
    for (const g of routed.recipeGroups) {
      lines.push(`## Recipe: ${prettyId(g.id)}`, '');
      g.steps.forEach((s, i) => {
        lines.push(`${i + 1}. ${block(s.rule)}`);
        if (s.verify) lines.push(`   - Verify: ${block(s.verify)}`);
      });
      lines.push('');
    }
    out['references/recipes.md'] = wrap(skill, name, 'recipes', lines);
  }

  // anti-patterns.md
  if (routed.antiPatterns.length) {
    const lines = [`# Anti-patterns: ${meta.title}`, ''];
    lines.push(
      mdTable(
        ['Anti-pattern', 'Why it fails', 'Do instead'],
        routed.antiPatterns.map((a) => [a.title, block(a.why || a.rule), block(a.remediation || '')]),
      ),
    );
    out['references/anti-patterns.md'] = wrap(skill, name, 'anti-patterns', lines);
  }

  // pitfalls.md
  if (routed.pitfalls.length) {
    const lines = [`# Pitfalls: ${meta.title}`, ''];
    for (const p of routed.pitfalls) {
      lines.push(`## ${p.title}`, '', block(p.rule), '');
      if (p.why) lines.push(`**Why:** ${block(p.why)}`, '');
      if (p.remediation) lines.push(`**Fix:** ${block(p.remediation)}`, '');
    }
    out['references/pitfalls.md'] = wrap(skill, name, 'pitfalls', lines);
  }

  // examples.md (Canonical Example §18.0)
  if (routed.example) {
    out['references/examples.md'] = wrap(skill, name, 'examples', [renderExample(routed.example)]);
  }

  // version-differences.md (L3 version notes)
  if (routed.versionNotes.length) {
    const lines = [`# Version Differences: ${meta.title}`, '', '## Notes', ''];
    for (const v of routed.versionNotes) {
      const scope = v.versions?.php ? ` _(PHP ${v.versions.php})_` : '';
      lines.push(`- **${v.title}**${scope} — ${block(v.rule)}`);
    }
    lines.push('');
    out['references/version-differences.md'] = wrap(skill, name, 'version-differences', lines, 3);
  }

  // security.md (security-notes routed to references/security.md)
  const secRef = routed.securityNotes.filter((s) => s['compile-target'] === 'references/security.md');
  if (secRef.length) {
    const lines = [`# Security: ${meta.title}`, ''];
    for (const s of secRef) {
      lines.push(`## ${s.title}`, '', block(s.rule), '');
      if (s.why) lines.push(`**Why:** ${block(s.why)}`, '');
    }
    out['references/security.md'] = wrap(skill, name, 'security', lines);
  }

  return out;
}

function prettyId(id) {
  return id.replace(/[-_]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

/** Render a canonical example atom per §18.0 (GOOD → Edge Cases → BAD → WHY). */
export function renderExample(ex) {
  const lines = [`# Canonical Example: ${ex.title}`, ''];
  lines.push(`_${block(ex.context)}_`, '');
  lines.push('## GOOD', '', block(ex.good), '');
  if (ex['edge-cases'] && ex['edge-cases'].length) {
    lines.push('## Edge Cases', '');
    for (const ec of ex['edge-cases']) {
      lines.push(`### ${ec.title}`, '', `_When: ${block(ec.when)}_`, '', block(ec.code), '');
    }
  }
  lines.push('## BAD', '', block(ex.wrong), '');
  lines.push('## WHY', '', block(ex.why), '');
  return lines.join('\n');
}
