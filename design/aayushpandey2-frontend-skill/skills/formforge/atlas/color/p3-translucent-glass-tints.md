---
id: FF-TECH-0039
schema_version: 1
kind: technique
title: "P3 translucent glass tints"
summary: "A narrow set of optically tinted panels gains chroma on P3 while retaining sRGB contrast pairs."
category: color
entry_type: technique
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Use native CSS tokens and guarded Display-P3 colors."
select_when:
- "A glass surface has known backdrop ranges and tested ink."
- "The design benefits from one controlled wide-gamut glint."
avoid_when:
- "The foreground sits over uncontrolled user media."
- "A tint change would be the only state cue."
parameters:
- 'Fixed: Panels keep a stable minimum-opacity backing.'
- 'Variable: Pair an sRGB neutral pane with one P3 cyan or rose glint and fixed edge opacity.'
- 'Fallback: Use sRGB tokens, then an opaque panel where blur or transparency is unavailable.'
responsive: "390px: use more opaque panels as their reading regions stack. 1440px: allow translucent side panels over a controlled dark backdrop."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: moderate
visual_complexity: rich
source_url: https://oklch.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0081
---

# P3 translucent glass tints

## Mechanism

```css
.optic { --ink: #E9F5FF; --tint: #172D42; color: var(--ink); background: var(--tint); }
@supports (backdrop-filter: blur(6px)) {
  .optic { --tint: #172D42EB; backdrop-filter: blur(6px); }
  @media (color-gamut: p3) {
    @supports (color: color(display-p3 .08 .18 .27)) {
      .optic { --tint: color(display-p3 .08 .18 .27 / .92); }
    }
  }
}
```

## Verify

Check foreground contrast over every reachable backdrop.

## Sources

[FF-SRC-0081](../../observatory/sources/computational-data/oklch-picker.md)
