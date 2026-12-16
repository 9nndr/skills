---
id: FF-TECH-0030
schema_version: 1
kind: technique
title: "Dithered bitmap field"
summary: "A tiled Bayer threshold pattern steps from sparse pixel dots to a dense retro edge."
category: backgrounds
entry_type: technique
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A terminal-themed stage needs texture outside its work area."
- "The silhouette can read in one-bit geometry."
avoid_when:
- "A photograph depends on fine tonal gradation."
- "The tile would be scaled fractionally over changing zoom."
parameters:
- 'Fixed: Tile coordinates stay on integer CSS pixels.'
- 'Variable: Use a 4×4 threshold ordering at 2px per cell, with an optional 8px or 13px second repeat in a separate edge strip.'
- 'Fallback: Use a solid charcoal border when pixels blur or forced colors apply.'
responsive: "390px: keep a single 16px dither border below the pane. 1440px: use two density bands around a solid center."
purposes: [EXPERIENCE, EXPLORE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.fffuel.co/
relations:
  USES_ASSET:
  - FF-AST-0013
  INSPIRED_BY:
  - FF-SRC-0076
---

# Dithered bitmap field

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 32" shape-rendering="crispEdges">
  <defs>
    <pattern id="bayer" width="4" height="4" patternUnits="userSpaceOnUse">
      <path d="M0 0h1v1H0z M2 2h1v1H2z M2 0h1v1H2z M0 2h1v1H0z" fill="#85E8A0"/>
    </pattern>
  </defs>
  <path d="M0 0h64v32H0z" fill="#101D15"/>
  <path d="M32 0h32v32H32z" fill="url(#bayer)"/>
</svg>
```

## Verify

Use a 4px repeat at integer multiples to preserve pixel edges.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md) · [FF-AST-0013](../../assets/pixel-pulse-grid/ASSET.md)
