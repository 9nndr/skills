---
id: FF-AST-0012
schema_version: 1
kind: asset
title: Fluted glass sheen
summary: "A diagonal highlight crosses a panel of narrow refractive ribs."
category: assets
status: active
taste_theme: T09 Spatial Glass
animation_engine: css-keyframes
file: sheen.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [EXPERIENCE, PERSUADE]
ambition: [EXPRESSIVE]
---

# Fluted glass sheen

## Color Tokens & Theme Hook

```css
.ff-asset-fluted-glass-sheen {
  --asset-ink: #102637;
  --asset-accent: #A3F4FF;
  color: var(--asset-ink);
}
.ff-asset-fluted-glass-sheen svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [sheen.svg](sheen.svg) inline.

```html
<figure class="ff-asset-fluted-glass-sheen" aria-hidden="true">
  <!-- Inline sheen.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Crop to a material swatch. Keep interface labels on a solid adjacent surface.
