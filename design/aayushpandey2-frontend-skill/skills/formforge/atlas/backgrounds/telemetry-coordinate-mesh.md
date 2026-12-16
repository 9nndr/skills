---
id: FF-TECH-0027
schema_version: 1
kind: technique
title: "Telemetry coordinate mesh"
summary: "A dim coordinate mesh and west-weighted vignette establish a stable telemetry plane."
category: backgrounds
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A command surface needs a stable position cue beside a plot."
- "The grid can share axes with an actual readout."
avoid_when:
- "The mesh might be mistaken for plotted data."
- "The command layer has many small focusable targets over the mesh."
parameters:
- 'Fixed: Labels and essential axes have their own opaque background.'
- 'Variable: 48px major spacing, 1px lines at 10–14% alpha and one low-glare radial falloff.'
- 'Fallback: Retain labeled axes and remove decorative geometry in forced colors.'
responsive: "390px: keep two major guides in the plot area and stack readouts below. 1440px: run the full mesh behind a docked readout rail."
purposes: [OPERATE, INFORM]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: minimal
source_url: https://linear.app/
relations:
  USES_ASSET:
  - FF-AST-0003
  - FF-AST-0004
  INSPIRED_BY:
  - FF-SRC-0002
---

# Telemetry coordinate mesh

## Mechanism

```css
.scope {
  --mesh: #8DD8D830;
  --ground: #101719;
  --step: 2rem;
  background: radial-gradient(ellipse at 18% 40%, transparent, #101719D0),
    linear-gradient(to right, var(--mesh) 1px, transparent 1px) 0 0 / var(--step) var(--step),
    linear-gradient(to bottom, var(--mesh) 1px, transparent 1px) 0 0 / var(--step) var(--step),
    var(--ground);
  color: #E7FAFA;
}
```

## Verify

Reserve brighter lines for plotted signals.

## Sources

[FF-SRC-0002](../../observatory/sources/operations/linear-home.md) · [FF-AST-0003](../../assets/circuit-signal-trace/ASSET.md) · [FF-AST-0004](../../assets/orbital-radar-reticle/ASSET.md)
