---
parent-skill: dependency-injection
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Symfony Dependency Injection

## Notes

- **Symfony 6.4 LTS autowiring attributes** _(PHP >=8.1)_ — Symfony 6.4 (LTS) ships the attribute-first DI surface — `#[Autowire]`,
`#[AutowireLocator]`, `#[AutowireIterator]`, `#[AsTaggedItem]`, and
`#[AsDecorator]` — so services can be configured without editing `services.yaml`.
- **Native lazy proxies from Symfony 7.1 / PHP 8.4** _(PHP >=8.1)_ — From Symfony 7.1 the container prefers PHP 8.4 native lazy objects for `lazy: true`
services, falling back to `symfony/var-exporter` ghost proxies on earlier PHP.
