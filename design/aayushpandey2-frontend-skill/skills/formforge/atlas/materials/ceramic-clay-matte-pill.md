---
id: FF-TECH-0058
schema_version: 1
kind: technique
title: "Ceramic clay matte pill"
summary: "A rounded clay control uses a diffused warm shadow and a quiet opaque surface."
category: materials
entry_type: technique
taste_theme: "T07 Botanical"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "An earthy interface needs a soft action surface with a clear label."
- "A simple tactile cue is enough for state recognition."
avoid_when:
- "Exaggerated blur would make the control look detached."
- "The control sits on a low-contrast tint with no defined boundary."
parameters:
- 'Fixed: Keep a solid foreground and an explicit selected cue.'
- 'Variable: Use a clay fill, a thin warm rim and one wide low-alpha shadow.'
- 'Fallback: Use a solid border with no diffuse shadow in forced colors.'
responsive: "390px: keep pills wide enough to wrap labels without fixed height. 1440px: place pills in a short row with consistent local spacing."
purposes: [OPERATE, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://open-props.style/
relations:
  INSPIRED_BY:
  - FF-SRC-0077
---

# Ceramic clay matte pill

## Mechanism

```css
.clay-pill {
  background: #E8C1AA; color: #43271F;
  border: 1px solid #866052; border-radius: 99rem;
  box-shadow: 0 .32rem .8rem #602C2526, inset 0 1px #FFF2E6;
  min-block-size: 44px; padding: .5em 1.1em;
}
.clay-pill:active { box-shadow: inset 0 .12rem .25rem #602C2538; }
.clay-pill:focus-visible { outline: 2px solid #43271F; outline-offset: 3px; }
```

## Verify

Test the hard border and focus ring independently of the diffuse shadow.

## Sources

[FF-SRC-0077](../../observatory/sources/computational-data/open-props.md)
