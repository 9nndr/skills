---
id: FF-TECH-0071
schema_version: 1
kind: technique
title: "Bold monoline stamp emblem"
summary: "An oversized geometric vector seal punctuates a poster as a hard-edged section anchor."
category: objects
entry_type: pattern
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A civic or cultural section needs an author-owned emblem."
- "A simple silhouette can survive one-color production."
avoid_when:
- "The mark would imply an unaffiliated official credential."
- "The outline resembles a control without a destination."
parameters:
- 'Fixed: Any authority claim has a visible truthful name.'
- 'Variable: Use one 3–5px ink stroke, one strong corner or circle and a clear edge.'
- 'Fallback: Use a standard ink outline and visible label in monochrome.'
responsive: "390px: place a small emblem in normal flow above its section heading. 1440px: anchor a large seal to the outer grid edge beside the lead title."
purposes: [PERSUADE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.pentagram.com/work/the-public-theater
relations:
  USES_ASSET:
  - FF-AST-0007
  INSPIRED_BY:
  - FF-SRC-0024
---

# Bold monoline stamp emblem

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" aria-hidden="true">
  <circle cx="48" cy="48" r="43" fill="#F9F3D8" stroke="#292620" stroke-width="4"/>
  <g stroke="#292620" stroke-width="4" fill="none">
    <circle cx="48" cy="48" r="35"/>
    <path d="M27 63 48 27l21 36H27Z"/>
    <path d="M40 55h16M48 39v8"/>
  </g>
  <circle cx="48" cy="68" r="2" fill="#292620"/>
</svg>
```

## Verify

Mark the seal decorative when the section name is already visible.

## Sources

[FF-SRC-0024](../../observatory/sources/brand-objects/public.md) · [FF-AST-0007](../../assets/kinetic-stamp-seal/ASSET.md)
