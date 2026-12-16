# Measure accessibility, layout and performance

## Trigger

`/formforge audit [target]`

## Required Context Read

Identify affected routes, controls, themes, font loading and project checks.
[accessibility-engineering](../references/accessibility-engineering.md) · [verification-and-critique](../references/verification-and-critique.md)

## Execution Steps

1. Run `python3 scripts/validate.py --lint-ui skills/formforge/laboratory/` in this checkout. For another UI pass its HTML/CSS path.
2. Test WCAG 2.2 AA names, keyboard flow, focus, rendered contrast, zoom and reduced motion.
3. Measure overflow at 390px and 1440px, inspect network cost and trace layout shifts.

## Hard Guardrails

Separate scanner flags from reproduced defects. Record unavailable evidence. Edit only on a fix request.

## Output Format

Rank P0–P3 with file, state, measured result, expected bound and retest.
