# ADR-0002: Skill Graph as canonical relation store

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §5.4

## Context

Activation selects a single skill; without explicit relations, agents treat skills as islands and miss prerequisites and alternatives.

## Decision

All inter-skill relations live as machine-readable edges in `graph/fragments/**` (authored) merged into `graph/relations.yaml` and exported to JSON. Frontmatter `requires`/`related`/`supersedes` is synced FROM the graph, never hand-edited.

## Consequences

Agents can traverse prerequisite chains and compare alternatives. `depends-on`/`extends` must remain a DAG (E018). Adds graph merge/validate/export tooling.
