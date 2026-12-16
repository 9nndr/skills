---
id: FF-TECH-0002
schema_version: 1
kind: technique
title: Asymmetric typography
summary: Offset a display block against a quiet measure while keeping a clear reading sequence.
category: composition
entry_type: technique
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: Works with native HTML and CSS. Integrate with approved project tokens.
select_when:
- A distinct editorial hierarchy warrants one prominent offset.
avoid_when:
- The offset separates labels from controls or leaves too little room for localization.
parameters:
- 'Fixed: The live headline precedes the figure and its caption.'
- 'Variable: Choose one unequal track split and a stable type measure.'
- 'Fallback: Remove the offset before reducing type or the control target.'
responsive: "390px: stack the text first and remove the offset. 1440px: use a counterweighted second track and keep the ink seam visible."
purposes:
- EXPERIENCE
- INFORM
- PERSUADE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
intents:
- CREATE
- REDESIGN
- REFINE
- EXPLORE
- ADAPT
scope:
- SECTION
- SURFACE
technical_complexity: moderate
visual_complexity: moderate
source_url: https://grids.obys.agency/
relations:
  INSPIRED_BY:
  - FF-STUDY-0001
  - FF-SRC-0001
  IMPLEMENTED_BY:
  - FF-REC-0001
  COMPLEMENTS:
  - FF-TECH-0001
---

# Asymmetric typography

## Mechanism

```css
.spread { color: #000000; background: #FFFFFF; display: grid; gap: 1rem; }
.spread h1 {
  max-inline-size: 12ch;
  font: 800 clamp(2.5rem, 1rem + 5vi, 6rem)/.95 Syne, system-ui, sans-serif;
  overflow-wrap: anywhere;
}
@media (min-width: 48rem) {
  .spread { grid-template-columns: repeat(12, minmax(0, 1fr)); }
  .spread h1 { grid-column: 2 / 10; }
  .spread p { grid-column: 6 / 11; max-inline-size: 55ch; }
}
```

## Verify

Keep the headline first in the DOM and offset only on wide screens.

## Sources

[FF-SRC-0001](../../observatory/sources/editorial-type/obys-grids.md) · [FF-STUDY-0001](../../observatory/case-studies/editorial/obys-grid-seams.md) · [FF-REC-0001](../../laboratory/editorial-grid/RECIPE.md) · [FF-TECH-0001](visible-structural-grid.md)
