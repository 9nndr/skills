# ADR-0007: Agent Behavior Strategy layer

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §6.8, §9.10

## Context

Framework knowledge tells the agent WHAT API to use; it does not constrain HOW the agent edits code (e.g. avoid rewriting whole modules).

## Decision

A distinct `ai-rules/strategy-*` track holds prescriptive Never/Prefer/Avoid/Escalate behavior rules (`behavior-strategy` atoms). Knowledge skills link to them via `constrains` graph edges.

## Consequences

Editing behavior is co-loaded with framework knowledge. Minimum 3 strategy skills seeded in Phase 1.
