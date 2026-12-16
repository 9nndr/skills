---
parent-skill: mysql-indexing
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/databases/mysql-indexing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: MySQL Indexing

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Hard-coding FORCE INDEX to paper over a bad plan | The optimizer usually chooses well once statistics are fresh; a forced hint hides the real cause and breaks later. | Refresh statistics with `ANALYZE TABLE`, fix the index design or the predicate,<br>and reserve `FORCE INDEX` for a proven, documented optimizer mis-estimate. |
| Adding an index to every column | Over-indexing trades write throughput and disk for indexes the query planner never chooses. | Index only columns that appear in real WHERE, JOIN, and ORDER BY clauses, and<br>prefer composite indexes that serve several queries over many single-column ones. |
| SELECT * defeats covering indexes | A covering index only helps when the selected columns all live in the index; `*` guarantees they do not. | Select the explicit column list the code uses so a covering index can answer<br>the query, and let EXPLAIN confirm `Using index`. |
