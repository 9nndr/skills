---
parent-skill: laravel
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/laravel/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Audit — Laravel Smells

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Auto-fixing smells during the audit | Mixing analysis with edits blurs scope, produces unreviewed changes, and hides which smells were present. | Keep the audit read-only; emit findings and remediation, then let scoped fix tasks under<br>the relevant Laravel skills apply the top-ranked changes. |
| Emitting findings without evidence | Reviewers cannot verify, action, or track a finding that points at nothing concrete. | Attach path:line evidence to every finding; if you cannot cite a location, drop it or<br>lower its confidence and mark it as needing manual confirmation. |
| Reprinting the secret in the finding | The audit output is itself shared and stored, so echoing live secrets widens the exposure it is meant to close. | Cite only the file:line and the secret's name (e.g. `DB_PASSWORD at .env:14`); redact the<br>value and recommend rotation. |
