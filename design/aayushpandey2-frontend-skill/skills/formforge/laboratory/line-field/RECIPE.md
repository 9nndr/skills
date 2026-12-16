---
id: FF-REC-0003
schema_version: 1
kind: recipe
title: "Static line-field panel"
summary: "Compare static contours with three pausable animated wallpaper scenes."
source_url: https://www.w3.org/TR/css-images-3/#gradients
compatibility: "Native CSS gradient over a solid ground."
files:
- demo.html
- style.css
- ../examples.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0005
---

# Static line-field panel

Open [demo.html](demo.html) directly. In [style.css](style.css), adapt the ground color,
background position, article max-width and padding to the project. Adjust the gradient line separately from text tokens. The field is decorative and contains no information.
Forced-colors mode drops the field. No time-based motion or rendering loop is used.

The additional examples share [base styles](../examples.css).

## Key Syntax

```css
.field {
  --ground: #102D2A;
  background: var(--ground) repeating-radial-gradient(
    ellipse at 94% 110%, transparent 0 13px, #83C5AC3D 14px 15px, transparent 16px 27px
  );
}
.field article { background: var(--ground); color: #E5F3EA; }
```

## Verify

Preserve the opaque reading ground. Switch wallpaper palettes and verify that pausing holds the current frame. Reduced motion keeps a static scene.

## Related knowledge

- COMPLEMENTS [FF-TECH-0005](../../atlas/materials/procedural-line-field.md).

[Original resource](https://www.w3.org/TR/css-images-3/#gradients)
