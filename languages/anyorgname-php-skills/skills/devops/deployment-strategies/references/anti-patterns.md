---
parent-skill: deployment-strategies
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/devops/deployment-strategies/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP Deployment Strategies

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| git pull into the live directory | Requests hit a half-updated tree during the transfer, and rollback means another slow, partial sync. | Deploy into a fresh release directory and flip an atomic `current` symlink once the copy is complete. |
| Routine deploys behind a maintenance page | Scheduled downtime for routine releases erodes availability and discourages frequent, low-risk deploys. | Adopt atomic releases with health-gated cutover so ordinary deploys need no maintenance window. |
| Rebuilding the artifact separately for each environment | Two builds can differ (dependency drift, build-host state), so production runs code that was never tested. | Build one immutable artifact per commit and promote that exact artifact through every environment. |
