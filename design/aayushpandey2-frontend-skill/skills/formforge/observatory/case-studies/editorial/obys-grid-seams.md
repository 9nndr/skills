---
id: FF-STUDY-0001
schema_version: 1
kind: study
title: 'Obys Grids: visible alignment seams'
summary: An expressive educational project uses layout systems as the subject and the teaching device.
category: expressive
status: active
purposes:
- LEARN
- INFORM
- EXPERIENCE
ambition:
- EXPRESSIVE
source_url: https://grids.obys.agency/
relations:
  INSPIRED_BY:
  - FF-SRC-0001
  COMPLEMENTS:
  - FF-TECH-0001
  - FF-TECH-0002
---

# Obys Grids: visible alignment seams

Four layout families are named. Worked examples expose structural measurements.

## Transfer

Show the column seam only where two editorial alignments meet.

```css
.spread { --paper: #F7F5ED; --ink: #272823; --rule: #7C8378; background: var(--paper); color: var(--ink); }
.spread header { border-block-start: 1px solid var(--rule); }
.spread figure { margin: 0; }
@media (min-width: 48rem) {
  .spread { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 1rem; }
  .spread header { grid-column: 2 / 9; }
  .spread figure { grid-column: 6 / -1; padding-inline-start: 1rem; border-inline-start: 1px solid var(--rule); }
}
```

Transfer the composition principle to editorial or educational surfaces.

[FF-SRC-0001](../../sources/editorial-type/obys-grids.md) · [FF-TECH-0001](../../../atlas/composition/visible-structural-grid.md) · [FF-TECH-0002](../../../atlas/composition/asymmetric-type.md)
