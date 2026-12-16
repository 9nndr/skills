---
id: FF-TECH-0067
schema_version: 1
kind: technique
title: "Stepped sprite cursor blink"
summary: "Quantized sprite frames convey one retro progress beat while readable state stays fixed."
category: motion
entry_type: technique
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A pixel-themed specimen has a discrete frame sequence."
- "The state can be read without the cursor or sprite."
avoid_when:
- "A fast blink would affect a large screen area."
- "The animation would represent exact task progress without real data."
parameters:
- 'Fixed: State text and a real progress value remain present.'
- 'Variable: Use a few integer frames, `steps()` and a slow single pulse.'
- 'Fallback: Show a steady glyph and the same state text under reduced motion.'
responsive: "390px: use one static glyph next to the label when space is tight. 1440px: allow a short sprite sequence in a dedicated indicator slot."
purposes: [OPERATE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://emilkowal.ski/
relations:
  INSPIRED_BY:
  - FF-SRC-0086
---

# Stepped sprite cursor blink

## Mechanism

```css
.prompt .cursor { display: inline-block; inline-size: .6em; color: #11652D; }
@media (prefers-reduced-motion: no-preference) {
  .prompt[data-active] .cursor { animation: blink 600ms steps(1, end) 3; }
  @keyframes blink {
    from { opacity: 1; }
    50% { opacity: .2; }
    to { opacity: 1; }
  }
}
```

## Verify

Hide the decorative sprite from assistive tech and put progress in visible words.

The blink reads as input focus → keep it away from editable controls.

## Sources

[FF-SRC-0086](../../observatory/sources/motion-space/emil-kowalski.md)
