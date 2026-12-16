# Add motion with a stable resting frame

## Trigger

`/formforge animate [target]`

## Required Context Read

Identify the trigger, endpoint, interruption path and affected controls.
[motion-and-interactions](../references/motion-and-interactions.md) · [animated assets](../assets/INDEX.md)

## Execution Steps

1. Build the settled frame first. Gate motion with `prefers-reduced-motion: no-preference`.
2. Prefer transform and opacity. Try `linear(0, .85 45%, 1.04 75%, 1)` for a press and feature-test view-timeline reveals.
3. Test reversal, keyboard parity, scroll restoration and reduced motion. Trace paint and compositing.

## Hard Guardrails

Keep text available if timelines fail. Supply pause or stop for persistent nonessential loops.

## Output Format

Report trigger, duration, curve, resting state and performance evidence.
