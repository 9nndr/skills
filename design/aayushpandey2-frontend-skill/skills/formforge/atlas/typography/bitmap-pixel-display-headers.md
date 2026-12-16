---
id: FF-TECH-0091
schema_version: 1
kind: technique
title: "Bitmap pixel display headers"
summary: "Crisp bitmap-style headings mark terminal panes while body text stays comfortably readable."
category: typography
entry_type: technique
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Use live HTML headings and optional local SVG artwork."
select_when:
- "A retro theme uses short display labels."
- "A suitable licensed bitmap face or original vector title treatment is already available."
avoid_when:
- "Long prose would be forced into grid-based glyphs."
- "Essential titles would exist only as decorative images."
parameters:
- 'Fixed: Heading text remains live and usable with any fallback.'
- 'Variable: Use an integer-scaled 1-bit grid for short display roles and monospace body text.'
- 'Fallback: Use a legible system monospace if the display face is missing or zoom creates artifacts.'
responsive: "390px: limit pixel display to the title and use standard heading sizes below. 1440px: allow a larger integer scale for primary pane headings only."
purposes: [EXPERIENCE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://developers.google.com/fonts/docs/css2
relations:
  INSPIRED_BY:
  - FF-SRC-0085
---

# Bitmap pixel display headers

## Mechanism

```css
.terminal {
  --display: "Pixelify Sans", ui-monospace, monospace;
  --body: "JetBrains Mono", ui-monospace, monospace;
  color: #DAFAE0; background: #0D1813;
  font: 400 .95rem/1.55 var(--body);
}
.terminal h2 { font: 600 clamp(1.5rem, 3vi, 2.75rem)/1.12 var(--display); }
.terminal code { font-variant-numeric: tabular-nums; }
```

## Verify

Use the bitmap face for short headings and let body text use a readable fallback.

A bitmap title looks like a disabled control → reserve the treatment for headings only.

## Sources

[FF-SRC-0085](../../observatory/sources/editorial-type/google-fonts-css.md)
