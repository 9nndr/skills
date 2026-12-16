---
parent-skill: pagination
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/api/pagination/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: API Pagination

## Treat a total count as optional and expensive

Do not compute an exact total count on every page request. Omit it, cache it, or
return an approximate/`has_more` flag; only run an exact COUNT when the client
explicitly needs the total.

**Why:** An exact COUNT over a large filtered set can cost as much as the page query
itself, so computing it on every request doubles the load for a number most
clients ignore.

## Return navigation links, not just raw offsets

Include ready-to-follow `next` (and `prev`/`first` where meaningful) links or the
next cursor in the response, so clients follow links rather than constructing page
URLs themselves.

**Why:** Server-provided links let the pagination strategy change (offset to cursor)
without breaking clients that just follow `next`.

## Page over a stable, unique, indexed sort key

Order pages by a stable, unique key (or a composite ending in the primary key)
that is indexed, and derive the cursor from it. Do not paginate over a
non-unique or mutable column alone.

**Why:** Ties on a non-unique sort column make row order ambiguous across pages, causing
skipped or repeated items; a unique, indexed key gives deterministic, fast paging.
