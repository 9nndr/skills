---
id: FF-TECH-0006
schema_version: 1
kind: technique
title: Scroll-linked framed reveal
summary: Map a small scale change to a figure’s view progress while preserving the complete static figure.
category: motion
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: CSS view timeline for motion. Static figure in unsupported or reduced-motion environments.
select_when:
- Readers benefit from paced inspection of a figure.
avoid_when:
- The action or meaning depends on completing an animation.
parameters:
- 'Fixed: The complete image and caption remain present in normal flow.'
- 'Variable: Set subject, scroll range, scale ceiling and transform origin.'
- 'Fallback: Use the already complete plate under reduced motion, short viewports or unsupported timelines.'
responsive: "390px: use bounded natural proportions. 1440px: keep the wider mat and preserve caption alignment while its inset image alone scales."
purposes:
- EXPERIENCE
- INFORM
- LEARN
ambition:
- EXPRESSIVE
- EXPERIMENTAL
intents:
- CREATE
- REDESIGN
- REFINE
- EXPLORE
- ADAPT
scope:
- SECTION
- SURFACE
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/TR/scroll-animations-1/
relations:
  INSPIRED_BY:
  - FF-SRC-0003
  IMPLEMENTED_BY:
  - FF-REC-0004
---

# Scroll-linked framed reveal

## Mechanism

```css
.plate { background: #F5F0E6; color: #231F20; overflow: clip; }
.plate img { inline-size: 100%; display: block; }
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) and (animation-range: entry 10% cover 50%) {
    .plate img { animation: reveal auto linear both; animation-timeline: view(); animation-range: entry 10% cover 50%; }
    @keyframes reveal { from { scale: .94; } to { scale: 1; } }
  }
}
```

## Verify

Keep the complete figure in the static baseline.

## Sources

[FF-SRC-0003](../../observatory/sources/motion-space/w3c-view-timelines.md) · [FF-REC-0004](../../laboratory/scroll-reveal/RECIPE.md)
