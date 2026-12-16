---
parent-skill: controller
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Symfony Controllers

## Notes

- **Request-mapping attributes since Symfony 6.3** _(PHP >=8.1)_ — `#[MapRequestPayload]`, `#[MapQueryString]`, and `#[MapQueryParameter]` were
introduced in Symfony 6.3 and are available on the 6.4 LTS baseline and 7.x. On
earlier versions, deserialize and validate the request manually in the action.
