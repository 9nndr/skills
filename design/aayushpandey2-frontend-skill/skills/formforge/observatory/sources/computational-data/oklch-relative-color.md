---
id: FF-SRC-0061
schema_version: 1
kind: source
title: Evil Martians on OKLCH and relative colors
summary: The article demonstrates OKLCH lightness adjustments and a wider-gamut override.
category: documentation
status: active
url: https://evilmartians.com/chronicles/oklch-in-css-why-quit-rgb-hsl/
creator: Andrey Sitnik and Travis Turner
purposes:
- LEARN
- EXPERIENCE
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- perceptual lightness
- relative color
- gamut
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Evil Martians on OKLCH and relative colors

## Formforge example

```css
.samples {
  --paper: #F6EFDF; --ink: #262A21;
  --sage: oklch(.67 .07 151); --clay: oklch(.66 .10 45);
  color: var(--ink); background: var(--paper);
}
.sample { --seed: var(--sage); border: 1px solid var(--seed); background: #E4ECD9; }
.sample.clay { --seed: var(--clay); background: #F5DDCF; }
@supports (color: oklch(from red l c h)) {
  .sample { background: oklch(from var(--seed) calc(l + .23) calc(c * .45) h); }
}
```

[Original resource](https://evilmartians.com/chronicles/oklch-in-css-why-quit-rgb-hsl/) · [FF-TECH-0037](../../../atlas/color/botanical-earth-oklch-ramp.md)
