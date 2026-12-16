---
id: FF-TECH-0052
schema_version: 1
kind: technique
title: "Freeform spatial pinboard"
summary: "A bounded collage uses pan and zoom behind stationary glass utility controls and a readable item count."
category: composition
entry_type: pattern
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Spatial proximity illustrates relationships between media cards."
- "Every item also has a direct index entry."
avoid_when:
- "Required discovery depends on a gesture alone."
- "Free positioning would hide selection or leave the camera adrift."
parameters:
- 'Fixed: Item IDs, order, scope of count and direct links stay stable.'
- 'Variable: Use one bounded camera, 0.5–2× zoom and a fixed-radius reset control.'
- 'Fallback: Use a complete linear list and instant camera changes when motion is reduced.'
responsive: "390px: default to the linear item view and offer a separate bounded stage. 1440px: show the stage with a fixed HUD and a quick list toggle."
purposes: [EXPLORE, EXPERIENCE]
ambition: [EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: advanced
visual_complexity: rich
source_url: https://www.w3.org/TR/css-grid-2/
relations:
  INSPIRED_BY:
  - FF-SRC-0082
---

# Freeform spatial pinboard

## Mechanism

```html
<p id="board-label">Pinboard · 2 specimens</p>
<div tabindex="0" class="viewport" role="region" aria-labelledby="board-label">
  <div class="pinboard"><a href="#lichen">Lichen</a><a href="#moss">Moss</a></div>
</div>
<ul><li id="lichen">Lichen · north wall</li><li id="moss">Moss · river stone</li></ul>
<style>
.viewport { overflow: auto; max-block-size: 45dvh; }
.pinboard { display: grid; min-inline-size: 42rem; grid-template: repeat(3, 6rem) / repeat(4, 1fr); background: #EAF1EB; }
.pinboard a:nth-child(1) { grid-area: 1 / 2; }
.pinboard a:nth-child(2) { grid-area: 3 / 4; }
</style>
```

## Verify

Keep the item list available outside the scrollable stage.

## Sources

[FF-SRC-0082](../../observatory/sources/editorial-type/w3c-grid-layout.md)
