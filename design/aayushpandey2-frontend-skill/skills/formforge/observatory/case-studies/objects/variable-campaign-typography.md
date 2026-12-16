---
id: FF-STUDY-0021
schema_version: 1
kind: study
title: The Public Theater and elastic campaign typography
summary: Vary show-level density and title relationships while maintaining stable venue identity and usable event information.
category: expressive
status: active
purposes:
- PERSUADE
- EXPERIENCE
ambition:
- EXPRESSIVE
source_url: https://www.pentagram.com/work/the-public-theater
relations:
  INSPIRED_BY:
  - FF-SRC-0024
  COMPLEMENTS:
  - FF-TECH-0008
---

# The Public Theater and elastic campaign typography

The identity draws on street typography and later variants document more structured organization.

## Transfer

Change the title scale per event and keep venue and access navigation in place.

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

Pentagram campaign specimens and documentation. Live ticketing, event navigation and commercial type rights outside scope.

[FF-SRC-0024](../../sources/brand-objects/public.md) · [FF-TECH-0008](../../../atlas/visual-languages/elastic-campaign-identity.md)
