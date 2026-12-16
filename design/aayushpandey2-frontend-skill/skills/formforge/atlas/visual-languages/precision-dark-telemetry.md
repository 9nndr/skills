---
id: FF-TECH-0106
schema_version: 1
kind: technique
title: "Precision dark telemetry"
summary: "Low-glare slate, hairline boundaries and tabular readouts emphasize current operational meaning."
category: visual-languages
entry_type: pattern
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Users triage data, alerts or tool progress for extended stretches."
- "The product can distinguish durable outcomes from transient logs."
avoid_when:
- "Decorative gradients would share the alert palette."
- "Continuous live updates would steal focus or trigger endless announcements."
parameters:
- 'Fixed: Counts, status words and the next action have explicit meanings.'
- 'Variable: Use 1px neutral separators, tabular mono figures and one cool focus accent.'
- 'Fallback: Use solid outlines and label states in monochrome and forced colors.'
responsive: "390px: stack readouts by task and move detail logs into disclosures. 1440px: align metrics and scopes in compact adjacent columns with visible reading order."
purposes: [OPERATE, INFORM]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://linear.app/
relations:
  INSPIRED_BY:
  - FF-SRC-0002
---

# Precision dark telemetry

## Mechanism

```css
.telemetry {
  --base: oklch(.20 .018 246); --surface: #1A242B;
  --ink: #E6F2F4; --line: #607887; --signal: #86F2CE;
  color: var(--ink); background: var(--base);
  font: 500 1rem/1.45 "Space Grotesk", system-ui;
}
.telemetry article { background: var(--surface); border: 1px solid var(--line); padding: .85rem; }
.telemetry output { color: var(--signal); font: 600 1.7rem/1 "IBM Plex Mono", ui-monospace, monospace; font-variant-numeric: tabular-nums; }
```

## Verify

Use visible status words and tabular figures on the quiet board.

## Sources

[FF-SRC-0002](../../observatory/sources/operations/linear-home.md)
