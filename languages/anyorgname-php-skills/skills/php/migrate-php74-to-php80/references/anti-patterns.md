---
parent-skill: migrate-php74-to-php80
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/migrate-php74-to-php80/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Migrate PHP 7.4 to PHP 8.0

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Big-bang migration on a long-lived branch | The branch rots against ongoing main development, the final merge is huge and unreviewable,<br>and any regression is nearly impossible to bisect. | Land forward-compatible fixes as small merges to main and make the runtime flip the last,<br>smallest commit. |
| Mixing feature refactors into the migration commits | Blending unrelated changes makes review and rollback impossible to reason about, so a<br>migration regression cannot be separated from a feature bug. | Keep migration commits mechanical and reversible; do feature work and large refactors in<br>separate, independently reviewed changes. |
| Silencing new PHP 8.0 errors instead of fixing them | Suppression hides real bugs the stricter runtime just exposed, deferring failures to<br>production where they are far more expensive. | Fix each promoted notice at its source — guard undefined keys, correct types — and keep<br>`error_reporting(E_ALL)` on in CI. |
