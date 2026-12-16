# ADR-0003: Decision Engine (two-level model)

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §6.7

## Context

After a skill is activated the agent still needs to pick the correct approach; prose "choose X or Y" is unreliable.

## Decision

Every Tier 2+ skill compiles a Decision Engine (Decision Tree + Priority Matrix + Decision Table) from atoms grouped by `engine-id` into `references/decision-engine.md`.

## Consequences

In-skill decisions become testable (eval decision scenarios) and consistent. Minimum sizes enforced (tree ≥4 nodes, matrix ≥3 rows, table ≥5 rows) via E016.
