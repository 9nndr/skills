---
id: FF-TECH-0031
schema_version: 1
kind: technique
title: "Prismatic aurora mesh"
summary: "Overlapping color lobes and a thin caustic give a fixed background optical depth beneath glass."
category: backgrounds
entry_type: technique
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Use native CSS gradients with optional OKLCH."
select_when:
- "A few translucent panels share one light source."
- "The base remains legible without translucency."
avoid_when:
- "Dense forms require stable colors below every input."
- "Wide-gamut tint shifts could erase panel edges."
parameters:
- 'Fixed: Each panel has a tested opaque fallback.'
- 'Variable: Use two broad OKLCH lobes, one faint caustic and a neutral darkest stop.'
- 'Fallback: Serve sRGB gradients and solid panels if advanced color or blur is unavailable.'
responsive: "390px: crop to one lobe above a single-column panel stack. 1440px: expose a second lobe near the outer edge of the wide stage."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: moderate
visual_complexity: rich
source_url: https://bg.ibelick.com/
relations:
  USES_ASSET:
  - FF-AST-0009
  IMPLEMENTED_BY:
  - FF-REC-0003
  INSPIRED_BY:
  - FF-SRC-0075
---

# Prismatic aurora mesh

## Mechanism

```css
.aurora {
  --base: #101326; --pink: #F3A0EB80; --ice: #73F2EAA6;
  color: #F9FCFF;
  background:
    radial-gradient(ellipse at 78% 27%, var(--pink), transparent 54%),
    radial-gradient(ellipse at 25% 72%, var(--ice), transparent 59%),
    linear-gradient(144deg, transparent 49%, #CEDAFF38 50%, transparent 51%),
    var(--base);
}
.aurora p { background: var(--base); padding: .75rem; }
```

## Verify

Use one dark backing for labels over the brightest lobe.

## Sources

[FF-SRC-0075](../../observatory/sources/computational-data/bg-ibelick.md) · [FF-REC-0003](../../laboratory/line-field/RECIPE.md) · [FF-AST-0009](../../assets/living-mesh-aurora/ASSET.md)
