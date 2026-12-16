---
parent-skill: rest-design
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/api/rest-design/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: REST API Design

## Returning 200 with an error in the body

Returning HTTP 200 while signaling failure only through a body field hides errors from clients and monitoring.

**Why:** Generic clients, retry logic, and dashboards key on the status code; a 200 makes a failure look like success and masks incidents.

**Fix:** Set the status code to the real outcome (4xx for client errors, 5xx for server faults) and put detail in the body.

## A GET endpoint that changes state

Performing a write inside a GET handler (for example `GET /orders/42/cancel`) breaks the safe-method contract.

**Why:** Prefetchers, crawlers, and caches issue GETs freely; a state-changing GET can be triggered accidentally and repeatedly.

**Fix:** Move the mutation to POST/PATCH/DELETE on the resource and keep GET strictly read-only.

## Collection endpoints that return every row

A `GET /orders` that returns the entire table with no default limit degrades as data grows and can exhaust memory.

**Why:** Without a bounded default page size, a large table produces huge responses that are slow to build, transfer, and parse.

**Fix:** Apply a sane default and maximum page size and return paginated results; see api/pagination for the page-model choices.
