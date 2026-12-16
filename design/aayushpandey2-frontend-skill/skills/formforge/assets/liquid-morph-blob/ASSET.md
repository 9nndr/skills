---
id: FF-AST-0005
schema_version: 1
kind: asset
title: Liquid morph blob
summary: "Three spline-interpolated silhouettes carry a soft mint highlight."
category: assets
status: active
taste_theme: T07 Botanical / T09 Spatial Glass
animation_engine: svg-smil
file: blob.svg
source_url: https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/animate
purposes: [EXPERIENCE, PERSUADE]
ambition: [EXPERIMENTAL]
---

# Liquid morph blob

## Color Tokens & Theme Hook

```css
.ff-asset-liquid-morph-blob {
  --asset-ink: #175543;
  --asset-accent: oklch(0.78 0.12 155);
  color: var(--asset-ink);
}
.ff-asset-liquid-morph-blob svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [blob.svg](blob.svg) inline.

```html
<figure class="ff-asset-liquid-morph-blob" aria-hidden="true">
  <!-- Inline blob.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- SMIL changes the path independently of CSS. Reduced motion hides the moving path and shows a separate static first frame. Remove the animated path to ship only the still.
