---
id: FF-TECH-0096
schema_version: 1
kind: technique
title: "Ink-bleed halftone plate"
summary: "A fine dot screen on decorative image margins evokes absorbent print stock without degrading captions."
category: visual-effects
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "An archival illustration suits a printed texture."
- "The main subject and annotations survive without the dot layer."
avoid_when:
- "The figure contains tiny evidence or measurements."
- "Reproduction is expected to be photographically faithful."
parameters:
- 'Fixed: Captions and data stay outside the treated image margin.'
- 'Variable: Use a restrained 3–5px pitch and faint ink alpha on warm stock.'
- 'Fallback: Show the untinted original in forced colors, print where texture breaks, or when masks fail.'
responsive: "390px: restrict halftone to a thin edge band. 1440px: include a broader dot screen along one low-detail plate edge."
purposes: [INFORM, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.fffuel.co/
relations:
  INSPIRED_BY:
  - FF-SRC-0076
---

# Ink-bleed halftone plate

## Mechanism

```css
.plate-image {
  --ink: #603E34; --paper: #F1E7D2;
  position: relative; isolation: isolate; background: var(--paper);
}
.plate-image img { display: block; inline-size: 100%; }
.plate-image::after {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(circle, var(--ink) .75px, transparent 1.2px) 0 0 / 5px 5px;
  mask-image: linear-gradient(90deg, #000000, transparent 20%, transparent 80%, #000000);
}
```

## Verify

Restrict dots to the image edge and leave the caption opaque.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md)
