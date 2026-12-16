# ADR-0005: Skill Factory Platform

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §30

## Context

Maintaining hundreds of skills by hand across framework releases does not scale.

## Decision

The long-term product is a closed-loop factory (observe → plan → act → verify → ship → learn). Published skills are derived outputs. (Design accepted now; implementation is Phase 4.)

## Consequences

Repository layout and schemas are designed to support later automation. Phase 1 explicitly does NOT implement the factory.
