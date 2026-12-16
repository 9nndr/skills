# Run the eight release gates

## Trigger

`/formforge verify`

## Required Context Read

Read the diff, baseline behavior and test instructions. Locate the Formforge checkout.
[verification-and-critique](../references/verification-and-critique.md) · [verification-cases](../knowledge/verification-cases.md)

## Execution Steps

1. From its root run `python3 scripts/validate.py --check` and `python3 scripts/validate.py --lint-ui skills/formforge/laboratory/`.
2. Run target project checks too. Tab forward and back, activate, dismiss, check focus return and retry.
3. Repeat at 390px and 1440px with reduced motion. Check the static endpoint and forced colors.

## Hard Guardrails

Never count a missing checkout, browser or tool as passing. Keep verification read-only.

## Output Format

Emit a G01–G08 table with PASS, FAIL, UNVERIFIED or NOT_APPLICABLE, evidence and blockers.
