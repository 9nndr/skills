# Capture product facts and design tokens

## Trigger

`/formforge init`

## Required Context Read

Inspect the stack, theme entry points, primitives, tests and existing records.
[product-context](../knowledge/product-context.md) · [design-system-memory](../knowledge/design-system-memory.md)

## Execution Steps

1. Trace one primary journey and inventory rendered colors, type, spacing and states.
2. Ask only for missing facts that change the product scope or workflow.
3. Write or merge PRODUCT.md and Stitch DESIGN.md in the project root. Match token names to code.

## Hard Guardrails

Preserve custom sections. Never infer business commitments from sample data.

## Output Format

List both paths, confirmed facts, token sources and unresolved questions.
