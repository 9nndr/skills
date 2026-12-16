---
id: FF-SRC-0092
schema_version: 1
kind: source
title: "Doodle Icons"
summary: "Hand-drawn paths animate with short draw-on or wiggle gestures."
category: brand-objects
status: active
url: https://github.com/oreo-design/doodle-icons
redistribution: REFERENCE_ONLY
---

# Doodle Icons

Use the free MIT set as reference. Check separate terms before using any Pro files.

## Formforge example

```css
.doodle { color: #231F20; transform-origin: center; transform-box: fill-box; }
@media (prefers-reduced-motion: no-preference) {
  button:is(:hover,:focus-visible) .doodle { animation: doodle-wiggle .32s ease; }
  @keyframes doodle-wiggle {
    30% { transform: rotate(-7deg); }
    75% { transform: rotate(4deg); }
  }
}
```

[Original resource](https://github.com/oreo-design/doodle-icons)
