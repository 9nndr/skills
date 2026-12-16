---
id: FF-STUDY-0031
schema_version: 1
kind: study
title: Our World in Data and keeping metric semantics through comparison
summary: Keep units, population and exclusions visible across chart and table views so editorial clarity survives exploration.
category: expressive
status: active
purposes:
- INFORM
- EXPLORE
ambition:
- EXPRESSIVE
source_url: https://ourworldindata.org/grapher/annual-co2-emissions-per-country
relations:
  INSPIRED_BY:
  - FF-SRC-0039
  COMPLEMENTS:
  - FF-TECH-0015
---

# Our World in Data and keeping metric semantics through comparison

The metric excludes land-use change, uses territorial attribution, and handles international shipping and aviation outside individual national totals.

## Transfer

Define units, interval and denominator once and retain them in the table.

```html
<table>
  <caption>Water use per household, litres per day, June</caption>
  <thead><tr><th scope="col">District</th><th scope="col">Litres per household per day</th></tr></thead>
  <tbody><tr><th scope="row">North</th><td>115</td></tr><tr><th scope="row">East</th><td>124</td></tr></tbody>
</table>
<p>Illustrative data. Households without readings are excluded.</p>
```

Chart, documentation and a narrow Line → Table → Line exercise. Download and assistive technology remain untested.

[FF-SRC-0039](../../sources/computational-data/owid.md) · [FF-TECH-0015](../../../atlas/composition/local-evidence-and-caveat.md)
