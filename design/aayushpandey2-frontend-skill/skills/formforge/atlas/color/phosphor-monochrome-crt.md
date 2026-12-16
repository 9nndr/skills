---
id: FF-TECH-0038
schema_version: 1
kind: technique
title: "Phosphor monochrome palette"
summary: "A single phosphor hue steps through three readable text levels on charcoal."
category: color
entry_type: technique
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A terminal-inspired pane needs a clear text hierarchy."
- "The aesthetic is intentional and the output is real text."
avoid_when:
- "Amber and emerald would become competing accents."
- "Dim mode needs text on translucent moving imagery."
parameters:
- 'Fixed: Primary, secondary and focus pairs all have explicit contrast floors.'
- 'Variable: Use one amber or emerald hue and three measured lightness levels.'
- 'Fallback: Use system text and borders in forced colors.'
responsive: "390px: drop any dim decorative hints and keep primary text for commands. 1440px: give metadata the middle step and keep the dimmest step for inert decoration."
purposes: [OPERATE, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://open-props.style/
relations:
  INSPIRED_BY:
  - FF-SRC-0077
---

# Phosphor monochrome palette

## Mechanism

```css
.crt {
  --ground: #0D1811; --phosphor: #B5FFC5;
  --secondary: #8FD8A1; --quiet: #78AA81;
  background: var(--ground); color: var(--phosphor);
  font-family: ui-monospace, monospace;
}
.crt label { color: var(--secondary); }
.crt small { color: var(--quiet); }
.crt a:focus-visible { outline: 2px solid var(--phosphor); }
```

## Verify

Keep dim metadata readable on the base.

## Sources

[FF-SRC-0077](../../observatory/sources/computational-data/open-props.md)
