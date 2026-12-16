---
parent-skill: autowiring
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/autowiring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Symfony Autowiring

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Turning off autowiring to silence an error | Disabling autowiring forces you to hand-wire every argument and hides the real<br>problem — usually a missing alias or an ambiguous type. | Keep autowiring on and fix the root cause: add the interface alias, a named bind,<br>or an `#[Autowire]` override for the specific argument. |
| Hand-writing full definitions autowiring could infer | A hand-written argument list duplicates the constructor signature and silently<br>drifts when the constructor changes, breaking at runtime. | Delete the explicit arguments and let autowiring resolve them; keep only the<br>entries for values the container cannot infer. |
| Autowiring via | Setter autowiring produces partially-constructed objects, makes dependencies<br>optional-looking, and hides them from the constructor contract. | Inject required dependencies through the constructor and reserve `#[Required]`<br>setters for the rare case of breaking a genuine circular dependency. |
