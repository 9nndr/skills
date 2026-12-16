# ADR-0006: Solution Recipes vs in-skill recipes

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §5.5

## Context

Users need both full-stack skill bundles and step-by-step procedures within a single skill; conflating them confuses scope.

## Decision

Solution Recipes (`recipes/`) are skill BUNDLES with load order; in-skill procedural recipes are `recipe-step` atoms compiled to `references/recipes.md`. (Recipes pack is Phase 2.)

## Consequences

Clear separation of composition (recipes) from procedure (in-skill). Phase 1 ships in-skill recipes only.
