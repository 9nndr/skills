---
id: FF-STUDY-0028
schema_version: 1
kind: study
title: React Bits and preserving item identity in moving galleries
summary: Treat stack order or visual curvature as presentation over stable item IDs and provide an explicit alternate path to each item.
category: expressive
status: active
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
source_url: https://reactbits.dev/components/stack
relations:
  INSPIRED_BY:
  - FF-SRC-0034
  COMPLEMENTS:
  - FF-TECH-0069
---

# React Bits and preserving item identity in moving galleries

React Bits describes a stack with timed or gesture-driven movement and visible preview options for autoplay and click behavior.

## Transfer

Promote one card without moving its control or changing DOM order.

```css
.hand { display: grid; isolation: isolate; padding: 2rem; }
.hand > article { grid-area: 1 / 1; transform: translateX(var(--x, 0)) rotate(var(--angle, 0deg)); }
.hand > article:first-child { --x: -1rem; --angle: -8deg; }
.hand > article:last-child { --x: 1rem; --angle: 8deg; }
.hand > [data-selected="true"] { z-index: 1; --x: 0; --angle: 0deg; }
@media (prefers-reduced-motion: no-preference) {
  .hand > article { transition: transform 420ms linear(0,.55 20%,1.09 49%,.98 74%,1); }
}
```

Public motion component documentation and preview. Input parity and interruption remain unverified.

[FF-SRC-0034](../../sources/motion-space/reactbits.md) · [FF-TECH-0069](../../../atlas/motion/fanned-card-stack-spring.md)
