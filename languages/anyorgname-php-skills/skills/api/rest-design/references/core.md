---
parent-skill: rest-design
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/api/rest-design/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: REST API Design

## Return errors in one consistent machine-readable shape

Return errors with a consistent JSON structure — ideally RFC 9457 problem details
(`type`, `title`, `status`, `detail`) — so every endpoint reports failures the
same way and clients can handle them uniformly.

**Why:** Ad-hoc, per-endpoint error shapes force clients to special-case each route and
make error handling brittle and untestable.

## Make non-idempotent POSTs retry-safe with an idempotency key

For POST operations with real side effects (payments, order creation), accept an
`Idempotency-Key` header, store the first result keyed by it, and return that same
result on any retry with the same key.

**Why:** Networks retry after timeouts even when the first request succeeded; without a
key, the retry creates a duplicate charge or order.

## Return status codes that match the outcome

Return 200 for a successful read or update, 201 with a Location header on create,
204 for a body-less success, 400/422 for invalid input, 401/403 for auth failures,
404 for a missing resource, and 409 for a conflict. Reserve 5xx for server faults.

**Why:** A wrong code (200 on error, 500 on bad input) misleads clients and monitoring and
hides real failures behind apparent success.
