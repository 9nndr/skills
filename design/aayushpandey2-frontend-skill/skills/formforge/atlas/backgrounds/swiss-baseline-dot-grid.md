---
id: FF-TECH-0024
schema_version: 1
kind: technique
title: "Swiss baseline dot grid"
summary: "Sparse dots expose the same module that aligns editorial figures, dimensions and captions."
category: backgrounds
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A facade or specimen needs visible shared measurements."
- "An 8px spacing system already governs the page."
avoid_when:
- "A second grid would contradict the content grid."
- "Precision data uses dots as marks in the same area."
parameters:
- 'Fixed: Dot and track origins share one gutter.'
- 'Variable: 8px submodule, 24px visible repeat, 1px dots and one vermilion datum.'
- 'Fallback: Use a solid paper token if dots merge at zoom.'
responsive: "390px: keep an 8px rhythm and show dots only in the side margin. 1440px: align dot origins to eight modular content tracks."
purposes: [INFORM, LEARN]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: minimal
source_url: https://grids.obys.agency/
relations:
  INSPIRED_BY:
  - FF-SRC-0001
---

# Swiss baseline dot grid

## Mechanism

```css
.spread {
  --module: 24px;
  --paper: #FAF9F4;
  --grid: #6B747A50;
  display: grid;
  gap: var(--module);
  background: radial-gradient(circle at 1px 1px, var(--grid) .8px, transparent 1.2px)
    0 0 / var(--module) var(--module), var(--paper);
}
.spread figcaption { background: var(--paper); color: #202626; }
```

## Verify

Set the dot repeat to the layout module.

## Sources

[FF-SRC-0001](../../observatory/sources/editorial-type/obys-grids.md)
