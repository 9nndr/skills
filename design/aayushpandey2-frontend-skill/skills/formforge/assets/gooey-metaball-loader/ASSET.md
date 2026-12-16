---
id: FF-AST-0006
schema_version: 1
kind: asset
title: Gooey metaball loader
summary: "An alpha threshold joins three orbiting dots as their blurred edges meet."
category: assets
status: active
taste_theme: T10 Kinetic Campaign
animation_engine: svg-filter-css
file: metaball.svg
source_url: https://www.w3.org/TR/filter-effects-1/
purposes: [OPERATE, EXPERIENCE]
ambition: [EXPERIMENTAL]
---

# Gooey metaball loader

## Color Tokens & Theme Hook

```css
.ff-asset-gooey-metaball-loader {
  --asset-ink: #FF3E8A;
  --asset-accent: #FFD60A;
  color: var(--asset-ink);
}
.ff-asset-gooey-metaball-loader svg { display: block; width: 1.5em; height: auto; }
```

## Inline Usage

Insert [metaball.svg](metaball.svg) inline.

```html
<figure class="ff-asset-gooey-metaball-loader" aria-hidden="true">
  <!-- Inline metaball.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Keep the filter small and remove the loader on completion. Announce progress in a sibling status region.
