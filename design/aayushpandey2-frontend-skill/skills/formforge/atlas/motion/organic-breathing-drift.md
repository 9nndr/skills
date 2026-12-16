---
id: FF-TECH-0066
schema_version: 1
kind: technique
title: "Organic breathing drift"
summary: "A near-static botanical silhouette gently changes position over one finite breathing cycle."
category: motion
entry_type: technique
taste_theme: "T07 Botanical"
status: active
compatibility: "Use a static HTML or SVG layer with optional CSS transform keyframes."
select_when:
- "A decorative organic form has room to drift without attracting attention."
- "A single quiet cue reinforces the scene."
avoid_when:
- "Continuous motion would intrude on reading or focus."
- "A fixed reference diagram needs exact coordinates."
parameters:
- 'Fixed: The content and controls never move.'
- 'Variable: Use a 4–6s cycle and 2–4px translation with smooth reversible easing.'
- 'Fallback: Keep a fully still silhouette under reduced motion and pause on user request if longer motion repeats.'
responsive: "390px: use a still crop around the body of the form. 1440px: allow one gentle cycle in a side margin away from prose."
purposes: [EXPERIENCE, PERSUADE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://emilkowal.ski/
relations:
  USES_ASSET:
  - FF-AST-0005
  INSPIRED_BY:
  - FF-SRC-0086
---

# Organic breathing drift

## Mechanism

```css
.botanical { background: #F4F1EA; color: #2C352D; transform: translateY(0); }
@media (prefers-reduced-motion: no-preference) {
  .botanical[data-enter] { animation: breathe 2.4s ease-in-out 1; }
  @keyframes breathe {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-3px); }
  }
}
```

## Verify

Trigger one cycle on deliberate entry and keep the final pose available.

If using the linked blob, keep its static path and apply one CSS cycle to the wrapper.

## Sources

[FF-SRC-0086](../../observatory/sources/motion-space/emil-kowalski.md) · [FF-AST-0005](../../assets/liquid-morph-blob/ASSET.md)
