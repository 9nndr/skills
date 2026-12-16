---
id: FF-AST-0007
schema_version: 1
kind: asset
title: Kinetic stamp seal
summary: "A circular type band rotates around an eight-point outline star."
category: assets
status: active
taste_theme: T04 Neo-Brutalist
animation_engine: css-keyframes
file: seal.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
---

# Kinetic stamp seal

## Color Tokens & Theme Hook

```css
.ff-asset-kinetic-stamp-seal {
  --asset-ink: #000000;
  --asset-accent: #CCFF00;
  color: var(--asset-ink);
}
.ff-asset-kinetic-stamp-seal svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [seal.svg](seal.svg) inline.

```html
<figure class="ff-asset-kinetic-stamp-seal" aria-hidden="true">
  <!-- Inline seal.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Keep the central mark still. Repeat any essential badge wording in accessible HTML.
