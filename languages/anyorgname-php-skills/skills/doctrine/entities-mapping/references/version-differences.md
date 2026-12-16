---
parent-skill: entities-mapping
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/entities-mapping/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Doctrine Entity Mapping

## Notes

- **Attributes are the only in-core annotation format on ORM 3** _(PHP >=8.1)_ — Doctrine ORM 3 ships attribute and XML mapping in core and drops the doc-block
annotation driver; on ORM 2 both attributes and annotations still work.
