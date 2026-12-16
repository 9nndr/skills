---
id: FF-TECH-0013
schema_version: 1
kind: technique
title: Matched editorial layouts
summary: Compare different editorial reading sequences with one frozen content inventory and a recognizable issue structure.
category: composition
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: Works with native Grid and authored source order. Keep the project identity, tokens and content roles.
select_when:
- An editorial issue can start with orientation, an argument or a useful chronological artifact.
- The same brief can be assessed across distinct compositions with conclusive sample content.
avoid_when:
- A transactional flow relies on a fixed action sequence and familiar control placement.
- Comparing treatments would require omitting a mandatory figure, action or caveat from one variant.
parameters:
- 'Fixed: Keep issue identity, figure and caption, claim, comparison, caveat and links.'
- 'Variable: Vary the lead region, spans and first reading band.'
- 'Fallback: Return a local caption inset to the common edge when the columns stack.'
responsive: "390px: keep each edition’s selected source order. 1440px: give the chosen lead more tracks while retaining an invariant caption seam."
purposes: [INFORM, LEARN, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, EXPLORE, ADAPT]
scope: [SECTION, SURFACE, MULTI_SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://stripe.press/
relations:
  INSPIRED_BY:
  - FF-STUDY-0016
  - FF-STUDY-0015
  - FF-STUDY-0012
  - FF-SRC-0014
  COMPLEMENTS:
  - FF-TECH-0007
  - FF-TECH-0015
---

# Matched editorial layouts

## Mechanism

```css
.edition { display: grid; gap: 1.25rem; }
.edition > * { min-inline-size: 0; }
.edition .contents { border-block-start: 1px solid #77736A; }
@media (min-width: 48rem) {
  .edition { grid-template-columns: repeat(12, minmax(0, 1fr)); }
  .edition > header { grid-column: 1 / -1; }
  .edition .feature { grid-column: span 8; }
  .edition .contents { grid-column: span 4; }
  .edition[data-lead="index"] .feature, .edition[data-lead="index"] .contents { grid-column: span 6; }
}
```

## Verify

Hold content and DOM sequence constant while comparing editorial layouts.

## Sources

[FF-SRC-0014](../../observatory/sources/editorial-type/stripe.md) · [Flexible grid study](../../observatory/case-studies/editorial/invariant-grid-variable-composition.md) · [Artifact-led study](../../observatory/case-studies/editorial/artifact-led-portfolio.md) · [Related evidence grouping](local-evidence-and-caveat.md)
