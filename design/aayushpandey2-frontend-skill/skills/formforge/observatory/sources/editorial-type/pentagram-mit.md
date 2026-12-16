---
id: FF-SRC-0016
schema_version: 1
kind: source
title: MIT Technology Review editorial identity
summary: The studio describes a single 45-degree cut in the new monogram which is carried into picture cropping, typography and information callouts.
category: studio
status: active
url: https://www.pentagram.com/work/mit-technology-review
creator: Pentagram for MIT Technology Review
purposes:
- INFORM
- EXPERIENCE
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- graphic-identity
- editorial
- typography
accessed_on: '2026-12-03'
license: Monogram, issue art and typefaces are third-party material. Study the relationship between applications, with fresh geometry and art.
redistribution: REFERENCE_ONLY
---

# MIT Technology Review editorial identity

## Formforge example

```css
.issue {
  --ink: #202527;
  --ground: #F5F4ED;
  color: var(--ink); background: var(--ground);
  display: grid; grid-template-columns: 2fr minmax(0, 3fr); gap: 1rem;
}
.issue h1 { grid-column: 1 / -1; border-block-start: 1px solid currentColor; }
```

[Original resource](https://www.pentagram.com/work/mit-technology-review)
