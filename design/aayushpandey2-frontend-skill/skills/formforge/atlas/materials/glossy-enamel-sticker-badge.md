---
id: FF-TECH-0061
schema_version: 1
kind: technique
title: "Glossy enamel sticker badge"
summary: "A hard white die-cut rim and short enamel gleam distinguish playful labels from their backing."
category: materials
entry_type: technique
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A toy-like campaign uses badges to identify chapters or modes."
- "Each badge can keep a short readable name."
avoid_when:
- "Badges would be used as empty ornament above every headline."
- "A gloss layer would cross small live glyphs."
parameters:
- 'Fixed: The badge word and meaning survive without the gloss.'
- 'Variable: Use a 2px white rim, solid candy fill and a narrow top sheen.'
- 'Fallback: Use visible text and a plain border in forced colors.'
responsive: "390px: use smaller badges within the normal label flow and allow wrapping. 1440px: align larger stickers to one shared edge and reserve a quiet margin."
purposes: [INFORM, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://uiverse.io/
relations:
  INSPIRED_BY:
  - FF-SRC-0074
---

# Glossy enamel sticker badge

## Mechanism

```css
.enamel {
  display: inline-grid; place-items: center; min-block-size: 2.4rem;
  color: #311C3B;
  background: linear-gradient(160deg, #FFFFFFB0 7%, transparent 42%), #F8A5CF;
  border: 3px solid #FFF9F5; border-radius: .8rem;
  outline: 1px solid #6A3C5A;
  box-shadow: 1px 3px #6A3C5A;
  padding-inline: .75rem;
}
```

## Verify

Use the shine as decoration and keep the filled label readable.

## Sources

[FF-SRC-0074](../../observatory/sources/brand-objects/uiverse.md)
