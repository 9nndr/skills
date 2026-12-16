---
id: FF-AST-0014
schema_version: 1
kind: asset
title: Topographic contour wave
summary: "Six organic elevation lines carry staggered traveling accents across linen."
category: assets
status: active
taste_theme: T07 Botanical
animation_engine: css-keyframes
file: contours.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [EXPLORE, INFORM]
ambition: [RESTRAINED]
---

# Topographic contour wave

## Color Tokens & Theme Hook

```css
.ff-asset-topographic-contour-wave {
  --asset-ink: #5C7C62;
  --asset-accent: #2C352D;
  color: var(--asset-ink);
}
.ff-asset-topographic-contour-wave svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [contours.svg](contours.svg) inline.

```html
<figure class="ff-asset-topographic-contour-wave" aria-hidden="true">
  <!-- Inline contours.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Use as a terrain motif. Provide geographic information in a separate keyed figure.
