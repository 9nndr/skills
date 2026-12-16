---
id: FF-TECH-0015
schema_version: 1
kind: technique
title: Local evidence and caveat
summary: Move the finding, measure and caveat as a unit when an editorial layout or representation changes.
category: composition
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: Fits reports, editorial comparisons and explanatory charts with a stated scope. Reuse the existing data definitions.
select_when:
- A comparison needs an adjacent qualifier to prevent an unsupported inference.
- The same content moves between lead and supporting positions or between different sizes of figure.
avoid_when:
- Grouping two measures implies comparison across incompatible scopes or units.
- Free arrangement would separate an essential limitation from the claim it qualifies.
parameters:
- 'Fixed: Keep names, units, population, observation window, exclusions and methodology route.'
- 'Variable: Vary lead position, visual representation, measure and supporting detail.'
- 'Fallback: Show a text comparison with the same qualifier when charts or media are absent.'
responsive: "390px: stack claim, measure and caveat as a unit. 1440px: align several units against the same annotation column."
purposes: [INFORM, LEARN, OPERATE]
ambition: [PRESERVE, RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://ourworldindata.org/grapher/annual-co2-emissions-per-country
relations:
  INSPIRED_BY:
  - FF-STUDY-0011
  - FF-STUDY-0031
  - FF-SRC-0039
  COMPLEMENTS:
  - FF-TECH-0009
  - FF-TECH-0013
---

# Local evidence and caveat

## Mechanism

```html
<figure aria-labelledby="evidence">
  <figcaption id="evidence">East route had the largest count in March.</figcaption>
  <table>
    <caption>Observed trips, March</caption>
    <thead><tr><th scope="col">Route</th><th scope="col">Trips</th></tr></thead>
    <tbody><tr><th scope="row">East</th><td>74</td></tr><tr><th scope="row">West</th><td>57</td></tr></tbody>
  </table>
  <p>Counts exclude trips with missing route records.</p>
</figure>
<style>#evidence { background: #09090B; color: #F4F4F5; }</style>
```

## Verify

Move claim, units, method and caveat together at each breakpoint.

## Sources

[FF-SRC-0039](../../observatory/sources/computational-data/owid.md) · [Claim, comparison and caveat](../../observatory/case-studies/editorial/claim-comparison-caveat.md) · [Portable metric definition](../../observatory/case-studies/computational/portable-metric-definition.md) · [Direct chart labels](../color/selective-chart-accent.md)
