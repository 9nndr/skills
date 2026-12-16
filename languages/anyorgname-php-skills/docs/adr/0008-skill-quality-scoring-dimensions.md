# ADR-0008: Skill Quality scoring dimensions

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §14.1

## Context

Publication quality must be objective, not subjective prose.

## Decision

Every skill receives a computed Skill Quality score across ten weighted dimensions (Coverage, Depth, Examples, Recipes, Decision Trees, Anti-patterns, Versioning, Testing, Performance, Security) summing to 100. Scores are generated, stored in `quality/scores/`, and gate publication (stable ≥85, golden ≥95).

## Consequences

CI can gate on quality; agents read `metadata.quality`. Requires a deterministic scorer.
