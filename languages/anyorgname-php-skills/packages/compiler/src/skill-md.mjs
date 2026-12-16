import fs from 'node:fs';
import path from 'node:path';
import {
  paths,
  currentVersions,
  renderFrontmatter,
  generatedHeader,
  mdTable,
  block,
  unique,
} from '@php-skills/core';
import { graphEdgesFor, graphSupersededBy } from '@php-skills/graph';
import { loadContract, contractSummary } from '@php-skills/contracts';
import { renderTreeExcerpt } from './decision-engine.mjs';

const TRUST = {
  draft: { score: 0.25, label: 'draft', policy: 'do-not-activate' },
  experimental: { score: 0.6, label: 'experimental', policy: 'warn-before-activate' },
  stable: { score: 1.0, label: 'production-ready', policy: 'activate-freely' },
  lts: { score: 1.0, label: 'lts', policy: 'prefer-on-lts' },
  deprecated: { score: 0.45, label: 'deprecated', policy: 'offer-migration' },
  archived: { score: 0.15, label: 'archived', policy: 'explicit-load-only' },
};

const STATUS = {
  draft: 'draft',
  experimental: 'review',
  stable: 'stable',
  lts: 'stable',
  deprecated: 'stable',
  archived: 'draft',
};

const REQUIRES_TYPES = new Set(['depends-on', 'extends']);
const RELATED_TYPES = new Set(['related', 'composes-with', 'see-also', 'alternative', 'conflicts-with']);

function graphFrontmatter(skill) {
  const edges = graphEdgesFor(skill);
  const requires = [];
  const related = [];
  const supersedes = [];
  const behavior = [];
  for (const e of edges) {
    if (REQUIRES_TYPES.has(e.type)) requires.push(e.to);
    else if (e.type === 'supersedes') supersedes.push(e.to);
    else if (e.type === 'constrains') behavior.push(e.to);
    else if (RELATED_TYPES.has(e.type)) related.push(e.to);
  }
  return {
    requires: unique(requires).sort(),
    related: unique(related).sort(),
    supersedes: unique(supersedes).sort(),
    behavior: unique(behavior).sort(),
  };
}

function loadQuality(skill) {
  const [pack, name] = skill.split('/');
  const file = path.join(paths.quality, pack, `${name}.json`);
  if (!fs.existsSync(file)) return null;
  try {
    const j = JSON.parse(fs.readFileSync(file, 'utf8'));
    return { score: j.skillQuality, display: j.display, 'computed-at': j.computedAt };
  } catch {
    return null;
  }
}

function synthDescription(meta, triggers) {
  const what = meta.summary
    ? block(meta.summary)
    : `${meta.title} for PHP${meta.framework ? ` and ${cap(meta.framework)}` : ''}.`;
  const when = triggers.map((t) => lowerFirst(block(t.rule).replace(/\.$/, ''))).slice(0, 6);
  const whenClause = when.length ? ` Use when ${when.join('; ')}.` : '';
  const kw = meta.tags && meta.tags.length ? ` Keywords: ${meta.tags.join(', ')}.` : '';
  let desc = `${what}${whenClause}${kw}`.replace(/\s+/g, ' ').trim();
  if (desc.length > 1024) desc = desc.slice(0, 1021).trimEnd() + '…';
  return desc;
}

function buildFrontmatter(skill, meta, routed) {
  const v = currentVersions();
  const g = graphFrontmatter(skill);
  const md = {
    author: meta.author || 'php-skills/maintainers',
    skillSchemaVersion: v.skillVersion,
    version: meta.version,
    tier: meta.tier,
    pack: meta.pack,
    status: STATUS[meta.maturity],
    maturity: meta.maturity,
    trust: TRUST[meta.maturity],
  };
  // Lifecycle + deprecation sync (§33.3)
  if (['deprecated', 'archived'].includes(meta.maturity)) {
    md.lifecycle = meta.lifecycle || (meta.maturity === 'archived' ? 'archived' : 'deprecated');
    const sup = graphSupersededBy(skill);
    const dep = { ...(meta.deprecation || {}) };
    if (sup && !dep['superseded-by']) dep['superseded-by'] = sup.by;
    if (Object.keys(dep).length) md.deprecation = dep;
  } else {
    md.lifecycle = 'active';
  }
  if (meta['review-by']) md['review-by'] = meta['review-by'];
  md.php = meta.php;
  if (meta['php-max']) md['php-max'] = meta['php-max'];
  if (meta.framework) md.framework = meta.framework;
  if (meta['framework-min']) md['framework-min'] = meta['framework-min'];
  if (meta['framework-max']) md['framework-max'] = meta['framework-max'];
  md.tags = mergeTags(meta, routed);
  if (g.requires.length) md.requires = g.requires;
  if (g.related.length) md.related = g.related;
  if (g.supersedes.length) md.supersedes = g.supersedes;
  if (g.behavior.length) md.behavior = g.behavior;
  const quality = loadQuality(skill);
  if (quality) md.quality = quality;
  const contract = contractSummary(loadContract(skill));
  if (contract) md.contract = contract;

  const fm = {
    name: meta.name,
    description: synthDescription(meta, routed.triggers),
    license: 'MIT',
  };
  if (meta.compatibility) fm.compatibility = meta.compatibility;
  fm.metadata = md;
  return fm;
}

const STRUCTURAL_TAGS = new Set([
  'activation', 'anti-trigger', 'anti-pattern', 'pitfall', 'recipe', 'example',
  'canonical', 'version', 'trigger',
]);

function mergeTags(meta, routed) {
  const fromAtoms = routed.all.flatMap((a) => a.tags || []).filter((t) => !STRUCTURAL_TAGS.has(t));
  return unique([...(meta.tags || []), ...fromAtoms]).slice(0, 12);
}

// ---- body -------------------------------------------------------------------

export function buildSkillMd(skill, meta, routed, refFiles) {
  const isT2plus = meta.tier !== '1';
  const L = [];
  L.push(renderFrontmatter(buildFrontmatter(skill, meta, routed)), '');
  L.push(generatedHeader(skill), '');
  L.push(`# ${meta.title}`, '');

  // Deprecation banner (§33.3)
  if (['deprecated', 'archived'].includes(meta.maturity)) {
    const sup = graphSupersededBy(skill);
    const dep = meta.deprecation || {};
    const target = dep['superseded-by'] || sup?.by;
    const parts = ['> **⚠ Deprecated**'];
    if (target) parts.push(`— superseded by [${target}](../../${target}/SKILL.md).`);
    if (dep.reason) parts.push(block(dep.reason));
    if (dep['remove-after']) parts.push(`Removal planned: ${dep['remove-after']}.`);
    L.push(parts.join(' '), '');
  }

  // When to use
  L.push('## When to use', '');
  for (const t of routed.triggers) L.push(`- ${block(t.rule)}`);
  L.push('');

  // When NOT to use
  L.push('## When NOT to use', '');
  for (const t of routed.antiTriggers) L.push(`- ${block(t.rule)}`);
  L.push('');

  // Core guidance
  L.push('## Core guidance', '');
  const core = routed.skillMdRules.length ? routed.skillMdRules : routed.decisionRules;
  for (const r of core) L.push(`- **${r.title}** — ${block(r.rule)}`);
  L.push('');

  // Behavior strategy blocks (ai-rules/strategy-*)
  if (routed.behaviorStrategies.length) {
    const order = [
      ['Never', 'Never'],
      ['Prefer', 'Prefer'],
      ['Avoid', 'Avoid'],
      ['Escalate', 'Escalate to user when'],
    ];
    for (const [blk, heading] of order) {
      const items = routed.behaviorStrategies.filter((a) => a.block === blk);
      if (!items.length) continue;
      L.push(`## ${heading}`, '');
      for (const a of items) L.push(`- ${block(a.rule)}`);
      L.push('');
    }
  }

  // Decision Engine excerpt (T2+)
  const excerpt = renderTreeExcerpt(routed.engineGroups);
  if (isT2plus && excerpt) {
    L.push('## Decision Engine', '');
    L.push('> Walk this section before choosing an implementation path.', '');
    L.push('```text', excerpt, '```', '');
    L.push(
      '**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.',
      '',
    );
  }

  // Recipe / Workflows
  if (routed.recipeGroups.length) {
    if (isT2plus) {
      L.push('## Workflows', '');
      for (const g of routed.recipeGroups) {
        L.push(`### Workflow: ${pretty(g.id)}`, '');
        L.push('```text', 'Progress:', ...g.steps.map((s) => `- [ ] ${firstClause(s.rule)}`), '```', '');
        g.steps.forEach((s, i) => {
          L.push(`${i + 1}. ${block(s.rule)}`);
          if (s.verify) L.push(`   - Verify: ${block(s.verify)}`);
        });
        L.push('');
      }
    } else {
      L.push('## Quick recipe', '');
      const steps = routed.recipeGroups[0].steps;
      steps.forEach((s, i) => L.push(`${i + 1}. ${block(s.rule)}${s.verify ? ` (verify: ${block(s.verify)})` : ''}`));
      L.push('');
    }
  }

  // Best practices (from core rules) — optional
  if (routed.coreRules.length) {
    L.push('## Best practices', '');
    for (const r of routed.coreRules) L.push(`- ${firstClause(r.rule)}`);
    L.push('');
  }

  // Anti-patterns (inline table)
  if (routed.antiPatterns.length) {
    L.push('## Anti-patterns', '');
    L.push(
      mdTable(
        ['Anti-pattern', 'Why it fails', 'Do instead'],
        routed.antiPatterns.map((a) => [a.title, block(a.why || a.rule), block(a.remediation || '')]),
      ),
      '',
    );
    if (refFiles['references/anti-patterns.md'])
      L.push('See [references/anti-patterns.md](references/anti-patterns.md).', '');
  }

  // Common mistakes (T1) / Debugging (T2+) from pitfalls
  if (routed.pitfalls.length) {
    if (isT2plus) {
      L.push('## Debugging', '');
      routed.pitfalls.forEach((p, i) =>
        L.push(`${i + 1}. **${p.title}** — ${block(p.why || p.rule)}${p.remediation ? ` Fix: ${block(p.remediation)}` : ''}`),
      );
      L.push('');
    } else {
      L.push('## Common mistakes', '');
      routed.pitfalls.forEach((p, i) =>
        L.push(`${i + 1}. **${p.title}** — ${block(p.rule)}${p.remediation ? ` Fix: ${block(p.remediation)}` : ''}`),
      );
      L.push('');
    }
  }

  // Performance notes (T2+)
  if (isT2plus) {
    const perf = routed.all.filter(
      (a) => (a.tags || []).includes('performance') && ['decision-rule', 'pitfall'].includes(a.type),
    );
    if (perf.length) {
      L.push('## Performance notes', '');
      for (const p of perf) L.push(`- **${p.title}** — ${block(p.rule)}`);
      L.push('');
    }
  }

  // Production checklist (T2+)
  if (isT2plus && routed.checklist.length) {
    L.push('## Production checklist', '');
    for (const c of routed.checklist) L.push(`- [ ] ${block(c.rule)}`);
    L.push('');
  }

  // Version notes
  L.push('## Version notes', '');
  if (routed.versionNotes.length) {
    for (const v of routed.versionNotes) {
      const scope = v.versions?.php ? ` (PHP ${v.versions.php})` : '';
      L.push(`- **${v.title}**${scope} — ${block(v.rule)}`);
    }
  } else {
    L.push(`- Applies to \`${meta.php}\`${meta['php-max'] ? ` … ${meta['php-max']}` : ''} per metadata.`);
  }
  L.push('');

  // Security
  L.push('## Security', '');
  const sec = routed.securityNotes;
  if (sec.length) for (const s of sec) L.push(`- **${s.title}** — ${block(s.rule)}`);
  else L.push('- Not applicable — no I/O, auth, or untrusted input.');
  L.push('');

  // Testing
  L.push('## Testing', '');
  L.push(`- Activation and decision behavior are verified in \`eval/scenarios/${skill}.yaml\`.`);
  const testRules = routed.all.filter(
    (a) => (a.tags || []).includes('testing') && a.type === 'decision-rule',
  );
  for (const t of testRules) L.push(`- ${block(t.rule)}`);
  L.push('');

  // Additional resources
  L.push('## Additional resources', '');
  for (const ref of Object.keys(refFiles).sort())
    L.push(`- [${ref}](${ref})`);
  const srcs = unique(routed.all.flatMap((a) => (a.sources || []).map((s) => s.url).filter(Boolean)));
  for (const url of srcs.slice(0, 4)) L.push(`- Official: ${url}`);
  L.push('');

  // Knowledge graph footer
  const gfm = graphFrontmatter(skill);
  if (gfm.requires.length || gfm.related.length || gfm.supersedes.length || gfm.behavior.length) {
    L.push('## Knowledge graph', '');
    if (gfm.requires.length) L.push(`**Prerequisites:** ${gfm.requires.map(link).join(', ')}  `);
    if (gfm.related.length) L.push(`**Related:** ${gfm.related.map(link).join(', ')}  `);
    if (gfm.supersedes.length) L.push(`**Supersedes:** ${gfm.supersedes.map(link).join(', ')}  `);
    if (gfm.behavior.length) L.push(`**Behavior constraints:** ${gfm.behavior.map(link).join(', ')}  `);
    L.push('', `<!-- graph-fragment: graph/fragments/${skill}.yaml -->`, '');
  }

  // Skill contract footer (§5.6.6)
  const contract = contractSummary(loadContract(skill));
  if (contract) {
    L.push('## Skill contract', '');
    if (contract.produces.length) L.push(`**Produces:** ${contract.produces.map((s) => `\`${s}\``).join(', ')}  `);
    if (contract.requires.length) L.push(`**Requires:** ${contract.requires.map((s) => `\`${s}\``).join(', ')}  `);
    const bits = [];
    if (contract.risk) bits.push(`**Risk:** ${contract.risk}`);
    if (contract.confidence !== undefined) bits.push(`**Confidence:** ${contract.confidence}`);
    if (bits.length) L.push(bits.join(' · '));
    L.push('', `<!-- contract-fragment: contracts/fragments/${skill}.yaml -->`, '');
  }

  return L.join('\n').replace(/\n{3,}/g, '\n\n').trimEnd() + '\n';
}

// helpers
function cap(s) {
  return s.charAt(0).toUpperCase() + s.slice(1);
}
function lowerFirst(s) {
  return s.charAt(0).toLowerCase() + s.slice(1);
}
function pretty(id) {
  return id.replace(/[-_]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}
function firstClause(s) {
  return block(s).split(/\.(\s|$)/)[0].trim();
}
function link(skill) {
  return `[${skill}](../../${skill}/SKILL.md)`;
}
