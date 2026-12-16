---
id: FF-TECH-0100
schema_version: 1
kind: technique
title: "Chromatic split retro accent"
summary: "A brief one-pixel RGB fringe adds CRT character to an interactive title without degrading the main glyph."
category: visual-effects
entry_type: technique
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "One short terminal-themed title has a real interactive trigger."
- "A visible solid state cue accompanies the fringe."
avoid_when:
- "Small text must stay undistorted."
- "Rapid repeated state changes could create a flashing effect."
parameters:
- 'Fixed: The underlying glyph stays crisp and its target fixed.'
- 'Variable: Use 1px red/cyan edge offsets and at most 100–140ms local response.'
- 'Fallback: Use the steady core glyph without fringe under reduced motion or forced colors.'
responsive: "390px: limit the accent to a short display label. 1440px: allow it on one interactive headline above the terminal pane."
purposes: [EXPERIENCE, PERSUADE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://magicui.design/
relations:
  INSPIRED_BY:
  - FF-SRC-0072
---

# Chromatic split retro accent

## Mechanism

```css
.crt-title { color: #E8FFF0; background: #112015; }
@media (hover: hover) and (prefers-reduced-motion: no-preference) {
  .crt-title:hover { animation: rgb-cut 180ms steps(1, end); }
  @keyframes rgb-cut {
    0% { text-shadow: -1px 0 #EF5A6A, 1px 0 #40E5F1; }
    60%, 100% { text-shadow: none; }
  }
}
```

## Verify

Keep the primary glyph sharp and avoid shifting its hit area.

## Sources

[FF-SRC-0072](../../observatory/sources/brand-objects/magic-ui.md)
