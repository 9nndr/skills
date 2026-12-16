# Build a contrast-tested semantic palette

## Trigger

`/formforge colorize [target]`

## Required Context Read

Sample the actual layers behind text, states and controls in each theme.
[color-and-surfaces](../references/color-and-surfaces.md) · [accessibility-engineering](../references/accessibility-engineering.md)

## Execution Steps

1. Map existing hues to background, foreground, accent, focus and status roles.
2. Use a solid fallback before `oklch(from var(--bg) calc(l + 0.08) c h)`. Gate wide gamut with `@media (color-gamut: p3)`.
3. Measure composited pairs against AA thresholds of 4.5:1 for regular text and 3:1 for large text and essential UI.

## Hard Guardrails

Add non-color status cues. Keep a usable sRGB fallback and test forced colors.

## Output Format

Show token changes, tested pairs, measured ratios and failing states.
