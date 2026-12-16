---
id: FF-SRC-0024
schema_version: 1
kind: source
title: The Public Theater graphic identity
summary: Pentagram describes a street-lettering vocabulary and later refinements which keep the identity active while making it more structured.
category: studio
status: active
url: https://www.pentagram.com/work/the-public-theater
creator: Pentagram for The Public Theater
purposes:
- EXPERIENCE
- PERSUADE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- branding
- typography
- graphic-rhythm
accessed_on: '2026-12-03'
license: Design artwork, brand identity, photography and licensed typefaces remain reference only.
redistribution: REFERENCE_ONLY
---

# The Public Theater graphic identity

## Formforge example

```css
.campaign {
  --ink: #241521; --paper: #FFD6E9; --title-scale: 8vi;
  color: var(--ink); background: var(--paper);
  display: grid; grid-template-areas: "title" "metadata" "access"; gap: 1rem;
}
.campaign[data-issue="winter"] { --paper: #E0EAFF; --title-scale: 5vi; }
.campaign h1 { grid-area: title; font: 750 clamp(2rem, var(--title-scale), 6rem)/1 "Bricolage Grotesque", system-ui; }
.campaign dl { grid-area: metadata; border-block-start: 1px solid currentColor; }
.campaign nav { grid-area: access; }
```

[Original resource](https://www.pentagram.com/work/the-public-theater) · [FF-TECH-0008](../../../atlas/visual-languages/elastic-campaign-identity.md)
