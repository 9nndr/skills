# ADR-0014: Skill Contracts (typed I/O)

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §5.6

## Context

The Skill Graph answers "which skills relate?" and Solution Recipes answer "which
bundles do humans curate?" Neither answers "what does a skill consume and
produce?" — needed for the planner (§35) to compose skills by matching output
slots to input slots.

## Decision

Each stable Tier 2+ skill declares a contract fragment in
`contracts/fragments/{pack}/{skill}.yaml` with typed Inputs/Outputs (+ pre/post
conditions, side effects, cost, confidence). `contracts/merged.yaml` and
`contracts/index.json` are generated; the compiler syncs a `metadata.contract`
summary + `## Skill contract` footer into SKILL.md. `contract.schema.json` is
constitutional. In Phase 2 this is the data layer only — the automatic
composition planner (§5.6.4) is Phase 3.

## Consequences

CLI: `php-skills contracts merge|index|validate` (E053–E056). Missing fragments on
stable T2+ skills are a warning in Phase 2, an error once the planner ships.
