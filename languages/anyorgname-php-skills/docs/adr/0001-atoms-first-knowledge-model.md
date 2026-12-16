# ADR-0001: Atoms-first knowledge model

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §9.0, §9.3, §9.5

## Context

Skills authored as large hand-written Markdown documents drift, duplicate guidance, and cannot be partially regenerated when upstream changes.

## Decision

The canonical knowledge store is structured Knowledge Atoms (one YAML file per atom under `knowledge/atoms/`). `SKILL.md` and `references/` are compiled, derived artifacts and MUST NOT be hand-edited.

## Consequences

Enables partial updates, cross-skill reuse, deterministic compilation, and safe L3 regeneration. Requires a compiler and a validator (E013 drift gate).
