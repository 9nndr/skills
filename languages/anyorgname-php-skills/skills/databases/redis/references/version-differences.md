---
parent-skill: redis
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/databases/redis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Redis for PHP

## Notes

- **LFU eviction and phpredis serializers** _(PHP >=7.4)_ — `allkeys-lfu`/`volatile-lfu` eviction policies are available from Redis 4.0, and
the phpredis igbinary serializer requires the igbinary extension; older Redis
supports only LRU/random/ttl policies.
- **phpredis and predis both support PHP 7.4+** _(PHP >=7.4)_ — phpredis 5.x and predis 1.1/2.x both run on PHP 7.4 and up; predis 2.x drops
PHP 7.2 support, so pin predis 1.1 only if you must stay on very old PHP.
