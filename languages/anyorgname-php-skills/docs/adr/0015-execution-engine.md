# ADR-0015: Execution Engine

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §35

## Context

The Skill Graph, Decision Engine, and Resolver answer *what to know* and *what is
allowed*. Without an execution loop php-skills stays a knowledge base — agents
improvise. To become an agent framework, goals must become verified outcomes.

## Decision

Ship `@php-skills/executor` (consumer runtime, distinct from the Factory
Orchestrator §30): Goal/Recipe → plan (recipe template or contract backchain
§5.6.4) → dependency topo + `constrains` load → parallel scheduler (antichains) →
step runner → validator gate (`resolver-check`, `recipe-checklist`, …) →
retry/rollback/self-heal → finish. Plans are DAGs validated against
`execution/schemas/plan.schema.json`; run state persists under `.php-skills/run/`.
Validator rules **E048–E052**, **X001–X002**. Plan/step/run-state schemas and the
executor engine are constitutional.

## Consequences

CLI: `run plan|start|status|check|rollback`, `run eval`. In this repo the runner
executes deterministically (no live LLM/repo) for eval; real IDE execution uses
the same plan. Checkpoint/rollback use git; self-heal playbooks live in
`execution/hooks/self-heal/`. (Numbered 0015; the spec's provisional "ADR-0014
Execution Engine" label collided with Skill Contracts, which took 0014 here.)
