---
id: FF-TECH-0042
schema_version: 1
kind: technique
title: "Margin footnote popover"
summary: "A numbered citation opens a quiet marginal note or a small native popover as space allows."
category: components
entry_type: component
taste_theme: "T03 Archival Print"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "A note enriches a sentence without interrupting its reading order."
- "The original document has a durable footnote destination."
avoid_when:
- "A safety instruction would be hidden in a note."
- "The passage contains many consecutive footnote triggers."
parameters:
- 'Fixed: The source note has a stable fragment ID and return path.'
- 'Variable: Use a 15–24ch margin, serif note text and one ochre rule.'
- 'Fallback: Keep the numbered link and an in-flow footnote without Popover support.'
responsive: "390px: open the note as a viewport-bounded native popover. 1440px: place the popover beside the citation in the page margin."
purposes: [INFORM, LEARN]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://inclusive-components.design/tooltips-toggletips/
relations:
  INSPIRED_BY:
  - FF-SRC-0058
---

# Margin footnote popover

## Mechanism

```html
<p>Stone samples came from the north slope.
  <button type="button" popovertarget="note-1" aria-label="Source note 1">1</button>
  <a href="#references">References</a>
</p>
<aside id="note-1" popover aria-label="Source note 1">
  <p>Field log, 17 June, north transect.</p>
</aside>
<section id="references"><h2>References</h2><p>Field log, 17 June.</p></section>
<style>#note-1 { background: #F5F0E6; color: #231F20; }</style>
```

## Verify

Use an anchor fallback when the note contains essential citation details.

## Sources

[FF-SRC-0058](../../observatory/sources/operations/inclusive-tooltips.md)
