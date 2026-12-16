---
id: FF-REC-0005
schema_version: 1
kind: recipe
title: "Matte frame and contour samples"
summary: "Compare a localized highlight with a quiet contour texture and solid caption panels."
source_url: https://www.w3.org/TR/css-images-3/#gradients
compatibility: "Self-contained HTML and CSS with a static baseline."
files:
- demo.html
- style.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0016
  - FF-TECH-0017
---

# Matte frame and contour samples

Open [demo.html](demo.html) directly. Adapt [style.css](style.css) to the existing design system. The complete caption stays visible with gradients or imagery unavailable. Compare 320 and 1100 CSS px, turn backgrounds off, and verify text and contrast on the solid panel.

## Key Syntax

```css
.aperture {
  inline-size: 48%;
  aspect-ratio: 1.9;
  border-radius: 50%;
  background: #788680 radial-gradient(ellipse at 34% 24%, #E4E6D9, #A7B3A4 22%, #62756D 42%, #263832 73%);
}
.samples figure { background: #F9F7F0; color: #1F2826; }
```

## Verify

Compare 320 and 1100 CSS px, turn backgrounds off, and verify text and contrast on the solid panel.

## Related knowledge

- [FF-TECH-0016](../../atlas/materials/matte-frame-and-focal-light.md)
- [FF-TECH-0017](../../atlas/backgrounds/texture-by-structure.md)

[Original resource](https://www.w3.org/TR/css-images-3/#gradients)
