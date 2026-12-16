# Routing and modes

For explicit invocations, use the [slash command router](../SKILL.md#slash-command-router). For ordinary requests, choose the smallest boundary that covers affected callers. Use the project's stack and authorized visual direction. Raise verification with consequences and effort with technical or visual complexity.

| Intent | Expected output |
| --- | --- |
| CREATE, REDESIGN, REFINE, EXTEND, REPAIR | Scoped change and verification |
| REPRODUCE, ADAPT | Authorized reference or behavior adapted to the target |
| AUDIT, CRITIQUE, EXPLORE | Evidence-backed findings or alternatives |
| DOCUMENT, OPTIMIZE, EXPLAIN | Decision record, measured improvement or focused example |

| Purpose | Primary evidence |
| --- | --- |
| OPERATE | Task completion, state clarity and recovery |
| INFORM | Legible hierarchy, provenance and comparison |
| PERSUADE | Clear offer, credible evidence and action |
| EXPLORE | Orientation, lookup and routes back |
| EXPERIENCE | Continuity, settled states and device fit |
| LEARN | Worked example and a predictable next step |

| Mode | Advisory kernel + reference tokens | Passes |
| --- | ---: | ---: |
| QUICK | 1.6–2.6k | 1 |
| STANDARD | 2.6–5.2k | 2 |
| PREMIUM | 5.2–9k | 3 |
| FLAGSHIP | 8–14k | 5 |

On turn 1, read available `PRODUCT.md` and `DESIGN.md` in the project. When either is missing, use repository evidence for that role. Start with CSS tokens and reusable UI in an existing codebase. Record user-pinned style choices and allow them to override aesthetic warnings.

For PERSUADE and EXPERIENCE, deal two contrasting [T01–T10 tastes](fonts-and-type-systems.md) against the default direction. Compare both with the same content and task. Choose one and apply its full token, type and surface system within the pinned constraints.

Repository reads and tool output are additional. Reload decisions after compaction using the nearest project record. When execution is unavailable, record which evidence is pending.

| Load | Decision |
| --- | --- |
| [routing-and-modes](routing-and-modes.md) | Classify intent, authority, effort and evidence |
| [creative-direction](creative-direction.md) | Select a direction and calibrate visual ambition |
| [layout-and-css](layout-and-css.md) | Resolve HTML structure, layout and reflow |
| [color-and-surfaces](color-and-surfaces.md) | Pair semantic colors and surface states |
| [fonts-and-type-systems](fonts-and-type-systems.md) | Choose type roles, stacks and font delivery |
| [components-and-buttons](components-and-buttons.md) | Build controls and manage component state |
| [motion-and-interactions](motion-and-interactions.md) | Implement timing, motion and interaction states |
| [accessibility-engineering](accessibility-engineering.md) | Check semantics, focus, contrast and keyboard behavior |
| [performance-and-economy](performance-and-economy.md) | Reduce runtime, asset weight and rendering cost |
| [verification-and-critique](verification-and-critique.md) | Apply audit gates and verify rendered craft |

```html
<main id="main">
  <h1>Shipment exceptions</h1>
  <p role="status">Three open exceptions</p>
  <details><summary>Delivery 371 · Missing scan</summary><p>Confirm receipt at Dock 4.</p></details>
</main>
```

This OPERATE example fits a narrow repair. Verify the summary with keyboard input and exercise pending, empty and recovery states if data changes.

[HTML interactive elements](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-details-element) · [Stitch DESIGN.md specification](https://github.com/google-labs-code/design.md)
