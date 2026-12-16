---
id: FF-TECH-0060
schema_version: 1
kind: technique
title: "Ribbed fluted glass panel"
summary: "Scoped backdrop blur and vertical specular bands create a translucent fluted divider."
category: materials
entry_type: technique
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Use scoped CSS blur and static gradients."
select_when:
- "A glass partition separates two optical planes."
- "Text can remain on an opaque inner backing."
avoid_when:
- "Moving media would expose control contrast gaps."
- "Several adjacent panes would require large filter regions."
parameters:
- 'Fixed: Labels remain on an opaque backing with an independent outline.'
- 'Variable: Use 8–16px flutes, restrained edge dispersion and 8–12px background blur.'
- 'Fallback: Use a solid pane if backdrop blur fails or in forced colors.'
responsive: "390px: retain only a short fluted band beside a solid panel. 1440px: expose the flutes along one wide decorative side pane."
purposes: [EXPERIENCE, PERSUADE]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: moderate
visual_complexity: rich
source_url: https://www.w3.org/TR/filter-effects-2/
relations:
  USES_ASSET:
  - FF-AST-0012
  INSPIRED_BY:
  - FF-SRC-0084
---

# Ribbed fluted glass panel

## Mechanism

```css
.fluted {
  --panel: #DCE8EA; --ink: #172A32;
  color: var(--ink); border: 1px solid #748A96; background: var(--panel);
  padding: 1rem;
}
@supports (backdrop-filter: blur(10px)) {
  .fluted { background: repeating-linear-gradient(90deg, #F4FFFF66 0 1px, #E4F0F0DF 2px 11px); backdrop-filter: blur(10px); }
}
.fluted p { background: var(--panel); padding: .5rem; }
```

## Verify

Keep ribs behind the content and use an opaque fallback.

The view looks smeared → reduce filter radius and keep the highest sheen on one edge.

## Sources

[FF-SRC-0084](../../observatory/sources/computational-data/w3c-filter-effects.md) · [FF-AST-0012](../../assets/fluted-glass-sheen/ASSET.md)
