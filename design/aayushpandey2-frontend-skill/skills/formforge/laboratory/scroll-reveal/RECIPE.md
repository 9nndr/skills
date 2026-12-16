---
id: FF-REC-0004
schema_version: 1
kind: recipe
title: "Progressive scroll-linked plate reveal"
summary: "Combine a print reveal, reading progress, parallax and a keyboard-scrollable snap rail."
source_url: https://www.w3.org/TR/scroll-animations-1/
compatibility: "Native CSS view timeline when supported. No animation in reduced motion."
files:
- demo.html
- style.css
- ../print-proof.css
- ../examples.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0006
---

# Progressive scroll-linked plate reveal

Open [demo.html](demo.html) directly. Keep the figure and caption in normal document flow.
Adjust the range and starting scale in [style.css](style.css). Preserve the feature query
and motion preference check. The named timeline belongs to the figure while its child is
transformed. The plate is drawn in [print-proof.css](../print-proof.css). Keep the complete figure as the static state.

The additional examples share [base styles](../examples.css).

## Key Syntax

```css
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) {
    .plate .print-proof { animation: inspect linear both; animation-timeline: view(); animation-range: entry 5% cover 48%; }
    @keyframes inspect { from { transform: scale(.94); } to { transform: scale(1); } }
  }
}
```

## Verify

Scroll forward and backward. Follow the rail links with a keyboard. Verify that the print, parallax figure, captions, and rail stay available under reduced motion.

## Related knowledge

- COMPLEMENTS [FF-TECH-0006](../../atlas/motion/scroll-linked-reveal.md).

[Original resource](https://www.w3.org/TR/scroll-animations-1/)
