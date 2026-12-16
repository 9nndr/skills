---
parent-skill: named-arguments
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/named-arguments/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP Named Arguments

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Bare boolean flags at the call site | The reader cannot tell what each flag means, and any transposition is a silent behavior change. | Name each flag (`->export($data, pretty: true, includeHeaders: false, gzip: true)`). |
| Padding a call with nulls to reach an optional | The null padding is noise, hides which argument you actually care about, and can override a non-null default. | Pass only the parameter you want, by name, and let the rest keep their defaults. |
| Untyped options array where named args fit | An options array loses type checking, IDE completion, and static analysis; typos in<br>keys fail silently instead of at the call. | Declare real typed parameters with defaults and let callers use named arguments. |
