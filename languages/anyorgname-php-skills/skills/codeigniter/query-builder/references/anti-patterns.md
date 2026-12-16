---
parent-skill: query-builder
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/query-builder/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: CodeIgniter 4 Query Builder

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Manually escaping then binding again | Double escaping corrupts the value (extra quotes/backslashes) and signals a misunderstanding of the safe path. | Pass raw values to the builder once; let it escape, or use `escape()` only for hand-written SQL strings. |
| Interpolating input into db->query() | Interpolated input is executed as SQL, the classic injection vulnerability. | Use query bindings — `$db->query('... WHERE id = ?', [$id])` — or the builder's escaped `where()`. |
| Selecting all columns and filtering in PHP | Pulling every column and row wastes memory and bandwidth and pushes work the database should do into the app. | Project explicit columns, filter with `where()`, and page with `limit()`/`offset()`. |
