---
id: FF-TECH-0101
schema_version: 1
kind: technique
title: "Progressive edge-blur mask"
summary: "Layered backdrop filters and gradient masks soften the decorative edge of a horizontal media surface."
category: visual-effects
entry_type: technique
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Use native scrolling and guarded CSS backdrop filters and masks."
select_when:
- "A scroll rail needs a low-key depth cue at its perimeter."
- "Clear captions and controls can live above the filtered layers."
avoid_when:
- "The filter would cover essential text or a focus ring."
- "A large full-page blur exceeds the device budget."
parameters:
- 'Fixed: Focused items and labels remain sharp at every scroll position.'
- 'Variable: Use two or three narrow layers with 3–12px blur and staggered mask lengths.'
- 'Fallback: Use a static scrim or a clean unfiltered edge without supported blur and masks.'
responsive: "390px: keep a narrow blur strip and allow clear padding around the focus area. 1440px: use a wider staged perimeter while retaining a crisp center."
purposes: [EXPERIENCE, EXPLORE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/TR/filter-effects-2/
relations:
  INSPIRED_BY:
  - FF-SRC-0084
---

# Progressive edge-blur mask

## Mechanism

```css
.rail-shell { position: relative; background: #131E28; color: #EAF2F8; }
.rail { display: flex; overflow-x: auto; }
.rail-edge { pointer-events: none; position: absolute; inset: 0 auto 0 0; inline-size: 3.5rem; }
@supports (backdrop-filter: blur(4px)) and (mask-image: linear-gradient(#000000, transparent)) {
  .rail-edge { backdrop-filter: blur(4px); mask-image: linear-gradient(90deg, #000000 24%, transparent); }
  .rail-edge::after { content: ""; position: absolute; inset: 0; backdrop-filter: blur(8px);
    mask-image: linear-gradient(90deg, #000000, transparent 50%); }
}
```

## Verify

Put each layer over the decoration and leave the scroll and click path unobstructed.

Unaccelerated paint drops frames → use one static scrim.

## Sources

[FF-REC-0008](../../laboratory/progressive-blur-rail/RECIPE.md) · [FF-SRC-0084](../../observatory/sources/computational-data/w3c-filter-effects.md)
