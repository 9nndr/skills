---
id: FF-TECH-0055
schema_version: 1
kind: technique
title: "Letterpress cotton cardstock"
summary: "A warm matte paper surface gives thin ink rules a shallow debossed ridge."
category: materials
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Archival figures and notes need one paper role."
- "Photographed material is separated from live reading text."
avoid_when:
- "Heavy surface texture would compete with fine type."
- "The surface serves as a high-contrast operational warning."
parameters:
- 'Fixed: Body type and notes use solid paper stock.'
- 'Variable: Use warm off-white, paired 1px debossed rules and faint printed grain at margins.'
- 'Fallback: Use white stock and one solid gray rule in print or forced colors.'
responsive: "390px: keep one paper sheet and move notes under their figures. 1440px: use a wide cotton margin with notes beside the plate."
purposes: [INFORM, EXPERIENCE]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: minimal
source_url: https://stripe.press/
relations:
  INSPIRED_BY:
  - FF-SRC-0014
---

# Letterpress cotton cardstock

## Mechanism

```css
.cardstock {
  --stock: #F6EDD9; --ink: #2E271E; --impression: #A8997C;
  background: var(--stock); color: var(--ink);
  padding: clamp(1rem, 4vw, 3rem);
}
.cardstock h2 { border-block-start: 1px solid var(--impression); box-shadow: 0 -1px #FFF8EB; }
@media print {
  .cardstock { background: #FFFFFF; color: #24211C; }
  .cardstock h2 { border-color: #24211C; box-shadow: none; }
}
```

## Verify

Use a shallow top ridge and keep lines legible in print.

## Sources

[FF-SRC-0014](../../observatory/sources/editorial-type/stripe.md)
