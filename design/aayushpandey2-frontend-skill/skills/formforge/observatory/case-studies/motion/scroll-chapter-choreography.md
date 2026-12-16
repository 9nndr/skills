---
id: FF-STUDY-0027
schema_version: 1
kind: study
title: Codrops Sticky Grid Scroll and assigning a purpose to each stage
summary: Separate entry, expansion, textual focus and settling, with scroll reversal that preserves a place in the chapter.
category: expressive
status: active
purposes:
- EXPERIENCE
- INFORM
ambition:
- EXPRESSIVE
source_url: https://tympanus.net/codrops/2026/03/02/sticky-grid-scroll-building-a-scroll-driven-animated-grid/
relations:
  INSPIRED_BY:
  - FF-SRC-0031
  COMPLEMENTS:
  - FF-TECH-0020
---

# Codrops Sticky Grid Scroll and assigning a purpose to each stage

The author describes twelve images, named stages and the use of GSAP, ScrollTrigger and Lenis.

## Transfer

Keep the complete route visible unless the timeline and motion preference allow enhancement.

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

Public demonstration at sampled scroll positions and author's technical breakdown. Exact timeline, easing and keyboard behavior not audited.

[FF-SRC-0031](../../sources/motion-space/codrops-grid.md) · [FF-TECH-0020](../../../atlas/motion/reversible-chapter-sequence.md)
