---
id: FF-TECH-0005
schema_version: 1
kind: technique
title: Procedural line field
summary: Derive a quiet contour field from shared curves and reserve a solid reading area.
category: materials
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: Works with native HTML and CSS. Integrate with approved project tokens.
select_when:
- The product has a material or signal metaphor that the field can support.
avoid_when:
- The pattern competes with dense data or creates apparent text underlines.
parameters:
- 'Fixed: The reading panel and meaningful marks are independent of the decorative field.'
- 'Variable: Set stroke spacing, curvature, opacity and a crop that preserves hierarchy.'
- 'Fallback: Use a solid stock token when the procedural field is hidden.'
responsive: "390px: expose a cropped contour strip. 1440px: show a generous field and keep the inset text plane opaque."
purposes:
- EXPERIENCE
- INFORM
- PERSUADE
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
source_url: https://www.fffuel.co/
relations:
  USES_ASSET:
  - FF-AST-0001
  IMPLEMENTED_BY:
  - FF-REC-0003
  COMPLEMENTS:
  - FF-TECH-0001
  INSPIRED_BY:
  - FF-SRC-0076
---

# Procedural line field

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 92">
  <defs><path id="contour" d="M0 26C33 8 57 71 91 53s44-44 69-34"/></defs>
  <rect width="160" height="92" fill="#102D2A"/>
  <g fill="none" stroke="#73A899" stroke-width=".7">
    <use href="#contour" y="-12"/>
    <use href="#contour" y="0"/>
    <use href="#contour" y="12"/>
    <use href="#contour" y="24"/>
  </g>
</svg>
```

## Verify

Render shared paths through local use references and layer copy on a flat surface.

## Sources

[FF-REC-0003](../../laboratory/line-field/RECIPE.md) · [FF-TECH-0001](../composition/visible-structural-grid.md) · [FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md) · [FF-AST-0001](../../assets/line-field/ASSET.md)
