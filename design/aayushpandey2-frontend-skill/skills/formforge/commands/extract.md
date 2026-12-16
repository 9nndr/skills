# Consolidate repeated UI into primitives

## Trigger

`/formforge extract [target]`

## Required Context Read

Find duplicated inline declarations, shared behaviors and all consuming components.
[design-system-memory](../knowledge/design-system-memory.md) · [project-decisions](../knowledge/project-decisions.md)

## Execution Steps

1. Group by semantic role and isolate genuine variants from coincidental similarity.
2. Move reusable values into :root or the project theme and extract the smallest shared primitive.
3. Migrate callers, compare states and update DESIGN.md with accepted roles, tokens and exceptions.

## Hard Guardrails

Preserve cascade, focus behavior, public props and project naming. Keep local exceptions local.

## Output Format

Map old callers to new tokens or primitives and list regression checks.
