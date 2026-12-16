---
id: FF-TECH-0020
schema_version: 1
kind: technique
title: Reversible chapter sequence
summary: Give orientation, emphasis and settlement distinct jobs while keeping every reading
  step in flow.
category: motion
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- A multi-step reading chapter benefits from one stable reference figure.
avoid_when:
- Sticky positioning would obstruct following content or animation would hide the first usable
  view.
parameters:
- 'Fixed: The route, named steps and complete baseline figure stay available.'
- 'Variable: Choose chapter length, progress boundaries and sticky viewport threshold.'
- 'Fallback: Use the full settled route and all notes under reduced motion or unsupported timelines.'
responsive: "390px: keep the plate and steps in normal flow. 1440px: a tall viewport may anchor one complete plate as the chapter progresses."
purposes:
- EXPERIENCE
- LEARN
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
source_url: https://www.w3.org/TR/scroll-animations-1/
relations:
  INSPIRED_BY:
  - FF-STUDY-0027
  - FF-STUDY-0015
  - FF-SRC-0003
  IMPLEMENTED_BY:
  - FF-REC-0007
---

# Reversible chapter sequence

## Mechanism

```css
.route { background: #FAF9F6; color: #111111; transform-origin: left; }
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: --chapters) and (timeline-scope: --chapters) {
    .chapter { timeline-scope: --chapters; }
    .steps { view-timeline: --chapters block; }
    .route { animation: draw auto linear both; animation-timeline: --chapters; animation-range: entry 30% cover 65%; }
    @keyframes draw { 0% { scale: .18 1; } 55% { scale: .76 1; } 100% { scale: 1; } }
  }
}
```

## Verify

Keep the complete route visible unless the timeline and motion preference allow enhancement.

## Sources

[FF-SRC-0003](../../observatory/sources/motion-space/w3c-view-timelines.md) · [FF-STUDY-0027](../../observatory/case-studies/motion/scroll-chapter-choreography.md) · [FF-STUDY-0015](../../observatory/case-studies/editorial/artifact-led-portfolio.md) · [FF-REC-0007](../../laboratory/scroll-chapter/RECIPE.md)
