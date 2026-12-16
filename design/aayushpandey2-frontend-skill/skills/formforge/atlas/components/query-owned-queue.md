---
id: FF-TECH-0021
schema_version: 1
kind: technique
title: Query-owned queue
summary: Derive count labels from the named query cohort and selection from stable record IDs.
category: components
entry_type: component
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- People need to triage records, combine filters and operate on a chosen set.
avoid_when:
- A small, stable list benefits from a simpler group with no batch controls.
parameters:
- 'Fixed: The base query, facet population, stable IDs and recovery action stay explicit.'
- 'Variable: Choose the facet windows and how hidden selection is surfaced.'
- 'Fallback: Keep a native filtered list with named counts and a clear recovery path.'
responsive: "390px: group the query and each record before optional details. 1440px: align query-owned facets and action columns with the record list."
purposes:
- OPERATE
- INFORM
ambition:
- PRESERVE
- RESTRAINED
intents:
- CREATE
- REDESIGN
- REFINE
- ADAPT
scope:
- COMPONENT
- SECTION
- SURFACE
technical_complexity: moderate
visual_complexity: moderate
source_url: https://linear.app/
relations:
  IMPLEMENTED_BY:
  - FF-REC-0002
  INSPIRED_BY:
  - FF-STUDY-0003
  - FF-STUDY-0004
  - FF-STUDY-0006
  - FF-STUDY-0007
  - FF-SRC-0002
---

# Query-owned queue

## Mechanism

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
<style>#queue-count { background: #09090B; color: #F4F4F5; }</style>
```

## Verify

Compute count and visible rows from the same cohort and keep IDs stable.

## Sources

[FF-SRC-0002](../../observatory/sources/operations/linear-home.md) · [FF-STUDY-0003](../../observatory/case-studies/operations/query-owned-counts.md) · [FF-STUDY-0004](../../observatory/case-studies/operations/table-action-scope.md) · [FF-STUDY-0006](../../observatory/case-studies/operations/lifecycle-and-review.md) · [FF-STUDY-0007](../../observatory/case-studies/operations/task-action-signals.md) · [FF-REC-0002](../../laboratory/operational-queue/RECIPE.md)
