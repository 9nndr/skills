---
id: FF-TECH-0108
schema_version: 1
kind: technique
title: "Tactile botanical studio"
summary: "Clay and linen surfaces, organic framing and humanist type establish a calm botanical studio system."
category: visual-languages
entry_type: pattern
taste_theme: "T07 Botanical"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A natural material or wellbeing subject benefits from approachable context."
- "Photography and forms tolerate soft asymmetric crops."
avoid_when:
- "Clinical precision or urgent operational alerts set the tone."
- "Organic masks would hide important object parts."
parameters:
- 'Fixed: An earthy palette keeps stable ink and state cues on every surface.'
- 'Variable: Use clay, sage and linen, one gently asymmetric crop and open humanist type.'
- 'Fallback: Use matte flat fills and complete rectangular imagery without masks or motion.'
responsive: "390px: stack reading islands and drop edge crops that conceal the subject. 1440px: use a quiet staggered mosaic with matched caption baselines."
purposes: [INFORM, EXPERIENCE, PERSUADE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.snohetta.com/projects/aesop-duke-of-york-square
relations:
  INSPIRED_BY:
  - FF-SRC-0022
---

# Tactile botanical studio

## Mechanism

```css
.studio {
  --linen: #F1E7D6; --ink: #2A3025; --clay: #A76956; --sage: #C1CBAE;
  color: var(--ink); background: var(--linen);
  font: 450 1rem/1.65 "Nunito Sans", system-ui;
}
.studio h1 { font: 600 clamp(2.5rem, 6vi, 5rem)/1 Literata, Georgia, serif; }
.studio figure { background: var(--sage); border-radius: 44% 40% 8% 10% / 16% 20% 6% 7%; padding: 1rem; }
.studio a { text-decoration-color: var(--clay); text-decoration-thickness: .12em; }
```

## Verify

Keep the clay color as an accent and use linen behind longer text.

## Sources

[FF-SRC-0022](../../observatory/sources/brand-objects/snohetta.md)
