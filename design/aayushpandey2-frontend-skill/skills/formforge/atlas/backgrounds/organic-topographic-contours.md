---
id: FF-TECH-0029
schema_version: 1
kind: technique
title: "Organic topographic contours"
summary: "Uneven hand-shaped contour paths suggest terrain around a quiet clay reading plane."
category: backgrounds
entry_type: technique
taste_theme: "T07 Botanical"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A place, route or ecology subject benefits from a terrain cue."
- "Contours can remain secondary to the real location data."
avoid_when:
- "Decorative curves could be mistaken for elevations."
- "The composition needs equally paced geometric repeats."
parameters:
- 'Fixed: Contour paths carry no geographic claims.'
- 'Variable: Five to seven SVG paths, 1px strokes, sage ink and wide irregular intervals.'
- 'Fallback: Use a flat linen token in forced colors.'
responsive: "390px: expose one cropped contour group at the lower corner. 1440px: show the full terrain fan beside the reading column."
purposes: [INFORM, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.fffuel.co/
relations:
  USES_ASSET:
  - FF-AST-0014
  INSPIRED_BY:
  - FF-SRC-0076
---

# Organic topographic contours

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 100">
  <rect width="160" height="100" fill="#EEE1CE"/>
  <g fill="none" stroke="#9B6753" stroke-width=".8">
    <path d="M-4 50C9 13 52 10 78 33s39 56 86 41"/>
    <path d="M-4 62C16 24 47 22 72 44s44 60 92 40"/>
    <path d="M-4 75C18 41 47 34 65 53s50 60 99 40"/>
    <path d="M-4 86C18 54 47 47 58 64s54 60 106 40"/>
  </g>
</svg>
```

## Verify

Keep the text layer opaque over denser curves.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md) · [FF-AST-0014](../../assets/topographic-contour-wave/ASSET.md)
