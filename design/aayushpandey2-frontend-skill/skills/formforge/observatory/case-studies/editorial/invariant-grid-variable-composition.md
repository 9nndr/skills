---
id: FF-STUDY-0016
schema_version: 1
kind: study
title: Poster House Swiss Grid and structural variation
summary: Hold the alignment grammar steady while varying image weight, text mass and reading path across a series.
category: expressive
status: active
purposes:
- INFORM
- LEARN
ambition:
- EXPRESSIVE
source_url: https://access.posterhouse.org/exhibition/swiss-grid-2/
relations:
  INSPIRED_BY:
  - FF-SRC-0047
  COMPLEMENTS:
  - FF-TECH-0007
---

# Poster House Swiss Grid and structural variation

The curator describes the three Tonhalle treatments as measured images and three columns, dense text, and differently weighted columns.

## Transfer

Change the track span without shifting the shared caption axis.

```css
.edition { --span: 8; --ink: #252624; color: var(--ink); background: #F8F4E8; }
.edition[data-lead="text"] { --span: 6; }
.edition figure { margin: 0; border-block-start: 1px solid #797468; }
@media (min-width: 48rem) {
  .edition { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 1rem; }
  .edition figure { grid-column: span var(--span); }
}
```

Poster House curatorial comparisons of printed work. No reconstructed grid dimensions or live site mechanics claimed.

[FF-SRC-0047](../../sources/editorial-type/posterhouse.md) · [FF-TECH-0007](../../../atlas/visual-languages/flexible-editorial-grid.md)
