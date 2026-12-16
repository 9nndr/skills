---
id: FF-SRC-0051
schema_version: 1
kind: source
title: Whimsical Animations
summary: The public course page includes icon feedback examples tied to pointer press and Enter.
category: documentation
status: active
url: https://whimsy.joshwcomeau.com/
creator: Josh W. Comeau
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- press feedback
- particles
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Whimsical Animations

## Formforge example

```css
.playful { display: inline-block; }
@media (prefers-reduced-motion: no-preference) {
  .playful:hover { animation: tilt 260ms ease-in-out; }
  @keyframes tilt { 0%,100% { rotate: 0deg; } 45% { rotate: 4deg; } }
}
```

[Original resource](https://whimsy.joshwcomeau.com/)
