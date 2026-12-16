---
parent-skill: connection-pooling
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/databases/connection-pooling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Database Connection Pooling

## Recipe: Fpm Persistent

1. Read the database `max_connections`, subtract headroom for admin/replicas, then
divide by the number of app hosts to get a per-host worker budget.
   - Verify: sum of `pm.max_children` across hosts plus headroom is below `max_connections`.
2. Set `PDO::ATTR_PERSISTENT => true` on the DSN and set `pm.max_children` to the
per-host budget from step 1 so workers reuse sockets without exceeding the limit.
   - Verify: New requests reuse existing connections and `Threads_connected` stays flat under load.
3. Keep idle timeout under the server `wait_timeout`, wrap the first query in a
reconnect-once retry for "gone away", and alert on `Threads_connected` nearing
`max_connections`.
   - Verify: A killed backend connection recovers on the next request and the connection-count alert fires before saturation.
