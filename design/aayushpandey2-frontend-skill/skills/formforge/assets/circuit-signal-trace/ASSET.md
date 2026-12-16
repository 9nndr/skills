---
id: FF-AST-0003
schema_version: 1
kind: asset
title: Circuit signal trace
summary: "Short luminous dash segments carry data between pads on a dark circuit board."
category: assets
status: active
taste_theme: T05 Dark Telemetry
animation_engine: svg-filter-css
file: trace.svg
source_url: https://www.w3.org/TR/filter-effects-1/
purposes: [OPERATE, EXPERIENCE]
ambition: [EXPRESSIVE]
---

# Circuit signal trace

## Color Tokens & Theme Hook

```css
.ff-asset-circuit-signal-trace {
  --asset-ink: #497386;
  --asset-accent: #22D3EE;
  color: var(--asset-ink);
}
.ff-asset-circuit-signal-trace svg { display: block; width: 100%; height: auto; }
```

## Inline Usage

Insert [trace.svg](trace.svg) inline.

```html
<figure class="ff-asset-circuit-signal-trace" aria-hidden="true">
  <!-- Inline trace.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Use a single board behind a network overview. Provide real connection status as text.
