---
id: FF-SRC-0052
schema_version: 1
kind: source
title: Codrops scroll and view timelines
summary: The tutorial distinguishes scroll progress from subject intersection with the scrollport.
category: documentation
status: active
url: https://tympanus.net/codrops/2024/01/17/a-practical-introduction-to-scroll-driven-animations-with-css-scroll-and-view/
creator: Adam Argyle / Codrops
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- view timeline
- progressive enhancement
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Codrops scroll and view timelines

## Formforge example

```css
.tilt-plate { perspective: 55rem; }
@media (prefers-reduced-motion: no-preference) {
  @supports (view-timeline: --tilt block) and (animation-range: entry 10% cover 55%) {
    .tilt-plate { view-timeline: --tilt block; }
    .tilt-plate img { animation: straighten auto linear both; animation-timeline: --tilt; animation-range: entry 10% cover 55%; }
    @keyframes straighten {
      from { transform: rotateX(12deg) scale(.94); }
      to { transform: rotateX(0) scale(1); }
    }
  }
}
```

[Original resource](https://tympanus.net/codrops/2024/01/17/a-practical-introduction-to-scroll-driven-animations-with-css-scroll-and-view/) · [FF-TECH-0068](../../../atlas/motion/scroll-driven-3d-perspective-tilt.md)
