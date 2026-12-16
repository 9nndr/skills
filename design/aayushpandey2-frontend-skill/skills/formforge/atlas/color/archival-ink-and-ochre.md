---
id: FF-TECH-0034
schema_version: 1
kind: technique
title: "Archival ink and ochre"
summary: "Warm stock and charcoal ink reserve muted ochre for annotations and editorial emphasis."
category: color
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A monograph or exhibition essay needs long reading passages."
- "Citations and folios need a secondary role."
avoid_when:
- "Ochre must encode a warning or critical action."
- "The text would land over scans of variable darkness."
parameters:
- 'Fixed: Body ink always sits on a solid cotton-paper token.'
- 'Variable: Use warm off-white stock, charcoal primary ink and one ochre index rule.'
- 'Fallback: Print on white stock with charcoal headings and marks.'
responsive: "390px: move the ochre annotations below the text in order. 1440px: align them in a margin column with a shared baseline."
purposes: [INFORM, LEARN]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: minimal
source_url: https://stripe.press/
relations:
  INSPIRED_BY:
  - FF-SRC-0014
---

# Archival ink and ochre

## Mechanism

```css
.plate {
  --stock: #F7EFDE;
  --ink: #292721;
  --ochre: #73500A;
  color: var(--ink); background: var(--stock);
}
.plate aside { color: var(--ochre); border-inline-start: 1px solid currentColor; padding-inline-start: 1rem; }
@media print { .plate { --stock: #FFFFFF; --ochre: #292721; } }
```

## Verify

Reserve ochre for short notes and check them against the stock.

## Sources

[FF-SRC-0014](../../observatory/sources/editorial-type/stripe.md)
