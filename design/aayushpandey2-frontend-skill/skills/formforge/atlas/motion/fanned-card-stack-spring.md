---
id: FF-TECH-0069
schema_version: 1
kind: technique
title: "Fanned card stack spring"
summary: "A bounded spring fans a colorful stack and promotes the selected card without reordering its data."
category: motion
entry_type: technique
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "A small collectible set benefits from comparing the lead card with neighbors."
- "A direct Next and Previous route is available."
avoid_when:
- "The deck hides required controls under overlapping cards."
- "The active item must remain readable during heavy looping motion."
parameters:
- 'Fixed: Card IDs and selected index stay stable.'
- 'Variable: Use up to five cards, 6–12° fan angles and a 180–280ms sampled spring.'
- 'Fallback: Show a flat ordered strip or full list under reduced motion.'
responsive: "390px: use one visible card and two explicit navigation buttons. 1440px: fan the cards inside a stable perspective stage with a reachable list view."
purposes: [EXPLORE, EXPERIENCE]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: rich
source_url: https://motion-primitives.com/docs/animated-group
relations:
  INSPIRED_BY:
  - FF-SRC-0065
---

# Fanned card stack spring

## Mechanism

```css
.hand { background: #FFFDF5; color: #1A1A2E; display: grid; isolation: isolate; padding: 2rem; }
.hand > article { grid-area: 1 / 1; transform: translateX(var(--x, 0)) rotate(var(--angle, 0deg)); }
.hand > article:first-child { --x: -1rem; --angle: -8deg; }
.hand > article:last-child { --x: 1rem; --angle: 8deg; }
.hand > [data-selected="true"] { z-index: 1; --x: 0; --angle: 0deg; }
@media (prefers-reduced-motion: no-preference) {
  .hand > article { transition: transform 420ms linear(0,.55 20%,1.09 49%,.98 74%,1); }
}
```

## Verify

Promote one card without moving its control or changing DOM order.

## Sources

[FF-SRC-0065](../../observatory/sources/brand-objects/motion-primitives.md)
