# Design the first successful action

## Trigger

`/formforge onboard [target]`

## Required Context Read

Identify the first useful result, required permissions and returning-user route.
[product-context](../knowledge/product-context.md) · [components-and-buttons](../references/components-and-buttons.md)

## Execution Steps

1. Write an empty state explaining the benefit and one concrete starting action.
2. Defer optional setup with progressive disclosure and preserve skip and resume paths.
3. Test first use, refusal, cancellation, restart and return with existing data.

## Hard Guardrails

Respect permission boundaries. Never populate real accounts with fabricated activity.

## Output Format

Show the first-run sequence, activation evidence and escape paths.
