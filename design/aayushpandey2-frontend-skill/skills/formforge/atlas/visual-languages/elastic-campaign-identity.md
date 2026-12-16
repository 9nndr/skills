---
id: FF-TECH-0008
schema_version: 1
kind: technique
title: Campaign identity with stable event information
summary: Vary how titles are set across a program while keeping the venue, schedule and access route predictable.
category: visual-languages
entry_type: visual-language
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: Use approved identity tokens and live text. Suits cultural, exhibition and seasonal programs.
select_when:
- Distinct events need their own display treatment within a recognizable series.
- Visitors must still find the date, venue and access information quickly.
avoid_when:
- The surface is primarily a dense schedule, transaction or operational tool that benefits from uniform navigation.
- Full titles cannot fit in real text with reliable wrap, adequate contrast and a usable fallback font.
parameters:
- 'Fixed: Preserve attribution, order of title and schedule, and location of the access control.'
- 'Variable: Vary title scale, measure, spacing and weight within the reserved slot.'
- 'Fallback: Keep regular wrapping titles, complete metadata and the same action.'
responsive: "390px: allow taller wrapping cards. 1440px: vary title span inside a stable track and keep schedule information aligned."
purposes: [PERSUADE, EXPERIENCE, INFORM]
ambition: [EXPRESSIVE, RESTRAINED]
intents: [CREATE, REDESIGN, EXPLORE, ADAPT]
scope: [SURFACE, MULTI_SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.pentagram.com/work/the-public-theater
relations:
  INSPIRED_BY:
  - FF-STUDY-0021
  - FF-SRC-0024
---

# Campaign identity with stable event information

## Mechanism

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

## Verify

Change the title scale per event and keep venue and access navigation in place.

## Sources

[FF-SRC-0024](../../observatory/sources/brand-objects/public.md) · [Campaign typography case study](../../observatory/case-studies/objects/variable-campaign-typography.md)
