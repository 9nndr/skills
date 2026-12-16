---
id: FF-TECH-0095
schema_version: 1
kind: technique
title: "LED segment glow indicator"
summary: "A crisp segmented LED core carries status while a small static halo hints at powered hardware."
category: visual-effects
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "An instrument has a short stable set of operating states."
- "A visible label can accompany every indicator."
avoid_when:
- "Glow would be the only condition shown."
- "Flashing LEDs would compete with urgent information."
parameters:
- 'Fixed: A color, shape and state label agree independently.'
- 'Variable: Use 3–5px segments, a bright core and a subdued halo under 8px radius.'
- 'Fallback: Use solid borders and state words in forced colors, with no pulse under reduced motion.'
responsive: "390px: place one indicator immediately beside its status text. 1440px: align multiple indicators on the shared chassis grid."
purposes: [OPERATE, INFORM]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-SRC-0023
---

# LED segment glow indicator

## Mechanism

```css
.indicator { --lit: #F4BA55; --case: #262B28; }
.indicator::before {
  content: ""; display: inline-block; inline-size: 1.6rem; block-size: .55rem;
  margin-inline-end: .5rem;
  background: repeating-linear-gradient(90deg, var(--lit) 0 4px, var(--case) 4px 6px);
  border: 1px solid var(--case); box-shadow: 0 0 .4rem #F4BA5566;
}
@media (forced-colors: active) { .indicator::before { border-color: CanvasText; box-shadow: none; } }
```

## Verify

Pair the glowing segments with an explicit state label.

## Sources

[FF-SRC-0023](../../observatory/sources/brand-objects/te-product.md)
