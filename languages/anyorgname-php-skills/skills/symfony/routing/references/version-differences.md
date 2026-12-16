---
parent-skill: routing
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Symfony Routing

## Notes

- **Attribute routing baseline on Symfony 6.4 LTS** _(PHP >=8.1)_ — Symfony 6.4 (LTS) treats `#[Route]` attributes as the default route source, with
class-level prefixes, `requirements`, `methods`, and `name` all expressible in the
attribute — no annotations package required.
- **Route aliases and deprecation from Symfony 7.1** _(PHP >=8.1)_ — From Symfony 7.1 you can declare an `alias` for a route and mark it deprecated, so a
renamed route keeps working under its old name while callers migrate.
