# ADR-0012: Skill Deprecation Policy

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §33

## Context

Skills for retired technologies (Laravel Mix, legacy APIs) must be wound down
without silent deletion — agents need a clear "use the replacement" signal and a
migration path, and consumers need stability.

## Decision

Retirement is a sub-pipeline of `metadata.maturity` (§7.5). Three fields:
`maturity` (trust), `status` (publication gate), `lifecycle` (retirement
visibility: `active → deprecated → soft-deprecated → hidden → archived → removed`).
A skill entering `maturity: deprecated` MUST have an inbound `supersedes` graph
edge (unless `migrate-*` or `audit/*`) — validator **E033**. The compiler syncs a
`metadata.deprecation` block (since / remove-after / reason / superseded-by, the
last derived from the graph) and renders a `⚠ Deprecated` banner into SKILL.md.
`status: deprecated` is removed from the schema — use `maturity`.

## Consequences

Minimum dwell times govern stage advance (E036 warn / E039 error on `removed`
skip). Retired snapshots live in `archive/` with a redirect index. Full dwell
automation and archival tooling land later; Phase 3 ships the compiler/validator
mechanics and the `laravel/mix → laravel/vite` worked example.
