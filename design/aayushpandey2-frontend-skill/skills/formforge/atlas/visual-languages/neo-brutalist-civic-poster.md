---
id: FF-TECH-0105
schema_version: 1
kind: technique
title: "Neo-brutalist civic poster"
summary: "Exposed structure, thick ink rules and one stark accent make civic instructions immediately scannable."
category: visual-languages
entry_type: pattern
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A civic program needs a direct time, place or action hierarchy."
- "The content can be organized as strong verb-led blocks."
avoid_when:
- "The user must compare subtle imagery or long policy detail on the first screen."
- "A decorative stamp would imply unverified official authority."
parameters:
- 'Fixed: Primary instruction and eligibility details remain live text.'
- 'Variable: Use 2–4px ink rules, a black-and-white baseline and a single acid accent.'
- 'Fallback: Use a monochrome poster with text hierarchy and solid focus borders.'
responsive: "390px: stack label, headline and action without decorative repositioning. 1440px: expose an asymmetric seam and keep the action aligned to the main content edge."
purposes: [PERSUADE, INFORM, OPERATE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.niccolomiranda.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0019
---

# Neo-brutalist civic poster

## Mechanism

```css
.notice {
  --ink: #161616; --paper: #FFFCED; --accent: #E7FC38;
  color: var(--ink); background: var(--paper); border: 3px solid currentColor;
}
.notice h1 {
  font: 900 clamp(2.4rem, 8vi, 6rem)/.92 "Archivo Black", system-ui; padding: .25em; }
.notice .action { display: block; padding: .75rem; background: var(--accent); color: inherit; border-block-start: 3px solid; }
.notice a:focus-visible { outline: 3px solid currentColor; outline-offset: -5px; }
```

## Verify

Keep deadline, place and action readable without decorative ink treatments.

## Sources

[FF-SRC-0019](../../observatory/sources/editorial-type/miranda.md)
