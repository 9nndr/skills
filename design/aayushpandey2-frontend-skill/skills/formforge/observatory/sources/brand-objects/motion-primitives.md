---
id: FF-SRC-0065
schema_version: 1
kind: source
title: Motion Primitives registry
summary: The maintainer repository identifies a motion component kit and provides an Animated Group registry entry.
category: documentation
status: active
url: https://motion-primitives.com/docs/animated-group
creator: Julien Thibeaut
purposes:
- PERSUADE
- EXPERIENCE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- stagger
- animated groups
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Motion Primitives registry

## Formforge example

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

[Original resource](https://motion-primitives.com/docs/animated-group) · [FF-TECH-0069](../../../atlas/motion/fanned-card-stack-spring.md)
