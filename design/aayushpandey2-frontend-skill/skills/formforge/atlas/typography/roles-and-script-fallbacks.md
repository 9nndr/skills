---
id: FF-TECH-0012
schema_version: 1
kind: technique
title: Type roles and script fallbacks
summary: Give display, prose and data independent measures and prove each required script in the chosen face or its fallback.
category: typography
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: Works with approved system or web fonts. Choose fallback names and generic families for the actual target platforms.
select_when:
- A product combines expressive titles, longer reading and repeated dates, counts or identifiers.
- Localized content needs coordinated hierarchy across different scripts or font coverage.
avoid_when:
- A second face has no useful role and the existing family already fits the content and platform.
- Fixed title breaks, tight tracking or a bundled subset make essential localized text harder to read.
parameters:
- 'Fixed: Display, prose and data roles stay meaningful and visible across scripts.'
- 'Variable: Choose a script-specific measure and line height, keep tabular numerals for comparisons and monospace for identifiers or source literals.'
- 'Fallback: Keep live text and correct language, direction and mixed-script isolation with approved fallbacks.'
responsive: "390px: stack metadata and allow long literals to wrap. 1440px: cap the prose measure and put data in its own aligned measure."
purposes: [INFORM, LEARN, OPERATE, EXPERIENCE]
ambition: [PRESERVE, RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE, SYSTEM]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://developers.google.com/fonts/docs/css2
relations:
  INSPIRED_BY:
  - FF-SRC-0085
  - FF-STUDY-0033
  COMPLEMENTS:
  - FF-TECH-0008
---

# Type roles and script fallbacks

## Mechanism

```css
:root {
  --display: "Source Serif 4", Georgia, serif;
  --body: "Source Sans 3", system-ui, sans-serif;
  --data: "IBM Plex Mono", ui-monospace, monospace;
  color: #25312E;
}
h1 { font-family: var(--display); }
.prose { max-inline-size: 64ch; font: 400 1rem/1.65 var(--body); }
.prose:lang(hi) { font-family: "Noto Sans Devanagari", Mangal, sans-serif; }
.readout { font-family: var(--data); font-variant-numeric: tabular-nums; }
```

## Verify

Set lang in HTML and inspect native-script text at actual measure.

## Sources

[Script and width case study](../../observatory/case-studies/type/widths-by-script-and-role.md) · [fonts and type systems](../../references/fonts-and-type-systems.md) · [FF-SRC-0085](../../observatory/sources/editorial-type/google-fonts-css.md)
