---
parent-skill: repository-pattern
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/repository-pattern/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Repository Pattern

## A god repository with dozens of finders

Letting one repository accumulate every query the app ever needs produces a bloated interface
that mixes unrelated concerns.

**Why:** A sprawling repository becomes a dumping ground, hard to implement fully for tests and coupling
callers to methods they never use.

**Fix:** Keep the repository scoped to its aggregate's core lifecycle, and move complex read-side
queries into dedicated read models or query services.

## Returning a query builder from the repository

Exposing a method that returns the ORM query builder lets callers append arbitrary clauses,
dragging query construction back out of the repository.

**Why:** Once callers build queries themselves, persistence logic scatters across the app and the
repository no longer isolates the data store.

**Fix:** Return finished domain objects or collections from named methods, and keep all query building
inside the repository implementation.

## N+1 queries hidden behind the interface

A repository that lazily loads each related aggregate on access can fire one query per item,
turning a list load into an N+1 storm the caller cannot see.

**Why:** The interface hides how many queries run, so a loop over results silently multiplies database
round trips and degrades under load.

**Fix:** Add a method that eager-loads the needed relations in one query, and measure query counts in
a test so regressions surface.
