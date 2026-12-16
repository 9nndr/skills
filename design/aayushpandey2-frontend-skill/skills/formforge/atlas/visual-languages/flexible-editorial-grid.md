---
id: FF-TECH-0007
schema_version: 1
kind: technique
title: Flexible editorial grid
summary: Keep shared alignment and metadata roles while changing which part of an edition leads.
category: visual-languages
entry_type: visual-language
taste_theme: "T01 Swiss"
status: active
compatibility: Works with native Grid and meaningful source order inside the existing design system.
select_when:
- A publication or program series needs recognition across different content structures.
- Figures, arguments and comparisons take turns leading a reader through an edition.
avoid_when:
- A stable interaction task depends on controls appearing in the same order and position.
- Mandatory metadata or reading order cannot survive the proposed alignment changes.
parameters:
- 'Fixed: Keep content edges, metadata roles and the shared alignment seam.'
- 'Variable: Adjust lead, span, density and supporting image role within the modular grid.'
- 'Fallback: Return inset captions to the common edge in ordinary document flow.'
responsive: "390px: use the edition’s source order. 1440px: reassign the lead across measured grid tracks with the same seam."
purposes: [INFORM, LEARN, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, EXPLORE, ADAPT]
scope: [SURFACE, MULTI_SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://grids.obys.agency/
relations:
  INSPIRED_BY:
  - FF-STUDY-0016
  - FF-STUDY-0001
  - FF-SRC-0001
  COMPLEMENTS:
  - FF-TECH-0001
---

# Flexible editorial grid

## Mechanism

```css
.edition { --lead: 8; --rule: #74716B; color: #252522; background: #FAF8EE; display: grid; gap: 1rem; }
.edition[data-issue="field"] { --lead: 6; }
.edition header { border-block-start: 1px solid var(--rule); }
.edition h1 { font-family: Inter, system-ui, sans-serif; }
@media (min-width: 48rem) {
  .edition { grid-template-columns: repeat(12, minmax(0, 1fr)); }
  .edition header { grid-column: 1 / -1; }
  .edition .lead { grid-column: span var(--lead); }
  .edition .index { grid-column: span calc(12 - var(--lead)); }
}
```

## Verify

Change the lead span across issues and reuse the metadata alignment.

## Sources

[FF-SRC-0001](../../observatory/sources/editorial-type/obys-grids.md) · [Swiss Grid case study](../../observatory/case-studies/editorial/invariant-grid-variable-composition.md) · [Visible structural grid](../composition/visible-structural-grid.md) · [Obys Grids study](../../observatory/case-studies/editorial/obys-grid-seams.md)
