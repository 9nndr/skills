---
parent-skill: refactoring
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/refactoring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Audit — Refactoring Smells

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Recommending a full rewrite | Rewrites discard working behavior, carry unbounded risk, and ignore the ROI ranking the audit exists to produce. | Break the work into individual findings, each with local evidence and a bounded remediation,<br>and let the ROI order drive an incremental sequence. |
| Emitting findings without file evidence | Reviewers cannot verify, action, or track a finding that points at nothing concrete. | Attach path:line evidence to every finding; if you cannot cite a location, drop the<br>finding or lower its confidence and mark it as needing manual confirmation. |
| Refactoring code during the audit | Mixing analysis with edits blurs scope, produces unreviewed changes, and hides which smells were actually present. | Keep the audit strictly read-only; emit findings and remediation guidance, and let a<br>separate, scoped task apply the top-ranked fixes under the appropriate strategy skill. |
