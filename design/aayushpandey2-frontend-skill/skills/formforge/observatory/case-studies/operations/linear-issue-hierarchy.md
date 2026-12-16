---
id: FF-STUDY-0002
schema_version: 1
kind: study
title: 'Linear: issue hierarchy and structural tracks'
summary: The public product surface explains work by showing a populated issue and queues.
category: operational
status: active
purposes:
- PERSUADE
- OPERATE
ambition:
- RESTRAINED
source_url: https://linear.app/
relations:
  INSPIRED_BY:
  - FF-SRC-0002
  COMPLEMENTS:
  - FF-TECH-0003
  - FF-TECH-0004
---

# Linear: issue hierarchy and structural tracks

Issue content is paired with activity and structured properties. Intake examples group work by stage.

## Transfer

Align title, status and activity on stable tracks in the promotional sample.

```css
.issue-demo { --panel: #1C222B; --ink: #F1F5FC; --rule: #697D8B; color: var(--ink); background: var(--panel); padding: 1rem; }
.issue-demo dl { display: grid; grid-template-columns: 10ch minmax(0, 1fr); gap: .55rem; }
.issue-demo dd { margin: 0; }
.issue-demo details { border-block-start: 1px solid var(--rule); padding-block-start: .6rem; }
@media (min-width: 48rem) {
  .issue-demo { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 3fr); gap: 1rem; }
  .issue-demo h2 { grid-column: 1 / -1; }
}
```

Apply the principles to issue-like work or trustworthy product demonstrations.

[FF-SRC-0002](../../sources/operations/linear-home.md) · [FF-TECH-0003](../../../atlas/product/credible-product-demo.md) · [FF-TECH-0004](../../../atlas/product/controlled-density.md)
