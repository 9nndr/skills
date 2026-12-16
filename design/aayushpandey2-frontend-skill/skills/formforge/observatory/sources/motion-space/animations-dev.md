---
id: FF-SRC-0049
schema_version: 1
kind: source
title: animations.dev
summary: The public outline distinguishes timing, easing, spring motion and animated properties.
category: documentation
status: active
url: https://animations.dev/
creator: Emil Kowalski
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- easing
- spring
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# animations.dev

## Formforge example

```css
.chip { opacity: 1; }
@media (prefers-reduced-motion: no-preference) {
  .chip[data-added] { animation: arrival 150ms ease-out; }
  @keyframes arrival { from { opacity: 0; translate: 0 3px; } }
}
```

[Original resource](https://animations.dev/)
