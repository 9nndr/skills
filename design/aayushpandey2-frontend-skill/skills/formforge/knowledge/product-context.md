# Product context

On turn 1, find and read the project’s PRODUCT.md. Use verified project facts to fill missing fields. Record audience, primary task, domain vocabulary, authenticated roles, data provenance, device constraints and required recovery. Use approved task names in controls and preserve the user's navigation state across errors.

Keep user and journey facts in PRODUCT.md. Transfer their visual implications to the [Stitch DESIGN.md](design-system-memory.md) overview.

```md
## Overview
Reviewers need to identify failed deliveries and retry without losing the queue.
## Colors
Pair warning and error colors with explicit labels.
## Typography
Use a stable numeric face for tracking numbers and readable body type for notes.
```

```css
:root {
  --canvas: #F4F7F4; --content: #162721;
  --warning: #783B14; --error: #962A28;
  --font-heading: "IBM Plex Sans", system-ui, sans-serif;
  --font-body: "Source Sans 3", system-ui, sans-serif;
  --font-data: "IBM Plex Mono", ui-monospace, monospace;
}
[data-state="warning"] { color: var(--warning); font-weight: 650; }
[data-state="error"] { color: var(--error); border-inline-start: 2px solid currentColor; }
```

| Rank | Case | Pass | Fail |
| --- | --- | --- | --- |
| P0 | Required action | The primary journey works by keyboard and at narrow width | The user cannot complete a required step |
| P1 | Recovery | Pending, empty, and error states give a next action | An error drops entered values |
| P2 | Vocabulary | Labels match named domain objects | Different areas invent names for the same object |
| P3 | Status copy | Short outcomes retain the action and object | A repeated word obscures the result |

Choose durable task navigation and use disclosures for optional context. Select matching [components](../references/components-and-buttons.md) and record accepted departures from the existing system.

[GOV.UK task list](https://design-system.service.gov.uk/components/task-list/)
