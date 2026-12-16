import { mdTable, block } from '@php-skills/core';

function childrenOf(nodes, parentId) {
  return nodes.filter((n) => (n['parent-id'] ?? null) === parentId);
}

function roots(nodes) {
  return nodes.filter((n) => (n['parent-id'] ?? null) === null);
}

function renderNodeLine(node) {
  const label = node['branch-label'] ? `${node['branch-label']}: ` : '';
  const content = node['is-leaf'] ? `→ ${node.outcome}` : node.question;
  return `${label}${content}`;
}

function renderChildren(nodes, parentId, prefix, lines, maxDepth, depth) {
  if (depth > maxDepth) return;
  const children = childrenOf(nodes, parentId);
  children.forEach((child, i) => {
    const isLast = i === children.length - 1;
    const connector = isLast ? '└── ' : '├── ';
    lines.push(prefix + connector + renderNodeLine(child));
    const childPrefix = prefix + (isLast ? '    ' : '│   ');
    renderChildren(nodes, child.id, childPrefix, lines, maxDepth, depth + 1);
  });
}

/** Render one engine's tree as an ASCII block. */
export function renderTree(nodes, { maxDepth = 99 } = {}) {
  const lines = [];
  for (const root of roots(nodes)) {
    lines.push(root.question || root.outcome || root.title);
    renderChildren(nodes, root.id, '', lines, maxDepth, 1);
  }
  return lines.join('\n');
}

/** Compact excerpt (root + first 2 levels) for the SKILL.md Decision Engine section. */
export function renderTreeExcerpt(engineGroups) {
  const first = engineGroups.find((g) => g.nodes.length);
  if (!first) return null;
  return renderTree(first.nodes, { maxDepth: 2 });
}

/** Full references/decision-engine.md content (§6.7). */
export function renderDecisionEngine(title, engineGroups) {
  const parts = [`# Decision Engine: ${title}`, ''];
  parts.push('> Walk this engine before choosing an implementation path.', '');
  for (const g of engineGroups) {
    if (engineGroups.length > 1) parts.push(`## Engine: ${g.id}`, '');
    if (g.nodes.length) {
      parts.push('## Decision Tree', '', '```text', renderTree(g.nodes), '```', '');
    }
    if (g.matrix.length) {
      parts.push(
        '## Priority Matrix',
        '',
        mdTable(
          ['Rank', 'Option', 'Choose when', 'Avoid when'],
          g.matrix.map((r) => [r.rank, r.option, block(r['choose-when']), block(r['avoid-when'])]),
        ),
        '',
      );
    }
    if (g.table.length) {
      parts.push(
        '## Decision Table',
        '',
        mdTable(
          ['Condition', 'Action', 'Verify'],
          g.table.map((r) => [block(r.condition), block(r.action), block(r.verify)]),
        ),
        '',
      );
    }
  }
  return parts.join('\n').trimEnd() + '\n';
}
