---
id: FF-TECH-0054
schema_version: 1
kind: technique
title: "Beveled chassis recess"
summary: "Paired light and dark one-pixel edges shape a shallow aluminum control recess."
category: materials
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A control group needs a physical boundary inside a shared chassis."
- "A single consistent light direction is visible across the controls."
avoid_when:
- "Tiny repeated bevels would create glare or visual clutter."
- "The bevel would be read as an input state."
parameters:
- 'Fixed: The actual input border and focus cue remain independent.'
- 'Variable: Use two neutral 1px edges and a 2–4px inside radius.'
- 'Fallback: Use a single CanvasText border in forced colors.'
responsive: "390px: wrap controls into one recessed bay per group. 1440px: align bays along a stable machining seam."
purposes: [OPERATE, LEARN]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-SRC-0023
---

# Beveled chassis recess

## Mechanism

```css
.recess {
  --edge: #5C6972; --metal: #BEC8CE;
  padding: .7rem; border: 1px solid var(--edge); border-radius: .45rem;
  color: #17232A; background: var(--metal);
  box-shadow: inset 0 1px 1px #52616B, inset 0 -1px #F5F9FB;
}
.recess button { background: #EFF4F5; color: #17232A; border: 1px solid var(--edge); }
@media (forced-colors: active) { .recess { border-color: CanvasText; box-shadow: none; } }
```

## Verify

Keep the inset shadow decorative and preserve a visible control border.

## Sources

[FF-SRC-0023](../../observatory/sources/brand-objects/te-product.md)
