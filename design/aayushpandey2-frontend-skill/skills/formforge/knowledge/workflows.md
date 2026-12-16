# Workflows

Choose a repair, redesign, motion or audit workflow and define the evidence for completion.

| Rank | Task | Action | Pass | Fail |
| --- | --- | --- | --- | --- |
| P0 | Scoped repair | Reproduce, trace shared callers, patch, rerun | Target flow and baseline both work | The patch shifts a shared state |
| P2 | Visual redesign | Choose direction, prototype, compare in real content, verify | Hierarchy holds at narrow and wide widths | The focal asset obscures the next action |
| P1 | Accessible motion | Build settled fallback, add media-gated enhancement, exercise reversal | Static content and keyboard path remain complete | Reduced motion hides an animation endpoint |
| P3 | Design audit | Capture representative states, prioritize by severity, record evidence | Findings identify concrete paths and checks | Unsupported claims are marked PASS |

For a redesign, map this example to the [Stitch DESIGN.md](design-system-memory.md) tokens. Update the rationale only after the prototype passes review.

```md
## Overview
Preserve the primary task and show its result in the same region.
## Typography
Set headings in Fraunces and output values in IBM Plex Mono.
## Layout & Spacing
Keep a single reading column until the result can fit beside its input.
```

```css
:root {
  --page: #FAF7F1; --text: #262622; --accent: #225B48;
  --font-heading: Fraunces, Georgia, serif;
  --font-body: "Source Sans 3", system-ui, sans-serif;
  --font-data: "IBM Plex Mono", ui-monospace, monospace;
}
.prototype { color: var(--text); background: var(--page); }
.prototype h1 { font: 650 clamp(2rem, 5vi, 4rem)/1.05 var(--font-heading); }
.prototype output { font: 600 1rem/1.25 var(--font-data); color: var(--accent); }
```

Rank findings by their effect. Batch authorized P0/P1 repairs and recheck at 390px and 1440px. Start with [routing and modes](../references/routing-and-modes.md) and finish with [verification](../references/verification-and-critique.md). Record project facts only after the relevant authority or evidence confirms them.

[Web Interface Guidelines](https://vercel.com/design/guidelines)
