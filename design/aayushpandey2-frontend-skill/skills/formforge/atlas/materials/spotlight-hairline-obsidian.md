---
id: FF-TECH-0057
schema_version: 1
kind: technique
title: "Spotlight hairline obsidian"
summary: "A restrained radial light travels only along a one-pixel obsidian card rim."
category: materials
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "A dark group needs a pointer proximity cue."
- "A static border can already mark the boundaries."
avoid_when:
- "The light is the sole focus or hover signal."
- "Bright hotspots would compete with error badges."
parameters:
- 'Fixed: A solid neutral edge and independent focus remain visible.'
- 'Variable: Use a 1px border, a 120–220px radial radius and a hard luminance ceiling.'
- 'Fallback: Use a static rim on coarse pointers, in forced colors and under reduced motion.'
responsive: "390px: use a stack and a static edge for touch-first reading. 1440px: use a two- or three-track bento with localized fine-pointer lighting."
purposes: [OPERATE, EXPLORE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://linear.app/
relations:
  INSPIRED_BY:
  - FF-SRC-0002
---

# Spotlight hairline obsidian

## Mechanism

```css
.obsidian {
  --ground: #14191E; --rim: #53636F; --spot: #AFE9FF;
  color: #F0F6FA;
  border: 1px solid transparent; border-radius: .6rem; padding: 1rem;
  background: linear-gradient(var(--ground), var(--ground)) padding-box,
    radial-gradient(circle at var(--x, 55%) var(--y, 0%), var(--spot), var(--rim) 50%) border-box;
}
@media (forced-colors: active) { .obsidian { border-color: CanvasText; } }
```

## Verify

Paint the highlight in the border box and leave the content backing flat.

## Sources

[FF-SRC-0002](../../observatory/sources/operations/linear-home.md) · [FF-REC-0009](../../laboratory/spotlight-bento/RECIPE.md)
