---
parent-skill: service-container
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Symfony Service Container Basics

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Making services public to fetch them by id | Public services turn the container into a service locator, hide real<br>dependencies, and prevent the compiler from inlining and optimizing them. | Keep services private and inject them via constructors; reserve `public: true`<br>for the rare service an external framework boundary must resolve by id. |
| Hardcoding config as literal service arguments | Literal config is baked into the compiled container, cannot vary per environment,<br>and leaks secrets into version control. | Reference parameters and env vars — `%kernel.project_dir%`, `%env(DATABASE_URL)%`<br>— via a bind or argument, keeping values out of the definition. |
| Inventing short string ids for services | Non-FQCN ids break type-based autowiring, force consumers to hardcode magic<br>strings, and drift from the class they name. | Register services under their FQCN id (the glob default) and reference them by<br>the class name so autowiring resolves them by type. |
