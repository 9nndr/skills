# ADR-0010: Plugin API — extensibility without fork

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §31

## Context

First-party and third-party skill packs must extend the platform without forking the core.

## Decision

A Plugin API lets external packs plug into the same compiler, graph, and validators via a stable contract. (Design accepted now; implementation is Phase 2.)

## Consequences

Core schemas and tooling are designed to accept external atom/graph inputs. Phase 1 does not implement plugins.
