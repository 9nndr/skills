---
id: FF-SRC-0095
schema_version: 1
kind: source
title: "SVG Backgrounds"
summary: "Adjust repeat distance, palette and animated gradient direction before export."
category: rights-materials
status: active
url: https://www.svgbackgrounds.com/
redistribution: REFERENCE_ONLY
---

# SVG Backgrounds

The [animated collection](https://www.svgbackgrounds.com/set/animated-svg-backgrounds/) has attribution requirements for free use. This independent CSS pattern needs no export.

## Formforge example

```css
.field {
  background: repeating-linear-gradient(120deg, #EDEAE1 0 11px, #B7CBC4 11px 12px);
  background-size: 48px 100%;
}
@media (prefers-reduced-motion: no-preference) {
  .field { animation: ff-slide 6s linear 1; }
  @keyframes ff-slide { to { background-position: 48px 0; } }
}
```

[Original resource](https://www.svgbackgrounds.com/)
