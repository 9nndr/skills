---
parent-skill: eloquent-relationships
purpose: security
layer: 1
load-when: Agent handles I/O, auth, or untrusted input
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Security: Eloquent Relationships

## Scope relationship queries to the authorized owner

Load user-owned data through the owner relationship
(`$request->user()->posts()->findOrFail($id)`) rather than querying the model
globally, so one user cannot read or mutate another user's rows.

**Why:** Querying `Post::findOrFail($id)` without an ownership scope is an insecure
direct object reference; going through the relationship enforces the tenant
boundary at the query level.
