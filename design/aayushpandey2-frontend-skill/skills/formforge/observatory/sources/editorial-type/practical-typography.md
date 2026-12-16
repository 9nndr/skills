---
id: FF-SRC-0053
schema_version: 1
kind: source
title: Butterick’s Practical Typography
summary: The introduction prioritizes body copy and connects point size, line spacing and line length.
category: documentation
status: active
url: https://practicaltypography.com/typography-in-ten-minutes.html
creator: Matthew Butterick
purposes:
- INFORM
- LEARN
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- body type
- reading measure
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Butterick’s Practical Typography

## Formforge example

```css
.reading {
  --paper: #F7EFDF; --ink: #262420;
  background: var(--paper); color: var(--ink);
  font: 430 1.08rem/1.68 "Source Sans 3", system-ui, sans-serif;
  max-inline-size: 62ch; margin-inline: auto;
}
.reading h1 { font: 600 clamp(2rem, 5vi, 4rem)/1.08 Literata, Georgia, serif; }
.reading p { margin-block: 0 1.1em; }
```

[Original resource](https://practicaltypography.com/typography-in-ten-minutes.html) · [FF-TECH-0090](../../../atlas/typography/humanist-warm-reading-rhythm.md)
