---
id: FF-AST-0001
schema_version: 1
kind: asset
title: Breathing line field
summary: "Alternate contours drift across a ruled field in six-second cycles."
category: assets
status: active
taste_theme: T01 Swiss
animation_engine: css-keyframes
file: field.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [INFORM, PERSUADE]
ambition: [RESTRAINED]
---

# Breathing line field

## Color Tokens & Theme Hook

```css
.ff-asset-line-field {
  --asset-ink: #111111;
  --asset-accent: #E11D48;
  color: var(--asset-ink);
}
.ff-asset-line-field svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [field.svg](field.svg) inline.

```html
<figure class="ff-asset-line-field" aria-hidden="true">
  <!-- Inline field.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Put the field in a clipped margin beside a solid text column.
