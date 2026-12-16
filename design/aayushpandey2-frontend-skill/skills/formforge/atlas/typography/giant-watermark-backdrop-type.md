---
id: FF-TECH-0087
schema_version: 1
kind: technique
title: "Giant watermark backdrop type"
summary: "Oversized ghost lettering establishes a poster grid while functional foreground text remains distinct."
category: typography
entry_type: technique
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A short word can carry the scale of a poster without carrying meaning alone."
- "Foreground controls fit on a stable solid field."
avoid_when:
- "Duplicate type would be read as competing headlines."
- "Long words or zoom would spill out of the section."
parameters:
- 'Fixed: One live heading remains the accessibility and reading source.'
- 'Variable: Use condensed display lettering at `clamp(5rem, 22vw, 26rem)` and a quiet tint.'
- 'Fallback: Hide the decorative duplicate in forced colors or when it conflicts with readable content.'
responsive: "390px: crop the watermark behind the lower matte area and keep the full heading legible. 1440px: run large lettering from edge to edge behind an off-center foreground panel."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.pentagram.com/work/the-public-theater
relations:
  INSPIRED_BY:
  - FF-SRC-0024
---

# Giant watermark backdrop type

## Mechanism

```css
.poster { position: relative; isolation: isolate; overflow: clip; color: #221C19; background: #F5E9D6; }
.poster .watermark {
  position: absolute; z-index: -1; inset: 0 auto auto 0;
  color: #D7C7AC; pointer-events: none;
  font: 900 clamp(8rem, 38vi, 32rem)/.8 "Archivo Black", "Arial Black", sans-serif;
  white-space: nowrap;
}
.poster h1 { font: 800 clamp(2rem, 8vi, 5rem)/1 system-ui; }
```

## Verify

Use an aria-hidden watermark layer and give functional copy a distinct face.

## Sources

[FF-SRC-0024](../../observatory/sources/brand-objects/public.md) · [FF-REC-0012](../../laboratory/diagonal-split-hero/RECIPE.md)
