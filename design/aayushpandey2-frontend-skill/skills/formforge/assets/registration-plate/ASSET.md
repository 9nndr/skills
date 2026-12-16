---
id: FF-AST-0002
schema_version: 1
kind: asset
title: Registration plate
summary: "Crosshairs pulse in two calibration steps around overlapping print plates."
category: assets
status: active
taste_theme: T02 Industrial
animation_engine: css-keyframes
file: plate.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [INFORM, LEARN]
ambition: [RESTRAINED]
---

# Registration plate

## Color Tokens & Theme Hook

```css
.ff-asset-registration-plate {
  --asset-ink: #18181B;
  --asset-accent: #FF4D00;
  color: var(--asset-ink);
}
.ff-asset-registration-plate svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [plate.svg](plate.svg) inline.

```html
<figure class="ff-asset-registration-plate" aria-hidden="true">
  <!-- Inline plate.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Keep all four corners visible when comparing the two silhouettes.
