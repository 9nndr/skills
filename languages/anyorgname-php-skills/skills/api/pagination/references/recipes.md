---
parent-skill: pagination
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/api/pagination/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: API Pagination

## Recipe: Cursor Paginate

1. Choose a stable, unique, indexed sort key (for example `id` or
`created_at, id`), read the requested page size, and clamp it to the server
maximum.
   - Verify: The chosen key is indexed and unique, and an oversized page-size request is capped.
2. Decode the incoming cursor to the last seen key value and query
`WHERE (sort_key) > :cursor ORDER BY sort_key LIMIT :size + 1`, fetching one extra
row to detect whether more pages exist.
   - Verify: The query seeks by the indexed key and the extra row correctly indicates has_more.
3. Return the page items plus a consistent meta block — the next cursor (encoded
from the last item), a `has_more` flag, and a ready-to-follow `next` link.
   - Verify: Following the returned next link fetches the subsequent page with no gaps or duplicates.
