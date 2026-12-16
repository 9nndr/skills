---
id: FF-TECH-0016
schema_version: 1
kind: technique
title: Matte frame and focal light
summary: Reserve the strongest reflection for the object that deserves attention.
category: materials
entry_type: technique
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- A product illustration, opening plate or focal media region needs depth without compromising
  text.
avoid_when:
- The reflective plane would sit beneath important text or compete with a primary action.
parameters:
- 'Fixed: Subject silhouette and independent legible caption survive every crop.'
- 'Variable: Set matte tone, light direction, highlight extent and guard space.'
- 'Fallback: Use a complete still or flat native CSS frame with the same caption.'
responsive: "390px: keep the entire silhouette and place its caption below. 1440px: use a wider off-center matte and a quiet separate reading plane."
purposes:
- EXPERIENCE
- INFORM
- PERSUADE
ambition:
- RESTRAINED
- EXPRESSIVE
intents:
- CREATE
- REDESIGN
- REFINE
- ADAPT
scope:
- COMPONENT
- SECTION
- SURFACE
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.bang-olufsen.com/en/us/speakers/beosound-level
relations:
  INSPIRED_BY:
  - FF-STUDY-0019
  - FF-SRC-0021
  IMPLEMENTED_BY:
  - FF-REC-0005
---

# Matte frame and focal light

## Mechanism

```css
.frame {
  --wall: #2A2927; --glint: #8D7767;
  background: var(--wall); padding: clamp(1rem, 4vw, 3rem); margin: 0;
}
.frame img {
  display: block; inline-size: 100%; object-fit: contain;
  background: radial-gradient(ellipse at 34% 20%, var(--glint), #302820 60%);
}
.frame figcaption { background: #F2E9D9; color: #262219; padding: .65rem; }
```

## Verify

Place the highlight on the artifact and use opaque caption stock.

## Sources

[FF-SRC-0021](../../observatory/sources/brand-objects/bno.md) · [FF-STUDY-0019](../../observatory/case-studies/objects/material-derived-focal-hierarchy.md) · [FF-REC-0005](../../laboratory/surface-study/RECIPE.md)
