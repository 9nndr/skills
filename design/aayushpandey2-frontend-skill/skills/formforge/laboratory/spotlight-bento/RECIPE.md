---
id: FF-REC-0009
schema_version: 1
kind: recipe
title: "Pointer spotlight bento"
summary: "Combine pointer-lit disclosures with keyboard tabs, a popover and a confirmation dialog."
source_url: https://rauno.me/craft/interaction-design
compatibility: "Native disclosures and one inline PointerEvent handler per card."
files:
- demo.html
- style.css
- ../examples.css
- controls.js
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0057
---

# Pointer spotlight bento

Open [demo.html](demo.html) directly and adapt [style.css](style.css) to the project. Tab and Enter open each note. Move a fine pointer along the rim, then enable reduced motion and check the solid border.

The additional examples share [base styles](../examples.css). The [controls](controls.js) add keyboard and pointer behavior.

## Key Syntax

```css
.card {
  --solid: linear-gradient(#20241D, #20241D);
  border: 1px solid transparent;
  background: var(--solid) padding-box,
    radial-gradient(circle at var(--pointer-x, 50%) var(--pointer-y, 50%), #E6FF9E, #81857B) border-box;
}
```

## Verify

Open a card by keyboard, then use Arrow Left, Arrow Right, Home and End in the tabs. Verify Escape for both overlays and focus return from the dialog.

## Related knowledge

- [FF-TECH-0057](../../atlas/materials/spotlight-hairline-obsidian.md)

[Original resource](https://rauno.me/craft/interaction-design)
