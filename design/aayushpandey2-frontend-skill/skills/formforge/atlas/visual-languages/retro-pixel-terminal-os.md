---
id: FF-TECH-0109
schema_version: 1
kind: technique
title: "Retro pixel terminal language"
summary: "Integer-scale glyphs, square pane borders and phosphor typography organize a retro terminal workspace."
category: visual-languages
entry_type: pattern
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "The technical subject benefits from a visible pane and command metaphor."
- "Application text can still use high-legibility live type."
avoid_when:
- "The project depends on bitmap faces for long multilingual copy."
- "CRT texture would compete with monitoring states."
parameters:
- 'Fixed: Pane names, keyboard routes and command results remain real text.'
- 'Variable: Use an integer glyph grid, one phosphor color and static one-pixel borders.'
- 'Fallback: Use standard monospace, system colors and still icons when graphics or motion are unavailable.'
responsive: "390px: stack pane content and expose secondary panes as disclosures. 1440px: tile square frames with a stable output pane and one status line."
purposes: [OPERATE, EXPERIENCE, LEARN]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://bg.ibelick.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0075
---

# Retro pixel terminal language

## Mechanism

```css
.retro {
  --screen: #0E1B14; --ink: #AAF1B5; --rule: #658C6A;
  color: var(--ink); background: var(--screen);
  font: 400 .95rem/1.5 "JetBrains Mono", ui-monospace, monospace;
}
.retro h1 { font: 650 2rem/1.1 "Pixelify Sans", ui-monospace, monospace; }
.retro .pane { border: 1px solid var(--rule); padding: .75rem; }
.retro pre { overflow: auto; }
```

## Verify

Limit the pixel face to headings and keep terminal content selectable.

## Sources

[FF-SRC-0075](../../observatory/sources/computational-data/bg-ibelick.md)
