---
id: FF-TECH-0074
schema_version: 1
kind: technique
title: "Hand-drawn botanical vignette"
summary: "A small irregular stem drawing marks a chapter transition on matte linen."
category: objects
entry_type: pattern
taste_theme: "T07 Botanical"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A botanical or craft subject benefits from a quiet motif."
- "A hand-authored path can stay distinct from nearby data graphics."
avoid_when:
- "A reference diagram needs scientifically accurate species features."
- "The illustration would occupy the same row as essential labels."
parameters:
- 'Fixed: The motif adds no required information.'
- 'Variable: Use one stem, up to six leaves and subdued sage or charcoal strokes.'
- 'Fallback: Use a plain rule when decorative artwork is hidden.'
responsive: "390px: center a short leaf fragment at the divider. 1440px: place the complete vignette just outside the reading column."
purposes: [INFORM, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.fffuel.co/
relations:
  USES_ASSET:
  - FF-AST-0008
  INSPIRED_BY:
  - FF-SRC-0076
---

# Hand-drawn botanical vignette

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 52" aria-hidden="true">
  <g stroke="#4D664A" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">
    <path d="M10 39C42 43 65 35 98 11" fill="none"/>
    <path d="M42 39C31 38 25 32 20 24c11 0 19 6 22 15Z" fill="#B2C69E"/>
    <path d="M59 34c2-10 7-16 16-18-1 8-7 15-16 18Z" fill="#B2C69E"/>
    <path d="M71 27c9 3 16 2 24-4-10-2-16 0-24 4Z" fill="#D9B69F"/>
  </g>
</svg>
```

## Verify

Keep the sprig decorative beside text that names the chapter.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md) · [FF-AST-0008](../../assets/self-drawing-signature/ASSET.md)
