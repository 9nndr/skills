---
id: FF-AST-0013
schema_version: 1
kind: asset
title: Pixel pulse grid
summary: "A five-by-five matrix pulses from center to edge in discrete phosphor steps."
category: assets
status: active
taste_theme: T08 Retro Terminal
animation_engine: css-keyframes
file: pixel-grid.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [OPERATE, EXPERIENCE]
ambition: [RESTRAINED]
---

# Pixel pulse grid

## Color Tokens & Theme Hook

```css
.ff-asset-pixel-pulse-grid {
  --asset-ink: #0B0F0C;
  --asset-accent: #33FF66;
  color: var(--asset-ink);
}
.ff-asset-pixel-pulse-grid svg { display: block; width: 1.5em; height: auto; }
```

## Inline Usage

Insert [pixel-grid.svg](pixel-grid.svg) inline.

```html
<figure class="ff-asset-pixel-pulse-grid" aria-hidden="true">
  <!-- Inline pixel-grid.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Render at integer multiples of 64 pixels. Keep essential state in a text label.
