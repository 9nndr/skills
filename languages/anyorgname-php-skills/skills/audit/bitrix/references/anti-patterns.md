---
parent-skill: bitrix
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/bitrix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Audit — Bitrix Smells

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Emitting findings without evidence | Reviewers cannot verify, action, or track a finding that points at nothing concrete. | Attach path:line evidence to every finding; if you cannot cite a location, drop it or lower its<br>confidence and mark it as needing manual confirmation. |
| Recommending a full D7 rewrite | Wholesale D7 migration carries unbounded risk, discards working behavior, and overrides the ROI ranking the audit produces. | Break migration into individual, evidence-backed findings, each scoped to one feature with an<br>honest effort estimate, and let ROI order which ones (if any) are worth doing first. |
| Rewriting legacy code during the audit | Mixing analysis with opportunistic rewrites blurs scope, produces unreviewed changes, and endangers working legacy behavior. | Keep the audit read-only; emit findings and legacy-safe remediation, then let a separate,<br>signed-off task perform any migration under the kernel-main-module skill. |
