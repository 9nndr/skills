---
id: FF-TECH-0068
schema_version: 1
kind: technique
title: "Scroll-driven 3D perspective tilt"
summary: "A glass-framed image straightens and expands as the figure approaches the center of its scrollport."
category: motion
entry_type: technique
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Use native CSS view timelines and a static HTML figure."
select_when:
- "A single feature benefits from a shift in viewing angle."
- "The flat image already explains the content."
avoid_when:
- "An interaction requires reaching the exact scroll state."
- "The tilt would obscure text or overlap adjacent panels."
parameters:
- 'Fixed: Controls and captions stay outside the transformed plane.'
- 'Variable: Use perspective near 900px, 8–12° starting tilt and a bounded entry range.'
- 'Fallback: Render the settled flat figure where view timelines are missing or motion is reduced.'
responsive: "390px: keep the complete flat figure and its caption in flow. 1440px: allow one plane to settle from its tilted entry while preserving frame dimensions."
purposes: [EXPERIENCE, INFORM]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: rich
source_url: https://www.w3.org/TR/scroll-animations-1/
relations:
  INSPIRED_BY:
  - FF-SRC-0003
---

# Scroll-driven 3D perspective tilt

## Mechanism

```css
.tilt-plate { background: #101928; color: #FAF9F6; perspective: 55rem; }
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

## Verify

Rotate the image rather than its focusable caption or surrounding controls.

## Sources

[FF-SRC-0003](../../observatory/sources/motion-space/w3c-view-timelines.md) · [FF-STUDY-0036](../../observatory/case-studies/immersive/spatial-editorial-gallery.md)
