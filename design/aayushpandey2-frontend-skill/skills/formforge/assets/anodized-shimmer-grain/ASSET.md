---
id: FF-AST-0010
schema_version: 1
kind: asset
title: Anodized shimmer grain
summary: "A faint stepped sheen crosses a stitched monochrome turbulence texture."
category: assets
status: active
taste_theme: T02 Industrial / T06 Editorial Luxury
animation_engine: svg-filter-css
file: grain.svg
source_url: https://www.w3.org/TR/filter-effects-1/
purposes: [PERSUADE, EXPLORE]
ambition: [RESTRAINED]
---

# Anodized shimmer grain

## Color Tokens & Theme Hook

```css
.ff-asset-anodized-shimmer-grain {
  --asset-ink: #32353A;
  --asset-accent: #F2ECE1;
  color: var(--asset-ink);
}
.ff-asset-anodized-shimmer-grain svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [grain.svg](grain.svg) inline.

```html
<figure class="ff-asset-anodized-shimmer-grain" aria-hidden="true">
  <!-- Inline grain.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Tile the grain layer alone for larger plates. Keep the sheen on a single clipped panel.
