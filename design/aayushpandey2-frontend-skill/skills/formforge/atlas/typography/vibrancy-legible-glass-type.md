---
id: FF-TECH-0092
schema_version: 1
kind: technique
title: "Legible typography over glass"
summary: "Weight-compensated type stays crisp across translucent planes with a measured neutral backing scrim."
category: typography
entry_type: technique
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Short labels sit on glass with known light and dark backdrop limits."
- "The contrast floor can be set independently of decorative vibrancy."
avoid_when:
- "User media can make every label land over a different tonal range."
- "Thin type must remain white on uncontrolled translucent regions."
parameters:
- 'Fixed: Foreground and focus never depend on the blur layer.'
- 'Variable: Use a medium weight, modest tracking and a per-theme scrim behind the text.'
- 'Fallback: Use opaque surface and text tokens when transparency or filtering is unavailable.'
responsive: "390px: increase backing opacity and wrap labels at the full available width. 1440px: use local scrims aligned to the label and its active area."
purposes: [OPERATE, INFORM, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/TR/filter-effects-2/
relations:
  INSPIRED_BY:
  - FF-SRC-0084
---

# Legible typography over glass

## Mechanism

```css
.glass-copy {
  --ink: #F6FAFD; --backing: #182B39;
  color: var(--ink); background: var(--backing);
  font: 560 1rem/1.5 "DM Sans", system-ui, sans-serif;
  padding: .75rem;
}
@supports (backdrop-filter: blur(8px)) {
  .glass-copy { background: #182B39ED; backdrop-filter: blur(8px); }
}
```

## Verify

Check the scrim against the brightest and darkest backgrounds.

Weight overrides change the line count → test real labels with the strongest supported weight.

## Sources

[FF-SRC-0084](../../observatory/sources/computational-data/w3c-filter-effects.md)
