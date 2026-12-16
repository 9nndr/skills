---
id: FF-TECH-0059
schema_version: 1
kind: technique
title: "Scanline phosphor screen"
summary: "Static two-pixel scanlines and a restrained halo distinguish a phosphor display surround."
category: materials
entry_type: technique
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A terminal pane needs an authentic decorative edge."
- "The display text sits above the scanline layer on a solid backing."
avoid_when:
- "Scanlines must cross small text or status symbols."
- "The screen requires rapid alternating brightness."
parameters:
- 'Fixed: Text never relies on the scanline for a boundary.'
- 'Variable: Use a 2px repeat and less than 8% alpha around an opaque charcoal reading box.'
- 'Fallback: Remove texture and glow in forced colors.'
responsive: "390px: use scanlines on the header strip only. 1440px: use a full perimeter around one untextured console."
purposes: [OPERATE, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://bg.ibelick.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0075
---

# Scanline phosphor screen

## Mechanism

```css
.monitor {
  --ground: #0C1C12; --phosphor: #A8F6B5;
  color: var(--phosphor); font-family: ui-monospace, monospace;
  background: repeating-linear-gradient(0deg, #153D23 0 1px, var(--ground) 1px 3px);
  border: 2px solid #4A7F56;
}
.monitor strong { text-shadow: 0 0 .28rem #5CD68470; }
@media (forced-colors: active) { .monitor strong { text-shadow: none; } }
```

## Verify

Keep scanline contrast low and use crisp visible text.

## Sources

[FF-SRC-0075](../../observatory/sources/computational-data/bg-ibelick.md)
