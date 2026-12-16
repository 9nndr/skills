---
id: FF-SRC-0001
schema_version: 1
kind: source
title: Grids by Obys
summary: Indexed project text on column, canon, rectangular and nonstandard grids.
category: website
status: active
url: https://grids.obys.agency/
creator: Obys Agency
purposes:
- LEARN
- INFORM
- EXPERIENCE
ambition:
- EXPRESSIVE
topics:
- composition
accessed_on: '2026-12-03'
redistribution: REFERENCE_ONLY
---

# Grids by Obys

## Formforge example

```css
.coordinates {
  --step: 32px; --mark: #576973; --ground: #F5F7F5;
  background-color: var(--ground);
  background-image: linear-gradient(var(--mark),var(--mark)), linear-gradient(90deg,var(--mark),var(--mark));
  display: grid; gap: var(--step);
}
.coordinates {
  background: radial-gradient(circle at 1px 1px, var(--mark) 1px, transparent 1.5px)
    0 0 / var(--step) var(--step), var(--ground);
}
.coordinates > h2 { border-block-start: 1px solid var(--mark); }
```

[Original resource](https://grids.obys.agency/) · [Structural teardown](../../case-studies/editorial/obys-grid-seams.md) · [FF-TECH-0094](../../../atlas/visual-effects/hairline-rule-intersection-ticks.md)
