# Protect failure and edge states

## Trigger

`/formforge harden [target]`

## Required Context Read

Read API states, retry policy, form ownership and persisted data boundaries.
[accessibility-engineering](../references/accessibility-engineering.md) · [verification-cases](../knowledge/verification-cases.md)

## Execution Steps

1. Simulate loading, empty, partial, error, offline and late responses.
2. Preserve inputs on failure. Prevent repeated submission and restore focus after retries.
3. Test long unbroken strings, 390px layout, zoom, forced colors and reduced motion.

## Hard Guardrails

Never mask data loss with optimistic success. Expose actionable failure text.

## Output Format

Provide state, reproduction, recovery, focus destination and retest results.
