---
id: FF-TECH-0075
schema_version: 1
kind: technique
title: "Pixel-art status mascot"
summary: "A tiny integer-scaled sprite adds recognizable character to named status states."
category: objects
entry_type: pattern
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "The status set has a small number of stable meanings."
- "A playful visual asset can sit beside a real text label."
avoid_when:
- "Users must parse the sprite alone to know which error occurred."
- "Rendering requires arbitrary fractional scale and live filters."
parameters:
- 'Fixed: Every mascot pose has an unambiguous status label.'
- 'Variable: Use a 16×16 or 24×24 unit grid and an integer display multiple.'
- 'Fallback: Keep the text and a solid status bullet when graphics are unavailable.'
responsive: "390px: use the base icon size beside a wrapped state label. 1440px: scale the icon by an integer only in a dedicated status slot."
purposes: [OPERATE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.w3.org/TR/SVG2/
relations:
  INSPIRED_BY:
  - FF-SRC-0076
---

# Pixel-art status mascot

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8" width="32" height="32"
     shape-rendering="crispEdges" aria-hidden="true">
  <rect width="8" height="8" fill="#142018"/>
  <path d="M2 1h4v1h1v5H1V2h1z" fill="#98EB9F"/>
  <path d="M2 3h1v1H2z M5 3h1v1H5z" fill="#142018"/>
  <path d="M2 5h1v1h2V5h1v2H2z" fill="#142018"/>
  <path d="M5 1h1v1H5z" fill="#C7F8CC"/>
</svg>
```

## Verify

Put the status word next to the sprite and scale by whole-pixel multiples.

Two statuses share a silhouette → change the pose and keep the explicit words.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md)
