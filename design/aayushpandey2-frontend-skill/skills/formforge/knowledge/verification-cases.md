# Verification cases

Record the affected path, precondition, action, expected evidence, actual outcome and remaining scope. Use a static check for simple invariants and run an interaction for behavioral claims.

Use [Stitch DESIGN.md](design-system-memory.md) as the expected state for the rendered test. Compare resolved colors and actual font loading.

```yaml
colors: {primary: "#154EB4", neutral: "#F4F8F5"}
typography:
  label-md: {fontFamily: "IBM Plex Mono", fontSize: 1rem}
```

```css
:root {
  --surface: #F4F8F5; --ink: #1D2A24; --focus: #154EB4;
  --font-body: "IBM Plex Sans", system-ui, sans-serif;
  --font-data: "IBM Plex Mono", ui-monospace, monospace;
}
:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
output { font-family: var(--font-data); font-variant-numeric: tabular-nums; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
```

| Rank | Case | Pass | Fail |
| --- | --- | --- | --- |
| P0 | Keyboard dialog | Tab stays inside and Escape restores invoking focus | Focus reaches the background or is lost |
| P1 | Queue retry | The same record stays selected and the count matches the rows | The retry selects a different record |
| P2 | Responsive consistency | Check 390px and 1440px for consistent roles and labels | A viewport changes the meaning of a token or label |
| P3 | Numeral alignment | Comparable values align at actual size | A unit or number shifts the column |

Use [G01–G08](../references/verification-and-critique.md) to record gate status and limitations.

[WCAG 2.2](https://www.w3.org/TR/WCAG22/)
