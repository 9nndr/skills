---
id: FF-STUDY-0003
schema_version: 1
kind: study
title: GitHub issues and query-owned counts
summary: Use query-local facets to keep a dense issue queue actionable; three public query states reveal distinct count populations.
category: operational
status: active
purposes:
- OPERATE
- EXPLORE
ambition:
- RESTRAINED
source_url: https://github.com/nodejs/node/issues
relations:
  INSPIRED_BY:
  - FF-SRC-0004
  COMPLEMENTS:
  - FF-TECH-0021
---

# GitHub issues and query-owned counts

At the same width state changed the issue rows and preserved the label facet vector; applying the label narrowed the facets.

## Transfer

Compute count and visible rows from the same cohort and keep IDs stable.

```html
<p id="queue-count" role="status"></p>
<ul id="queue"></ul>
<script>
const rows = [{ id: 'I-12', title: 'Verify receipt', state: 'open' },
  { id: 'I-13', title: 'File receipt', state: 'done' }];
const open = rows.filter(row => row.state === 'open');
document.querySelector('#queue-count').textContent = open.length + ' open';
document.querySelector('#queue').replaceChildren(...open.map(row => {
  const item = document.createElement('li'); item.dataset.id = row.id;
  item.textContent = row.title; return item;
}));
</script>
```

Signed-out Node.js issue queue at desktop and narrow widths. Exact repository badge semantics and signed-in behavior remain unverified.

[FF-SRC-0004](../../sources/operations/github-issues.md) · [FF-TECH-0021](../../../atlas/components/query-owned-queue.md)
