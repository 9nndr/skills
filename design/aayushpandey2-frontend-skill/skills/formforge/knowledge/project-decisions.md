# Project decisions

Record material decisions after approval or implementation. Include status, date, owner, evidence, tradeoffs, affected files and the condition that would trigger review. Link earlier decisions when a choice supersedes them.

For an accepted change, merge only the relevant keys into [Stitch DESIGN.md](design-system-memory.md). Retain provenance in the decision record.

```md
## Colors
Use the chosen token on accepted records and the stale token on superseded ones.
```

```yaml
colors:
  chosen: "#285744"
  stale: "#874419"
```

```css
:root {
  --paper: #F6F4ED; --ink: #252921;
  --chosen: #285744; --stale: #874419;
  --font-body: "Source Sans 3", system-ui, sans-serif;
  --font-data: "IBM Plex Mono", ui-monospace, monospace;
}
.decision-id { color: var(--ink); font-family: var(--font-data); }
[data-status="accepted"] { border-inline-start: 3px solid var(--chosen); }
[data-status="superseded"] { border-inline-start: 3px solid var(--stale); }
```

| Rank | Case | Pass | Fail |
| --- | --- | --- | --- |
| P0 | Decision blocks access | Evidence confirms affected users can complete the action | An accepted change introduces a blocker |
| P1 | Regression | The record names behavior current callers depend on | Shared behavior shifts silently |
| P2 | Provenance | The accepted choice links to its brief, token and implementation | A precedent is treated as a project decision |
| P3 | Revisit | A measurable condition triggers review | A minor exception has no exit condition |

Link [design system memory](design-system-memory.md) for current token values and [verification cases](verification-cases.md) for reproduced evidence.

[Architecture decision records](https://adr.github.io/)
