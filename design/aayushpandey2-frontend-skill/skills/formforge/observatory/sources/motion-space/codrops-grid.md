---
id: FF-SRC-0031
schema_version: 1
kind: source
title: Sticky Grid Scroll breakdown
summary: The author presents a sticky stage and twelve images, with separate timeline segments for entry, expansion, textual focus and settling.
category: publication
status: active
url: https://tympanus.net/codrops/2026/03/02/sticky-grid-scroll-building-a-scroll-driven-animated-grid/
creator: Theo Plawinski, published by Codrops
purposes:
- EXPERIENCE
- INFORM
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- scroll-choreography
- sticky-layout
- sequencing
accessed_on: '2026-12-03'
license: Tutorial prose, sample assets and implementation have separate terms. No code or media imported.
redistribution: REFERENCE_ONLY
---

# Sticky Grid Scroll breakdown

## Formforge example

```css
.route { transform-origin: left; }
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: --chapters) and (timeline-scope: --chapters) {
    .chapter { timeline-scope: --chapters; }
    .steps { view-timeline: --chapters block; }
    .route { animation: draw auto linear both; animation-timeline: --chapters; animation-range: entry 30% cover 65%; }
    @keyframes draw { 0% { scale: .18 1; } 55% { scale: .76 1; } 100% { scale: 1; } }
  }
}
```

[Original resource](https://tympanus.net/codrops/2026/03/02/sticky-grid-scroll-building-a-scroll-driven-animated-grid/) · [FF-TECH-0020](../../../atlas/motion/reversible-chapter-sequence.md)
