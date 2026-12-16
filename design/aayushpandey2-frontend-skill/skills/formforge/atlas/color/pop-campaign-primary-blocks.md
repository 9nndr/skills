---
id: FF-TECH-0040
schema_version: 1
kind: technique
title: "Pop campaign primary blocks"
summary: "Cobalt, coral and marigold carry three recognizable campaign panels with approved ink pairs."
category: color
entry_type: technique
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A campaign needs a different accent for three chapter roles."
- "One shared shape or type hierarchy ties the set together."
avoid_when:
- "All three colors would compete on each card."
- "A product alert uses those same accents for severity."
parameters:
- 'Fixed: Each color block has a named foreground and border pair.'
- 'Variable: Choose one dominant block and use the other colors as small support accents.'
- 'Fallback: Retain chapter names and standard outlines in monochrome.'
responsive: "390px: stack solid blocks with one accent visible at a time. 1440px: tile the three chapters in unequal areas while limiting each to one main fill."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.pentagram.com/work/the-public-theater
relations:
  INSPIRED_BY:
  - FF-SRC-0024
---

# Pop campaign primary blocks

## Mechanism

```css
.chapter {
  --block: #293CC9; --ink: #FFFFFF;
  background: var(--block); color: var(--ink);
  padding: clamp(1rem, 4vw, 3rem);
  border-block-start: 3px solid currentColor;
}
.chapter[data-theme="coral"] { --block: #FF856F; --ink: #241713; }
.chapter[data-theme="gold"] { --block: #FFC12F; --ink: #241713; }
.chapter a { color: inherit; text-underline-offset: .2em; }
```

## Verify

Use named chapters so colored panels also work in monochrome.

## Sources

[FF-SRC-0024](../../observatory/sources/brand-objects/public.md)
