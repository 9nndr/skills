---
id: FF-TECH-0065
schema_version: 1
kind: technique
title: "Curtain mask editorial reveal"
summary: "A single slow matte wipe reveals a photograph while the headline and action stay available."
category: motion
entry_type: technique
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "The hero image rewards one deliberate reveal."
- "The complete still remains useful without movement."
avoid_when:
- "The wipe conceals an active control or primary message."
- "Repeating it would slow browsing between collection items."
parameters:
- 'Fixed: The headline and action are fully visible from the start.'
- 'Variable: Use a 350–500ms sweep with `cubic-bezier(0.22, 1, 0.36, 1)`.'
- 'Fallback: Show the whole crop immediately under reduced motion.'
responsive: "390px: keep the complete image static if a short screen would cut the reveal. 1440px: allow one bounded decorative sweep inside the gallery frame."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/TR/css-masking-1/
relations:
  INSPIRED_BY:
  - FF-SRC-0083
---

# Curtain mask editorial reveal

## Mechanism

```css
.reveal img { background: #0E0D0C; color: #F2ECE1; display: block; inline-size: 100%; }
@media (prefers-reduced-motion: no-preference) {
  @supports (clip-path: inset(0)) {
    .reveal[data-enter] img { animation: curtain 580ms cubic-bezier(.2,.65,.3,1) both; }
    @keyframes curtain {
      from { clip-path: inset(0 100% 0 0); }
      to { clip-path: inset(0); }
    }
  }
}
```

## Verify

Wipe only noninteractive media and leave the settled image visible by default.

## Sources

[FF-SRC-0083](../../observatory/sources/motion-space/w3c-css-masking.md)
