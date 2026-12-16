---
id: FF-STUDY-0033
schema_version: 1
kind: study
title: GT America Intl and width allocation across scripts
summary: Choose type width by role and script, with independent fallbacks and coordinated display, text and mono treatments.
category: expressive
status: active
purposes:
- INFORM
- EXPERIENCE
ambition:
- EXPRESSIVE
source_url: https://www.gt-america.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0042
  - FF-SRC-0043
  COMPLEMENTS:
  - FF-TECH-0012
---

# GT America Intl and width allocation across scripts

Grilli Type presents multiple widths and a Mono branch, and the Intl specimen lists several scripts.

## Transfer

Give scripts their own stacks and preserve the same semantic roles.

```css
.reading { --font-body: "IBM Plex Sans", system-ui, sans-serif; --ink: #22251F; color: var(--ink); }
.reading p { font: 400 1rem/1.6 var(--font-body); max-inline-size: 60ch; }
.reading :lang(hi) { font-family: "IBM Plex Sans Devanagari", "Noto Sans Devanagari", sans-serif; }
.reading :lang(ar) { font-family: "IBM Plex Sans Arabic", "Noto Sans Arabic", sans-serif; }
.reading output { font: 500 1rem "IBM Plex Mono", ui-monospace; font-variant-numeric: tabular-nums; }
```

Foundry specimen material, public control inventory and bounded render recovery. Live script metrics and type licensing beyond research remain open.

[FF-SRC-0042](../../sources/editorial-type/gtamerica.md) · [FF-SRC-0043](../../sources/editorial-type/ibmplex.md) · [FF-TECH-0012](../../../atlas/typography/roles-and-script-fallbacks.md)
