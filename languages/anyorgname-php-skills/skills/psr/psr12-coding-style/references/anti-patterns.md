---
parent-skill: psr12-coding-style
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr12-coding-style/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PSR-12 Coding Style

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Scattering inline disable comments to silence the checker | Inline suppressions accumulate, hollowing out the standard until the checker no longer guarantees anything. | Fix the violation with the auto-fixer, or if a rule is genuinely wrong for the project, adjust the shared ruleset once with a rationale. |
| Heavily customizing the PSR-12 ruleset | A forked ruleset loses the interoperability and shared muscle memory that adopting the standard was meant to provide. | Adopt the standard PSR-12 ruleset as-is and add only narrowly scoped, documented exceptions when truly necessary. |
| Enforcing style by hand in code review | Hand-checking style wastes reviewer time, misses violations, and turns reviews into whitespace arguments. | Run an auto-fixer and a CI checker so style is enforced mechanically and reviews focus on logic. |
