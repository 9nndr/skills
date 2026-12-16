---
id: FF-REC-0007
schema_version: 1
kind: recipe
title: "Reversible survey chapter"
summary: "Use a static explanatory figure with a reversible scroll drawing on suitable layouts."
source_url: https://www.w3.org/TR/scroll-animations-1/
compatibility: "Self-contained HTML and CSS with a static baseline."
files:
- demo.html
- style.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0020
---

# Reversible survey chapter

Open [demo.html](demo.html) directly. Adapt [style.css](style.css) to the existing design system. Reduced-motion and unsupported views keep the full static route and notes. The figure stays sticky in wide, tall layouts and returns to the reading flow on short or narrow screens. Check forward, reverse and reduced motion, a short viewport, and the relationship of the sticky figure to its reading steps.

## Key Syntax

```css
@media (prefers-reduced-motion: no-preference) {
  .chapter { timeline-scope: --chapter; }
  .steps { view-timeline-name: --chapter; }
  .route { animation: draw linear both; animation-timeline: --chapter; }
  @keyframes draw { from { transform: scaleX(.16); } to { transform: scaleX(1); } }
}
```

## Verify

Check forward, reverse and reduced motion, a short viewport, and the relationship of the sticky figure to its reading steps.

## Related knowledge

- [FF-TECH-0020](../../atlas/motion/reversible-chapter-sequence.md)

[Original resource](https://www.w3.org/TR/scroll-animations-1/)
