---
id: FF-TECH-0050
schema_version: 1
kind: technique
title: "Botanical asymmetric mosaic"
summary: "Staggered photo and caption pairs alternate between tall and shallow frames at an unhurried pace."
category: composition
entry_type: pattern
taste_theme: "T07 Botanical"
status: active
compatibility: "Use HTML figures and native Grid."
select_when:
- "An ecology or studio story uses two complementary image shapes."
- "The caption stays attached to its figure throughout reflow."
avoid_when:
- "Visitors need direct tabular image comparisons."
- "Source order would be changed for visual pattern alone."
parameters:
- 'Fixed: Keep a figure and caption in one source-ordered unit.'
- 'Variable: Alternate 4:5 and 3:2 frames, use 24–48px gutters and one leaf-like crop.'
- 'Fallback: Use complete rectangular images where masking obscures content.'
responsive: "390px: use a single column and alternate natural-image proportions. 1440px: use a staggered five-and-seven-track grid with two shared edges."
purposes: [INFORM, EXPLORE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://stripe.press/
relations:
  INSPIRED_BY:
  - FF-SRC-0014
---

# Botanical asymmetric mosaic

## Mechanism

```css
.mosaic { background: #F4F1EA; color: #2C352D; display: grid; gap: 1.5rem; }
.mosaic figure { margin: 0; }
.mosaic img { display: block; width: 100%; object-fit: cover; aspect-ratio: 5 / 4; }
.mosaic figure:nth-child(even) img { aspect-ratio: 4 / 5; }
@media (min-width: 48rem) {
  .mosaic { grid-template-columns: minmax(0, 5fr) minmax(0, 3fr); align-items: start; }
  .mosaic figure:nth-child(even) { margin-block-start: 3rem; }
}
```

## Verify

Keep captions in their figures and vary frame ratios without reordering.

## Sources

[FF-SRC-0014](../../observatory/sources/editorial-type/stripe.md)
