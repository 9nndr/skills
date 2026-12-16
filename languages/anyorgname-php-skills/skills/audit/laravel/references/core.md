---
parent-skill: laravel
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/laravel/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Audit — Laravel Smells

## Judge config against the production environment

Assess queue, cache, session, and debug settings against the production config and
environment, not the local `.env.example`. A sync queue or `APP_DEBUG=true` matters only
when it ships to production, so confirm the deployed value before raising severity.

**Why:** Local dev defaults are harmless; the same values in production are the actual risk the finding measures.

## Confirm N+1 with the query log, not by eye

Confirm a suspected N+1 by observing the query count — Laravel Debugbar, Telescope, or
`DB::enableQueryLog()` — rather than assuming a loop over a relation is always N+1; some
relations are already eager-loaded upstream or resolved once.

**Why:** Not every relation access in a loop is N+1; measuring avoids false positives and sizes real impact by query volume.

## Cross-link remediation to implementation skills

In each finding's `remediation`, point to the implementation skill that performs the
fix — the queues skill for sync-in-prod, the eloquent-relationships skill for N+1, the
service-container skill for facade injection — so the reader knows exactly how to act.

**Why:** The audit finds and prioritises; linking to the how-to skill closes the loop from diagnosis to fix.
