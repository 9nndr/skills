---
parent-skill: env-config
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/devops/env-config/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: 12-Factor PHP Configuration

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Dumping the full environment in errors or logs | It writes every secret into logs and error pages, where it is broadly readable and hard to purge. | Log only non-sensitive keys, redact secret values, and disable verbose config dumps in production. |
| Hardcoding credentials in source | The secret is exposed to everyone with repo read access and cannot be rotated without a code change and redeploy. | Read the secret from an injected environment variable backed by a secrets manager, and keep the literal out of code. |
| Per-environment code branches or config files in the repo | The artifact is no longer environment-agnostic, so a build tested for staging can behave differently in production. | Drive all environment differences through env vars so one immutable build runs everywhere unchanged. |
