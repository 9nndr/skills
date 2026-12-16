---
id: FF-TECH-0097
schema_version: 1
kind: technique
title: "Duotone blend-mode poster"
summary: "Isolated multiply and screen layers push a photograph into a hard ink-and-acid poster palette."
category: visual-effects
entry_type: technique
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Use native CSS with isolated blend layers."
select_when:
- "A silhouette or high-contrast photo survives threshold-like recoloring."
- "A legal, approved photo can be altered for the campaign."
avoid_when:
- "Exact colors communicate evidence or safety."
- "Live text would inherit blending with the image."
parameters:
- 'Fixed: The original silhouette and live text stay readable.'
- 'Variable: Use one acid ink color, one near-black shadow and a clear focal range.'
- 'Fallback: Show the approved monochrome or unmodified image without blend support.'
responsive: "390px: crop around the subject and keep text before the image. 1440px: run the treated photo in a dedicated graphic block beside hard type."
purposes: [PERSUADE, EXPERIENCE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/TR/compositing-1/
relations:
  INSPIRED_BY:
  - FF-SRC-0087
---

# Duotone blend-mode poster

## Mechanism

```css
.duotone {
  --ink: #161519; --acid: #DFFF45;
  position: relative; isolation: isolate; background: var(--acid);
}
.duotone img { display: block; inline-size: 100%; filter: grayscale(1) contrast(1.25); mix-blend-mode: multiply; }
.duotone::after {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: var(--ink); mix-blend-mode: screen;
}
```

## Verify

Isolate the layers and keep the caption outside the blend group.

Important detail is crushed → adjust the photo midpoint or restore the unmodified version.

## Sources

[FF-SRC-0087](../../observatory/sources/computational-data/w3c-compositing.md)
