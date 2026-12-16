---
parent-skill: custom-rules
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHPStan Custom Rules

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Returning raw error strings from processNode | PHPStan 2.x rejects identifier-less custom errors, and even where accepted they<br>cannot be targeted by ignoreErrors identifiers or baselined cleanly. | Always build with RuleErrorBuilder and set a dotted `identifier()` such as<br>`myApp.noDirectEnvAccess`. |
| Doing I/O or caching state inside a rule | PHPStan runs analysis in parallel worker processes and may reuse or reorder node<br>visits, so per-instance state and side effects produce non-deterministic results. | Keep rules pure functions of (node, scope); when you need cross-node facts, use a<br>Collector, which PHPStan aggregates deterministically. |
| Shipping a rule with no RuleTestCase | An untested rule that false-positives blocks unrelated PRs and erodes trust in the<br>whole analysis gate, and node-type mistakes go unnoticed until CI breaks. | Add a RuleTestCase with a triggering fixture and a clean fixture before enabling the<br>rule project-wide. |
