---
id: FF-STUDY-0036
schema_version: 1
kind: study
title: Spatial 3D gallery and scroll-driven editorial canvas
summary: Use depth to orient a collection while keeping a full in-flow reading path.
category: expressive
status: active
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPERIMENTAL
source_url: https://www.w3.org/TR/scroll-animations-1/
relations:
  INSPIRED_BY:
  - FF-SRC-0003
  - FF-SRC-0052
  COMPLEMENTS:
  - FF-TECH-0068
  - FF-REC-0008
---

# Spatial 3D gallery and scroll-driven editorial canvas

Atmospheric Depth Gallery documents depth-layered images and velocity-reactive movement. Sticky Grid Scroll stages an image grid around scroll progress.

## Transfer

Rotate the image rather than its focusable caption or surrounding controls.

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

Publisher articles inspected. Runtime motion, GPU load and accessibility of the reference demos were outside scope.

[FF-SRC-0003](../../sources/motion-space/w3c-view-timelines.md) · [FF-SRC-0052](../../sources/motion-space/codrops-scroll-timelines.md) · [FF-TECH-0068](../../../atlas/motion/scroll-driven-3d-perspective-tilt.md) · [FF-REC-0008](../../../laboratory/progressive-blur-rail/RECIPE.md)
