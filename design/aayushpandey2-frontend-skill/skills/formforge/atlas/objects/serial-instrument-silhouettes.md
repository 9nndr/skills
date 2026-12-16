---
id: FF-TECH-0018
schema_version: 1
kind: technique
title: Serial instrument silhouettes
summary: Keep housing and viewpoint fixed while one readable attachment distinguishes each mode.
category: objects
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- Guide users through sibling states, parts or variants of one object.
avoid_when:
- Changing multiple features together would make the state or relationship ambiguous.
parameters:
- 'Fixed: Shared housing, viewpoint and state labels remain stable.'
- 'Variable: Vary only the attachment or gate geometry that explains the state.'
- 'Fallback: Use labeled fixed-view stills and plain captions instead of live manipulation.'
responsive: "390px: stack named states. 1440px: compare aligned silhouettes side by side."
purposes:
- LEARN
- INFORM
- EXPERIENCE
ambition:
- RESTRAINED
- EXPRESSIVE
intents:
- CREATE
- REDESIGN
- REFINE
- ADAPT
scope:
- COMPONENT
- SECTION
- SURFACE
technical_complexity: simple
visual_complexity: moderate
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-STUDY-0017
  - FF-STUDY-0022
  - FF-SRC-0023
  IMPLEMENTED_BY:
  - FF-REC-0006
---

# Serial instrument silhouettes

## Mechanism

```css
.instrument { --angle: 0deg; --gate: #9AB7A1; }
.instrument[data-mode="open"] { --angle: -70deg; }
.instrument[data-mode="meter"] { --angle: -35deg; }
.instrument .housing { position: relative; aspect-ratio: 2; background: #DCE0D7; border: 1px solid #506658; }
.instrument .housing::after {
  content: ""; position: absolute; inset: 56% 12% 24% 36%;
  background: var(--gate); border: 1px solid #3B5747;
  rotate: var(--angle); transform-origin: left center;
}
```

## Verify

Reuse the same housing, crop and viewpoint across all labeled states.

## Sources

[FF-SRC-0023](../../observatory/sources/brand-objects/te-product.md) · [FF-STUDY-0017](../../observatory/case-studies/objects/serial-object-grammar.md) · [FF-STUDY-0022](../../observatory/case-studies/objects/shared-geometry-identifiers.md) · [FF-REC-0006](../../laboratory/mode-instruments/RECIPE.md)
