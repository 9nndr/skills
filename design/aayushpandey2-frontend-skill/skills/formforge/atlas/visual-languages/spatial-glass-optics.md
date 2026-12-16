---
id: FF-TECH-0110
schema_version: 1
kind: technique
title: "Spatial glass optics"
summary: "Bounded translucent planes, specular rims and tested tint variants create a coherent optical hierarchy."
category: visual-languages
entry_type: pattern
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A spatial surface benefits from a stable tool plane and a clear depth cue."
- "Backdrops and tint limits can be defined and tested."
avoid_when:
- "A moving viewport would make controls hard to reach or read."
- "Every surface would use a costly blur or translucent backing."
parameters:
- 'Fixed: Every reading surface and focus ring has a verified opaque alternative.'
- 'Variable: Use two depth levels, 1px specular edges, restrained P3 tint and one localized blur.'
- 'Fallback: Use opaque panes and settled layouts under reduced motion, forced colors or unsupported filters.'
responsive: "390px: use one opaque reading column with minimal rim detail. 1440px: use one stationary glass utility plane and a separately bounded content plane."
purposes: [EXPERIENCE, EXPLORE, PERSUADE]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: moderate
visual_complexity: rich
source_url: https://www.w3.org/TR/filter-effects-2/
relations:
  INSPIRED_BY:
  - FF-SRC-0084
---

# Spatial glass optics

## Mechanism

```css
.optics {
  --plane: #172538; --floating: #24364B; --ink: #F1F8FD; --edge: #8BA8C5;
  color: var(--ink); background: var(--plane);
  font: 500 1rem/1.5 "DM Sans", system-ui;
}
.optics .floating { border: 1px solid var(--edge); background: var(--floating); padding: 1rem; }
@supports (backdrop-filter: blur(9px)) {
  .optics .floating { background: #24364BEA; backdrop-filter: blur(9px); }
}
```

## Verify

Keep two surface levels, with explicit fallback fills for both.

Tool focus follows the camera offscreen → mount navigation outside the transformed stage.

## Sources

[FF-SRC-0084](../../observatory/sources/computational-data/w3c-filter-effects.md)
