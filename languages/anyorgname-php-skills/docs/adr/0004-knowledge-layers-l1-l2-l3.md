# ADR-0004: Knowledge Layers L1/L2/L3

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §10

## Context

Some knowledge is timeless (decision rules), some semi-static (best practices), some volatile (per-release APIs). Treating all the same makes maintenance unscalable.

## Decision

Every atom declares a `layer` (1 immutable, 2 semi-static, 3 volatile). Only L3 may be auto-regenerated; L1 is never auto-regenerated and L2 requires human review.

## Consequences

Release-driven regeneration touches only L3, protecting curated decision rules. Enforced by E012 (Phase 4 factory) and layer policy in tooling.
