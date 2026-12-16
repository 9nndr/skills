---
id: FF-TECH-0001
schema_version: 1
kind: technique
title: Visible structural grid
summary: Expose a few composition seams to connect an editorial argument with its layout.
category: composition
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: Works with native HTML and CSS. Integrate with approved project tokens.
select_when:
- Alignment explains a relationship between prose and a specimen.
avoid_when:
- Guide lines compete with text or controls.
parameters:
- 'Fixed: The figure, caption and prose preserve a single reading sequence.'
- 'Variable: Expose at most two structural seams, with 1px rules and one quiet gutter token.'
- 'Fallback: Use the same meaningful order with the decorative guides hidden.'
responsive: "390px: stack prose, figure and caption. 1440px: align them to a shared 12-track seam."
purposes:
- INFORM
- EXPERIENCE
- LEARN
ambition:
- RESTRAINED
- EXPRESSIVE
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
  USES_ASSET:
  - FF-AST-0002
  INSPIRED_BY:
  - FF-STUDY-0001
  - FF-SRC-0001
  IMPLEMENTED_BY:
  - FF-REC-0001
  COMPLEMENTS:
  - FF-TECH-0002
---

# Visible structural grid

## Mechanism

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

## Verify

Expose only seams that align real content.

## Sources

[FF-SRC-0001](../../observatory/sources/editorial-type/obys-grids.md) · [FF-STUDY-0001](../../observatory/case-studies/editorial/obys-grid-seams.md) · [FF-REC-0001](../../laboratory/editorial-grid/RECIPE.md) · [FF-TECH-0002](asymmetric-type.md) · [FF-AST-0002](../../assets/registration-plate/ASSET.md)
