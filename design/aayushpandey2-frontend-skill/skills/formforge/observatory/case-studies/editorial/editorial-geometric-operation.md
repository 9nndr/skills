---
id: FF-STUDY-0012
schema_version: 1
kind: study
title: MIT Technology Review and one editorial crop operation
summary: Repeat one geometric operation across pictures, display type and information callouts while leaving the reading structure legible.
category: expressive
status: active
purposes:
- INFORM
- EXPERIENCE
ambition:
- EXPRESSIVE
source_url: https://www.pentagram.com/work/mit-technology-review
relations:
  INSPIRED_BY:
  - FF-SRC-0016
  COMPLEMENTS:
  - FF-TECH-0001
---

# MIT Technology Review and one editorial crop operation

Pentagram describes a 45-degree geometry carried from the monogram through imagery, type and callouts.

## Transfer

Expose only seams that align real content.

```css
.spread {
  --rule: #65717C; --tracks: 4;
  display: grid; grid-template-columns: repeat(var(--tracks), minmax(0, 1fr));
  gap: 1rem;
}
.spread > header { grid-column: 1 / -1; border-block-start: 1px solid var(--rule); }
.spread > figure { margin: 0; grid-column: 2 / -1; padding-inline-start: .75rem; border-inline-start: 1px solid var(--rule); }
@media (min-width: 48rem) { .spread { --tracks: 12; } .spread > figure { grid-column-start: 5; } }
```

Pentagram documentation and published cover frame. Live publication CSS, fonts and responsive navigation outside scope.

[FF-SRC-0016](../../sources/editorial-type/pentagram-mit.md) · [FF-TECH-0001](../../../atlas/composition/visible-structural-grid.md)
