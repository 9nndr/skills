---
id: FF-AST-0008
schema_version: 1
kind: asset
title: Self-drawing signature
summary: "A single normalized stroke draws a botanical chapter divider once."
category: assets
status: active
taste_theme: T03 Archival Print
animation_engine: css-keyframes
file: divider.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [INFORM, LEARN]
ambition: [RESTRAINED]
---

# Self-drawing signature

## Color Tokens & Theme Hook

```css
.ff-asset-self-drawing-signature {
  --asset-ink: #231F20;
  --asset-accent: #B45309;
  color: var(--asset-ink);
}
.ff-asset-self-drawing-signature svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [divider.svg](divider.svg) inline.

```html
<figure class="ff-asset-self-drawing-signature" aria-hidden="true">
  <!-- Inline divider.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Insert at the start of a chapter. The complete rule is the resting frame.
