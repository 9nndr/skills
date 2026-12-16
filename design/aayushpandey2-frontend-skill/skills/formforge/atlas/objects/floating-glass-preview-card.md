---
id: FF-TECH-0076
schema_version: 1
kind: technique
title: "Floating glass preview card"
summary: "A viewport-clamped glass preview shows supplemental media beside an inline editorial link."
category: objects
entry_type: pattern
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "The link leads to a durable destination with the same media."
- "The preview contains useful context without required actions."
avoid_when:
- "A preview would carry the only copy of key information."
- "Screens are too short to avoid covering the trigger or focus."
parameters:
- 'Fixed: The original link and its destination remain available.'
- 'Variable: Use a 12px viewport inset, one small frost layer and a short no-preference fade.'
- 'Fallback: Anchor the card without pointer tracking under reduced motion and let touch users follow the link.'
responsive: "390px: fit a small card within the viewport and route touch to the image destination. 1440px: follow fine-pointer horizontal movement and anchor to the link for focus."
purposes: [INFORM, EXPLORE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://inclusive-components.design/tooltips-toggletips/
relations:
  INSPIRED_BY:
  - FF-SRC-0058
---

# Floating glass preview card

## Mechanism

```css
.preview { position: fixed; inline-size: min(15rem, calc(100% - 24px)); padding: .5rem; }
.preview {
  inset-inline-start: clamp(12px, var(--x, 12px), max(12px, var(--right, 12px)));
  inset-block-start: clamp(12px, var(--y, 12px), max(12px, var(--bottom, 12px)));
  border: 1px solid #859AA4; background: #EAF3F7; color: #152B36;
}
.preview img { max-inline-size: 100%; block-size: auto; }
@supports (backdrop-filter: blur(8px)) {
  .preview { background: #EAF3F7F0; backdrop-filter: blur(8px); }
}
```

## Verify

Keep the media available in flow and support dismissing any overlay on Escape.

## Sources

[FF-SRC-0058](../../observatory/sources/operations/inclusive-tooltips.md) · [FF-REC-0011](../../laboratory/cursor-media-link/RECIPE.md)
