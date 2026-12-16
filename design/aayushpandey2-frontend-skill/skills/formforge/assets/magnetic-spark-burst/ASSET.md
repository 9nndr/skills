---
id: FF-AST-0015
schema_version: 1
kind: asset
title: Magnetic spark burst
summary: "Eight tapered rays and a halo spring outward on activation."
category: assets
status: active
taste_theme: T10 Kinetic Campaign
animation_engine: css-keyframes
file: spark.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [OPERATE, EXPERIENCE]
ambition: [EXPRESSIVE]
---

# Magnetic spark burst

## Color Tokens & Theme Hook

```css
.ff-asset-magnetic-spark-burst {
  --asset-ink: #FF3E8A;
  --asset-accent: #E39100;
  color: var(--asset-ink);
}
.ff-asset-magnetic-spark-burst svg { display: block; width: 1.5em; height: auto; }
```

## Inline Usage

Insert [spark.svg](spark.svg) inline.

```html
<figure class="ff-asset-magnetic-spark-burst" aria-hidden="true">
  <!-- Inline spark.svg here. -->
</figure>
<button type="button" class="ff-asset-magnetic-spark-burst">
  Save <!-- Inline spark.svg here with aria-hidden="true". -->
</button>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Inline inside a named button. Hover or focus triggers the burst. Press contracts the rays and release replays it.
