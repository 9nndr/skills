---
id: FF-TECH-0089
schema_version: 1
kind: technique
title: "High-contrast editorial serif pair"
summary: "A sculptural optical-size display serif leads restrained neutral body copy on a quiet gallery plane."
category: typography
entry_type: technique
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Short editorial headlines benefit from distinctive contrast and contours."
- "The selected font and fallback cover the required scripts."
avoid_when:
- "Thin strokes would disappear at small sizes or on moving media."
- "The type pairing must support dense operational tables."
parameters:
- 'Fixed: Live headline and prose retain distinct roles and reading order.'
- 'Variable: Use large optical sizing, a restrained neutral body face and a 55–65ch prose measure.'
- 'Fallback: Use Georgia or another approved serif with safe metrics when optical sizing is unavailable.'
responsive: "390px: use a moderate display size with a wider line height and a full-width text column. 1440px: set a larger off-center display line and a distinct narrower body measure."
purposes: [PERSUADE, INFORM, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://developers.google.com/fonts/docs/css2
relations:
  INSPIRED_BY:
  - FF-SRC-0085
---

# High-contrast editorial serif pair

## Mechanism

```css
.gallery {
  --display: "Bodoni Moda", "Times New Roman", serif;
  --body: Manrope, system-ui, sans-serif;
  color: #201B19; background: #F4ECDC;
}
.gallery h1 { font: 560 clamp(2.5rem, 7vi, 6rem)/.95 var(--display); font-optical-sizing: auto; }
.gallery p { font: 400 1rem/1.6 var(--body); max-inline-size: 58ch; }
.gallery .specimen { font-optical-sizing: none; font-variation-settings: "opsz" 72; }
```

## Verify

Use the optical serif for headings and preserve body readability near the smallest width.

Fallback turns a two-line title into four → tune size and measure from real copy.

## Sources

[FF-SRC-0085](../../observatory/sources/editorial-type/google-fonts-css.md)
