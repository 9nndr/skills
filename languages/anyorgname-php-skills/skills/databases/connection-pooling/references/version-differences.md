---
parent-skill: connection-pooling
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/databases/connection-pooling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Database Connection Pooling

## Notes

- **PDO persistent connections work from PHP 7.4 onward** _(PHP >=7.4)_ — `PDO::ATTR_PERSISTENT` and the mysqli `p:` DSN prefix are available on PHP 7.4
and all later versions; there is no in-language connection pool, so external
poolers or worker runtimes remain the way to get true pooling.
