---
parent-skill: pagination
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/api/pagination/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: API Pagination

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Running an exact total COUNT on every page | The COUNT over a large filtered set can cost as much as the page query, doubling load for a number most clients never use. | Omit the total, cache it, or return a has_more flag; compute an exact count only when the client explicitly asks. |
| A different pagination envelope per endpoint | Clients must special-case every route, and shared pagination helpers become impossible to reuse. | Standardize one envelope (data plus a consistent meta/links block) and apply it across all paginated endpoints. |
| Calling an offset page number a cursor | It inherits every offset weakness (drift, deep-page cost) while implying keyset guarantees the client does not actually get. | Base a real cursor on the last row's stable sort-key value so paging seeks by index, not by counting rows. |
