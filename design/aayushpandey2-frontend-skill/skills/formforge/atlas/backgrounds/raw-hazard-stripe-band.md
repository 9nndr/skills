---
id: FF-TECH-0026
schema_version: 1
kind: technique
title: "Raw hazard stripe band"
summary: "A bounded black-and-acid diagonal band punctuates an exposed poster seam."
category: backgrounds
entry_type: technique
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A loud section break needs a visible edge."
- "No safety or warning state uses the same stripe in that context."
avoid_when:
- "The stripe could be read as an operational hazard."
- "It would compete with a poster already using dense type."
parameters:
- 'Fixed: The following heading remains inline and readable.'
- 'Variable: 135° angle, 8px ink and acid repeats, 12–20px band height.'
- 'Fallback: Use a solid ink rule in forced colors.'
responsive: "390px: render a 12px band above the heading. 1440px: run a 20px band along the exposed section seam."
purposes: [INFORM, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.fffuel.co/
relations:
  INSPIRED_BY:
  - FF-SRC-0076
---

# Raw hazard stripe band

## Mechanism

```css
.poster {
  --ink: #161616;
  --signal: #E4FB43;
  color: var(--ink);
  background: #FFFDF2;
}
.poster::before {
  content: ""; display: block; block-size: .85rem;
  background: repeating-linear-gradient(135deg, var(--ink) 0 8px, var(--signal) 8px 16px);
}
```

## Verify

Keep text and status off the stripe itself.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md)
