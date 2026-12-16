---
id: FF-AST-0009
schema_version: 1
kind: asset
title: Living mesh aurora
summary: "Overlapping radial lights drift at independent speeds behind a dark glass surface."
category: assets
status: active
taste_theme: T09 Spatial Glass
animation_engine: css-keyframes
file: aurora.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [EXPERIENCE, PERSUADE]
ambition: [EXPRESSIVE]
---

# Living mesh aurora

## Color Tokens & Theme Hook

```css
.ff-asset-living-mesh-aurora {
  --asset-ink: #9985FF;
  --asset-accent: #52F7EE;
  color: var(--asset-ink);
}
.ff-asset-living-mesh-aurora svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [aurora.svg](aurora.svg) inline.

```html
<figure class="ff-asset-living-mesh-aurora" aria-hidden="true">
  <!-- Inline aurora.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Put text on a separate opaque panel and test the brightest background frame.
