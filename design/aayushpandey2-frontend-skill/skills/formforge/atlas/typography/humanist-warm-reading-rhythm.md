---
id: FF-TECH-0090
schema_version: 1
kind: technique
title: "Humanist warm reading rhythm"
summary: "Open-aperture humanist type and generous leading create a calm rhythm on warm linen."
category: typography
entry_type: technique
taste_theme: "T07 Botanical"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Readers spend several minutes in the same passage."
- "The surface can prioritize comfortable prose over maximum density."
avoid_when:
- "Body text is forced into very short uneven columns."
- "Fixed vertical heights will clip user spacing overrides."
parameters:
- 'Fixed: Copy remains selectable and headings establish the reading order.'
- 'Variable: Use 1.65 line height, 58–66ch max measure and .8–1.1em paragraph spacing.'
- 'Fallback: Use a system humanist or readable sans fallback with fluid spacing.'
responsive: "390px: use the natural column width and preserve the generous leading. 1440px: cap the main prose measure and align footnotes beneath it or in a quiet margin."
purposes: [INFORM, LEARN, EXPERIENCE]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: minimal
source_url: https://practicaltypography.com/typography-in-ten-minutes.html
relations:
  INSPIRED_BY:
  - FF-SRC-0053
---

# Humanist warm reading rhythm

## Mechanism

```css
.reading {
  --paper: #F7EFDF; --ink: #262420;
  background: var(--paper); color: var(--ink);
  font: 430 1.08rem/1.68 "Source Sans 3", system-ui, sans-serif;
  max-inline-size: 62ch; margin-inline: auto;
}
.reading h1 { font: 600 clamp(2rem, 5vi, 4rem)/1.08 Literata, Georgia, serif; }
.reading p { margin-block: 0 1.1em; }
```

## Verify

Keep the body around 60 characters per line and inspect fallback wraps.

## Sources

[FF-SRC-0053](../../observatory/sources/editorial-type/practical-typography.md)
