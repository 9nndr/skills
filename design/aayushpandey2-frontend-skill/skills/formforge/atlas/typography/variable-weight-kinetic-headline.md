---
id: FF-TECH-0093
schema_version: 1
kind: technique
title: "Variable-weight kinetic headline"
summary: "An animated variable font axis gives a playful headline a brief weight or width response within a stable slot."
category: typography
entry_type: technique
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A short title belongs to a link or an explicit campaign interaction."
- "A suitable variable face and tested axis range are already available."
avoid_when:
- "Line wrapping would change during interaction."
- "The headline is the only target for a hidden function."
parameters:
- 'Fixed: The live heading and target geometry retain the same size envelope.'
- 'Variable: Use a small measured weight or optical axis range and a 160–220ms response.'
- 'Fallback: Use default static type under reduced motion and for unsupported or missing axes.'
responsive: "390px: limit axis animation to a short one-line title or use static type. 1440px: use a measured slot that fits both axis extremes and the fallback."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: rich
source_url: https://fonts.google.com/specimen/Bricolage+Grotesque
relations:
  INSPIRED_BY:
  - FF-SRC-0085
---

# Variable-weight kinetic headline

## Mechanism

```css
.kinetic-title {
  color: #38213D; background: #FFE8F2;
  font: 650 clamp(2rem, 5vi, 4rem)/1 "Bricolage Grotesque", system-ui;
  min-block-size: 2em;
  font-optical-sizing: auto;
}
.kinetic-title[data-engaged] { font-weight: 800; }
@media (prefers-reduced-motion: no-preference) {
  .kinetic-title { transition: font-weight 240ms ease-out; }
}
```

## Verify

Measure both weights and keep motion off the default focus path.

## Sources

[FF-SRC-0085](../../observatory/sources/editorial-type/google-fonts-css.md)
