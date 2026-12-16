---
id: FF-TECH-0102
schema_version: 1
kind: technique
title: "Magnetic cursor halo spark"
summary: "A bounded candy-colored halo follows fine-pointer intent while the call-to-action target stays fixed."
category: visual-effects
entry_type: technique
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "An expressive campaign has one focal CTA."
- "A static focus treatment already works without a pointer effect."
avoid_when:
- "The actual hit region would follow the pointer."
- "Multiple controls would compete with simultaneous halos."
parameters:
- 'Fixed: The target and focus outline never move.'
- 'Variable: Use a short 8–12px attraction radius and a tiny non-repeating spark.'
- 'Fallback: Use a static outline and instant checked feedback under reduced motion.'
responsive: "390px: keep the default static halo on coarse pointers and leave space around the CTA. 1440px: allow a local fine-pointer follower over a single lead action."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://rauno.me/craft/interaction-design
relations:
  INSPIRED_BY:
  - FF-SRC-0048
---

# Magnetic cursor halo spark

## Mechanism

```css
.spark { position: relative; isolation: isolate; color: #301F38; background: #FFD4EC; }
.spark::before {
  content: ""; position: absolute; z-index: -1; inset: -.35rem; border-radius: 99rem;
  pointer-events: none; opacity: 0; background: radial-gradient(circle at var(--px, 50%) var(--py, 50%), #F5A3F5, transparent 60%);
}
.spark:focus-visible { outline: 3px solid #69205B; outline-offset: 4px; }
@media (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) {
  .spark:hover::before { opacity: 1; }
}
```

## Verify

Move the decorative halo only and keep the control’s hit area fixed.

## Sources

[FF-SRC-0048](../../observatory/sources/motion-space/rauno-interaction-details.md)
