---
id: FF-SRC-0003
schema_version: 1
kind: source
title: Scroll-driven Animations specification
summary: View progress timelines, named timeline ranges and view() notation.
category: specification
status: active
url: https://www.w3.org/TR/scroll-animations-1/
creator: W3C CSS Working Group
purposes:
- EXPERIENCE
- INFORM
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- scroll-motion
accessed_on: '2026-12-03'
redistribution: REFERENCE_ONLY
---

# Scroll-driven Animations specification

## Formforge example

```css
.plate { overflow: clip; }
.plate img { inline-size: 100%; display: block; }
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) and (animation-range: entry 10% cover 50%) {
    .plate img { animation: reveal auto linear both; animation-timeline: view(); animation-range: entry 10% cover 50%; }
    @keyframes reveal { from { scale: .94; } to { scale: 1; } }
  }
}
```

[Original resource](https://www.w3.org/TR/scroll-animations-1/) · [FF-TECH-0006](../../../atlas/motion/scroll-linked-reveal.md)
