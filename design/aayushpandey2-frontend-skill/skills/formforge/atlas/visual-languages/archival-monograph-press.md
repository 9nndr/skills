---
id: FF-TECH-0104
schema_version: 1
kind: technique
title: "Archival monograph press"
summary: "Cotton stock, numbered plates and readable marginalia establish a quiet archival publication system."
category: visual-languages
entry_type: pattern
taste_theme: "T03 Archival Print"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A publication mixes long essays with named illustrations."
- "Print or citation integrity matters to readers."
avoid_when:
- "The layout must prioritize dense controls over reading."
- "Paper texture would compete with measured diagrams."
parameters:
- 'Fixed: Plate numbers, headings and footnote destinations remain stable.'
- 'Variable: Use warm stock, serif prose, muted ochre rules and a 60–70ch measure.'
- 'Fallback: Use plain white stock and black ink in print or forced colors.'
responsive: "390px: collapse marginalia below each relevant paragraph or figure. 1440px: use one narrow note rail aligned to a generous text measure."
purposes: [INFORM, LEARN, EXPERIENCE]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://stripe.press/
relations:
  INSPIRED_BY:
  - FF-SRC-0014
---

# Archival monograph press

## Mechanism

```css
.monograph {
  --stock: #F8EEDA; --ink: #2F291F; --rule: #8F704D;
  color: var(--ink); background: var(--stock);
  font: 400 1.05rem/1.62 Literata, Georgia, serif;
  max-inline-size: 69ch; margin-inline: auto;
}
.monograph figure { margin-inline: 0; border-block-start: 1px solid var(--rule); }
.monograph figcaption { font: 500 .82rem/1.4 "Source Sans 3", system-ui; }
.monograph .plate-no { font-variant-numeric: tabular-nums; }
```

## Verify

Keep plate numbers, source captions and body type on one stable grid.

## Sources

[FF-SRC-0014](../../observatory/sources/editorial-type/stripe.md)
