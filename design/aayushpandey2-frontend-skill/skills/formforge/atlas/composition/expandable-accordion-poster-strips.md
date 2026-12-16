---
id: FF-TECH-0053
schema_version: 1
kind: technique
title: "Expandable accordion poster strips"
summary: "Colorful full-height campaign slices expand into readable chapters through native disclosure controls."
category: composition
entry_type: pattern
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Four or fewer campaigns can share a repeating chapter structure."
- "Every slice has a short named title and summary."
avoid_when:
- "Accidental focus would commit a change users cannot undo."
- "Chapter media needs an always-visible full-width comparison."
parameters:
- 'Fixed: Headings keep stable names and keyboard targets while width changes.'
- 'Variable: Use 3:1 expanded-to-idle width, stable headline labels and 180–260ms expansion.'
- 'Fallback: Use stacked disclosures, an instant state change under reduced motion and a complete static story without enhancements.'
responsive: "390px: stack short horizontal disclosure rows with complete visible labels. 1440px: lay out vertical poster slices with one wide active chapter."
purposes: [PERSUADE, EXPLORE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/
relations:
  INSPIRED_BY:
  - FF-SRC-0009
---

# Expandable accordion poster strips

## Mechanism

```html
<section aria-label="Poster chapters">
  <details name="posters"><summary>01 · Arrival</summary><p>Gather at the east gate.</p></details>
  <details name="posters"><summary>02 · Assembly</summary><p>Follow the marked aisle.</p></details>
</section>
<style>
details[name="posters"] { padding: 1rem; color: #181818; background: #F8CF43; border-block-end: 2px solid; }
details[name="posters"]:nth-child(even) { background: #FFB2D0; }
details[name="posters"] summary { min-block-size: 44px; font: 800 clamp(1.6rem, 4vi, 3rem)/1.1 system-ui; }
</style>
```

## Verify

Let open strips grow to their contents and keep each title focusable.

## Sources

[FF-SRC-0009](../../observatory/sources/operations/apg.md)
