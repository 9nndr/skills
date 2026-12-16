---
parent-skill: class-constants
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/php/class-constants/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Class Constants

## Notes

- **Constant visibility modifiers added in PHP 7.1** _(PHP >=7.1)_ — `public`, `protected`, and `private` modifiers on class constants are available from
PHP 7.1; earlier versions treat every constant as public.
- **Final class constants added in PHP 8.1** _(PHP >=8.1)_ — `final const` on class and interface constants is available from PHP 8.1, preventing
subclasses or child interfaces from redefining the value.
- **Typed class constants added in PHP 8.3** _(PHP >=8.3)_ — From PHP 8.3, class, interface, and enum constants can declare a type; overrides must
stay type-compatible with the parent declaration.
