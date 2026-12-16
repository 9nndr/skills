# Assign type roles and responsive scales

## Trigger

`/formforge typeset [target]`

## Required Context Read

Inspect loaded faces, allowed licenses, languages and the longest labels.
[fonts-and-type-systems](../references/fonts-and-type-systems.md) · [layout-and-css](../references/layout-and-css.md)

## Execution Steps

1. Use the 10-taste library to match display, body and numeric roles. Keep pinned families.
2. Set a fluid scale such as `font-size: clamp(2rem, 1rem + 4vi, 5rem)` and apply `font-variant-numeric: tabular-nums` to comparisons.
3. Proof curly quotes and ellipses (…) in prose. Test fallback loading, long words and 200% zoom.

## Hard Guardrails

Leave code and submitted strings literal. Request only supported axes and permitted weights.

## Output Format

Report the pairing, license, stack, scale and reflow evidence.
