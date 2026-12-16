---
id: FF-TECH-0103
schema_version: 1
kind: technique
title: "Industrial utility language"
summary: "Aligned chassis bays, direct labels and controlled signal accents form a practical hardware language."
category: visual-languages
entry_type: pattern
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A control-rich product needs durable physical affordance cues."
- "Screens can reuse the same documented signal vocabulary."
avoid_when:
- "The interface would imitate a specific proprietary control layout."
- "Finishes would be used to hint at controls with no function."
parameters:
- 'Fixed: Shared labels, bay alignment and semantic status words survive every theme.'
- 'Variable: Use matte aluminum, neutral ink, tight bevels and one safety-orange accent.'
- 'Fallback: Use flat ruled groups and native controls when visual effects are unavailable.'
responsive: "390px: stack labeled bays, keeping each value beside its control. 1440px: use a fixed bay grid and aligned readouts with a consistent machining seam."
purposes: [OPERATE, LEARN, INFORM]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-SRC-0023
---

# Industrial utility language

## Mechanism

```css
.chassis {
  --metal: #D7DEDF; --ink: #202A2D; --rail: #66767A; --armed: #9B331D;
  color: var(--ink); background: var(--metal);
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr)); gap: .75rem;
  font: 500 1rem/1.4 "IBM Plex Sans", system-ui;
}
.chassis section { border: 1px solid var(--rail); padding: .85rem; }
.chassis [data-state="armed"] { color: var(--armed); font-weight: 650; }
.chassis button { min-block-size: 44px; }
```

## Verify

Align the bays and reserve signal colors for named states.

## Sources

[FF-SRC-0023](../../observatory/sources/brand-objects/te-product.md)
