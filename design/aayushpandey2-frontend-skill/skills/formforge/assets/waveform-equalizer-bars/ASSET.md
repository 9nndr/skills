---
id: FF-AST-0011
schema_version: 1
kind: asset
title: Waveform equalizer bars
summary: "Five offset bars scale from a shared baseline to indicate activity."
category: assets
status: active
taste_theme: T02 Industrial / T05 Dark Telemetry
animation_engine: css-keyframes
file: bars.svg
source_url: https://www.w3.org/TR/css-animations-1/
purposes: [OPERATE, INFORM]
ambition: [RESTRAINED]
---

# Waveform equalizer bars

## Color Tokens & Theme Hook

```css
.ff-asset-waveform-equalizer-bars {
  --asset-ink: #18181B;
  --asset-accent: #FF4D00;
  color: var(--asset-ink);
}
.ff-asset-waveform-equalizer-bars svg { display: block; width: 1.5em; height: auto; }
```

## Inline Usage

Insert [bars.svg](bars.svg) inline.

```html
<figure class="ff-asset-waveform-equalizer-bars" aria-hidden="true">
  <!-- Inline bars.svg here. -->
</figure>
```

## Accessibility & Performance

- Decoration uses `aria-hidden="true"`. For meaning, remove both hidden attributes and add `role="img"` and `<title>` to the SVG.
- Static under `prefers-reduced-motion: reduce`.
- Pair with a text state and remove on idle. The bars do not measure signal strength.
