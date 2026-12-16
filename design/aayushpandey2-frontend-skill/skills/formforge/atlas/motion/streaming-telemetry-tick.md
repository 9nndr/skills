---
id: FF-TECH-0064
schema_version: 1
kind: technique
title: "Streaming telemetry tick"
summary: "A local tick marks a meaningful data change without shifting the tabular readout or flooding announcements."
category: motion
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Values arrive as bounded status updates."
- "The interface can describe milestones in words."
avoid_when:
- "Every incoming token would cause a pulse."
- "A numeric change is the only way to detect a failure."
parameters:
- 'Fixed: Units, digit width and semantic labels stay stable.'
- 'Variable: Use tabular numerals and one 280ms accent on a local change indicator.'
- 'Fallback: Update a steady value and static dot under reduced motion.'
responsive: "390px: place the value below its label and append milestones in one stream. 1440px: align values in a fixed-width column and show a compact step stream beside them."
purposes: [OPERATE, INFORM]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://rauno.me/craft/interaction-design
relations:
  USES_ASSET:
  - FF-AST-0011
  INSPIRED_BY:
  - FF-SRC-0048
---

# Streaming telemetry tick

## Mechanism

```css
.readout {
  font: 600 1.5rem/1 ui-monospace, monospace; font-variant-numeric: tabular-nums; }
.readout output { display: inline-block; min-inline-size: 7ch; }
.readout .tick { color: #166145; opacity: .75; }
@media (prefers-reduced-motion: no-preference) {
  .readout[data-updated] .tick { animation: tick 280ms ease-out; }
  @keyframes tick { from { opacity: 0; translate: 0 3px; } to { opacity: .75; translate: 0 0; } }
}
```

## Verify

Use the linked bars only during activity. Announce settled milestones once.

## Sources

[FF-SRC-0048](../../observatory/sources/motion-space/rauno-interaction-details.md) · [FF-AST-0011](../../assets/waveform-equalizer-bars/ASSET.md)
