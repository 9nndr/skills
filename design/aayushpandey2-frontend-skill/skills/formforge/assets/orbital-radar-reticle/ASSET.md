---
id: FF-AST-0004
schema_version: 1
kind: asset
title: Orbital radar reticle
summary: "Counter-rotating rings frame a tapered radar sweep and fixed returns."
category: assets
status: active
taste_theme: T05 Dark Telemetry
animation_engine: css-keyframes
file: reticle.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [EXPLORE, OPERATE]
ambition: [EXPRESSIVE]
---

# Orbital radar reticle

## Color Tokens & Theme Hook

```css
.ff-asset-orbital-radar-reticle {
  --asset-ink: #648B9B;
  --asset-accent: #22D3EE;
  color: var(--asset-ink);
}
.ff-asset-orbital-radar-reticle svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [reticle.svg](reticle.svg) inline.

```html
<figure class="ff-asset-orbital-radar-reticle" aria-hidden="true">
  <!-- Inline reticle.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Keep the view square. Place live coordinates outside the dial.
