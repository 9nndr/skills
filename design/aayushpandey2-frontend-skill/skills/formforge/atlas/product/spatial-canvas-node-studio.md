---
id: FF-TECH-0084
schema_version: 1
kind: technique
title: "Spatial canvas node studio"
summary: "A node work surface layers static glass utilities over a bounded camera, a minimap and an equivalent list."
category: product
entry_type: pattern
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Spatial positions and relationships are meaningful to editing."
- "Every item can be selected and edited through a linear route."
avoid_when:
- "Editing or discovery relies solely on pan or drag."
- "Fixed frosted tools would repeatedly cover the selected node."
parameters:
- 'Fixed: The model, selection and camera are independent with stable node IDs.'
- 'Variable: Use one transform camera, a bounded working extent and persistent zoom and reset controls.'
- 'Fallback: Use an equivalent list editor and instant camera changes under reduced motion.'
responsive: "390px: open the list editor first and show the canvas as an optional view. 1440px: expose the canvas and a stable side minimap with a direct list toggle."
purposes: [OPERATE, EXPLORE, EXPERIENCE]
ambition: [EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: advanced
visual_complexity: rich
source_url: https://bruno-simon.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0027
---

# Spatial canvas node studio

## Mechanism

```html
<nav aria-label="Node list"><ul><li><a href="#intake">Intake</a></li><li><a href="#out">Output</a></li></ul></nav>
<div class="camera" tabindex="0" role="region" aria-label="Node canvas">
  <div class="nodes"><article id="intake" tabindex="-1">Intake</article><article id="out" tabindex="-1">Output</article></div>
</div>
<style>
.camera { overflow: auto; max-block-size: 45dvh; border: 1px solid #647681; }
.nodes { display: flex; min-inline-size: 40rem; gap: 9rem; padding: 3rem; }
.nodes article:target { outline: 3px solid #196BB2; }
</style>
```

## Verify

Expose nodes through the same anchor targets in the canvas and accessible list.

## Sources

[FF-SRC-0027](../../observatory/sources/motion-space/bruno.md)
