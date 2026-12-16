---
id: FF-TECH-0037
schema_version: 1
kind: technique
title: "Botanical earth OKLCH ramp"
summary: "Relative OKLCH derives gentle sage and clay states alongside a neutral linen reading token."
category: color
entry_type: technique
taste_theme: "T07 Botanical"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A botanical or personal workspace needs calm state variations."
- "The design already pairs each surface with an ink token."
avoid_when:
- "Raw lightness steps would substitute for contrast checks."
- "Hue alone would identify completion or an error."
parameters:
- 'Fixed: Linen and ink remain stable as swatches change.'
- 'Variable: Start with a sage base and derive controlled lightness and chroma steps around it.'
- 'Fallback: Use precomputed sRGB pairs if relative color is unsupported.'
responsive: "390px: use linen for scrolling prose and one clay or sage state fill per item. 1440px: use a second tinted column for comparison while preserving paired ink."
purposes: [INFORM, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://oklch.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0081
---

# Botanical earth OKLCH ramp

## Mechanism

```css
.samples {
  --paper: #F6EFDF; --ink: #262A21;
  --sage: oklch(.67 .07 151); --clay: oklch(.66 .10 45);
  color: var(--ink); background: var(--paper);
}
.sample { --seed: var(--sage); border: 1px solid var(--seed); background: #E4ECD9; }
.sample.clay { --seed: var(--clay); background: #F5DDCF; }
@supports (color: oklch(from red l c h)) {
  .sample { background: oklch(from var(--seed) calc(l + .23) calc(c * .45) h); }
}
```

## Verify

Use the neutral paper token behind body copy.

## Sources

[FF-SRC-0081](../../observatory/sources/computational-data/oklch-picker.md)
