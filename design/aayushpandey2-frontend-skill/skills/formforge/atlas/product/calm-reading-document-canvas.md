---
id: FF-TECH-0079
schema_version: 1
kind: technique
title: "Calm reading document canvas"
summary: "A warm 65ch document plane and quiet outline support long reading and reliable print."
category: product
entry_type: pattern
taste_theme: "T03 Archival Print"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A long document has stable heading anchors."
- "Printing or copying clean text matters."
avoid_when:
- "Most visitors need a dense multi-column data tool."
- "An outline would repeat a very short document."
parameters:
- 'Fixed: Heading hierarchy and stable fragments stay intact.'
- 'Variable: Use a cotton ground, dark serif body, 60–70ch measure and modest note marks.'
- 'Fallback: Print black on white with the chapter hierarchy and figure captions.'
responsive: "390px: collapse the outline into a native disclosure and use the full reading measure available. 1440px: place a sticky outline beside a single centered document plane."
purposes: [INFORM, LEARN, OPERATE]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://practicaltypography.com/typography-in-ten-minutes.html
relations:
  INSPIRED_BY:
  - FF-SRC-0053
---

# Calm reading document canvas

## Mechanism

```css
.document {
  --stock: #FAF5EB; --ink: #27241F;
  max-inline-size: 65ch; margin-inline: auto;
  background: var(--stock); color: var(--ink);
  font: 1.05rem/1.65 Georgia, serif;
  padding: clamp(1rem, 6vw, 4rem);
}
.document h2 { scroll-margin-block-start: 2rem; }
@media print { .document { max-inline-size: none; background: #FFFFFF; padding: 0; } }
```

## Verify

Keep landmarks and headings so the scrollable document has a usable outline.

## Sources

[FF-SRC-0053](../../observatory/sources/editorial-type/practical-typography.md)
