---
id: FF-TECH-0099
schema_version: 1
kind: technique
title: "Soft sun dapple mask"
summary: "A static soft-edged SVG mask scatters warm botanical light into a quiet side margin."
category: visual-effects
entry_type: technique
taste_theme: "T07 Botanical"
status: active
compatibility: "Use a small local SVG mask and native CSS."
select_when:
- "A garden or studio hero needs a gentle light cue."
- "The dapple can remain beside live text on solid stock."
avoid_when:
- "Spots would obscure labels or look like measurement markers."
- "The effect depends on a continuous animated filter."
parameters:
- 'Fixed: The reading surface stays plain and opaque.'
- 'Variable: Use three to five broad irregular shapes and a single low-radius soft edge.'
- 'Fallback: Use a flat linen trim when masks are unsupported or forced colors apply.'
responsive: "390px: use one cropped patch below the content. 1440px: place the full dapple group within an outer margin."
purposes: [EXPERIENCE, PERSUADE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.fffuel.co/
relations:
  INSPIRED_BY:
  - FF-SRC-0076
---

# Soft sun dapple mask

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 96" aria-hidden="true">
  <defs><radialGradient id="dapple">
    <stop stop-color="#F9DE92" stop-opacity=".86"/><stop offset="1" stop-color="#F9DE92" stop-opacity="0"/>
  </radialGradient></defs>
  <path d="M0 0h180v96H0z" fill="#798C67"/>
  <ellipse cx="34" cy="16" rx="36" ry="14" fill="url(#dapple)" transform="rotate(17 34 16)"/>
  <ellipse cx="101" cy="57" rx="29" ry="13" fill="url(#dapple)" transform="rotate(29 101 57)"/>
  <ellipse cx="12" cy="82" rx="19" ry="13" fill="url(#dapple)"/>
</svg>
```

## Verify

Keep diffuse light out of the reading column.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md)
