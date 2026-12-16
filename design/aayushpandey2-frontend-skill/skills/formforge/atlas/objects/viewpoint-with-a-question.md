---
id: FF-TECH-0019
schema_version: 1
kind: technique
title: Viewpoint with a question
summary: Change the viewpoint only when it answers a placement or mechanism question.
category: objects
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- A product, collection or instrument needs explanation of placement, inside structure or order
  of assembly.
avoid_when:
- The second view adds no distinction the visitor needs or hides comparable references.
parameters:
- 'Fixed: Each view retains a recognizable landmark and answers a named question.'
- 'Variable: Vary crop, viewpoint and annotation order to answer that question.'
- 'Fallback: Show the whole object and a text explanation if additional views are unavailable.'
responsive: "390px: put the key below each image. 1440px: align a full plate next to a quiet marginal key."
purposes:
- LEARN
- EXPLORE
- INFORM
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
source_url: https://ciechanow.ski/mechanical-watch/
relations:
  INSPIRED_BY:
  - FF-STUDY-0018
  - FF-STUDY-0020
  - FF-STUDY-0025
  - FF-SRC-0038
---

# Viewpoint with a question

## Mechanism

```html
<figure class="assembly">
  <svg viewBox="0 0 152 50" role="img" aria-label="Plan and section of a plate with a bore">
    <rect x="6" y="8" width="50" height="34" fill="#DCE9DE"/>
    <circle cx="31" cy="25" r="8" fill="#214435"/>
    <path d="M76 14h21v21H76z M113 14h21v21h-21z" fill="#DCE9DE"/>
    <path d="M97 10v30m16-30v30" stroke="#214435" stroke-width="1" stroke-dasharray="2 2"/>
  </svg>
  <figcaption>Plan locates the bore at center. Section shows that it passes through the full plate.</figcaption>
</figure>
```

## Verify

Use the second view to answer where a physical connection sits.

## Sources

[FF-SRC-0038](../../observatory/sources/computational-data/designingdiagram.md) · [FF-STUDY-0018](../../observatory/case-studies/objects/orientation-as-explanation.md) · [FF-STUDY-0020](../../observatory/case-studies/objects/instrument-explanation.md) · [FF-STUDY-0025](../../observatory/case-studies/immersive/branching-structures-and-fallback.md)
