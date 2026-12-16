---
id: FF-TECH-0086
schema_version: 1
kind: technique
title: "Tabular instrument readouts"
summary: "Fixed-width figures, a slashed zero and aligned units make live instrument readings easy to compare."
category: typography
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Changing values share a documented unit and precision."
- "Operators compare nearby digits or transcribe a reading."
avoid_when:
- "The chosen font lacks a usable zero or tabular figures."
- "Unit abbreviations are unclear without context."
parameters:
- 'Fixed: The unit and sign remain part of the accessible reading.'
- 'Variable: Use `tabular-nums slashed-zero`, fixed precision and a measured width in ch.'
- 'Fallback: Use a verified monospace fallback and wrap long translated labels.'
responsive: "390px: put units beside each value and wrap the label above. 1440px: align value columns and place units on a shared label rail."
purposes: [OPERATE, INFORM, LEARN]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: minimal
source_url: https://www.ibm.com/plex/
relations:
  INSPIRED_BY:
  - FF-SRC-0043
---

# Tabular instrument readouts

## Mechanism

```css
.meter {
  font: 500 1rem/1.4 "IBM Plex Mono", ui-monospace, monospace;
  color: #154839;
  display: inline-grid; grid-template-columns: minmax(7ch, auto) auto; gap: .6ch;
  align-items: baseline;
}
.meter output { text-align: end; font-variant-numeric: tabular-nums slashed-zero; }
.meter .unit { font-size: .8em; }
```

## Verify

Reserve enough width for the longest reading and keep units aligned.

## Sources

[FF-SRC-0043](../../observatory/sources/editorial-type/ibmplex.md)
