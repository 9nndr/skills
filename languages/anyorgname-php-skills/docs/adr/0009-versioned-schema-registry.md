# ADR-0009: Versioned schema registry

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §9.2.5

## Context

Data schemas (atom, graph, skill, eval) will evolve; without explicit versions, migrations become archaeology.

## Decision

Every constitutional data surface carries an integer schema version. `knowledge/schemas/versions.yaml` is the single source of truth for `current` and `supported` versions; tooling reads it (E027 on mismatch). Bumping a version is a constitutional change (RFC → ADR).

## Consequences

Safe, auditable schema evolution with migration windows. Bootstrap: atomVersion 3, graphVersion 1, skillVersion 2, evalVersion 1.
