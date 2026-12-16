---
parent-skill: stack-detection
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/stack-detection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Audit — Stack Detection

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Taking the stack from the README instead of the code | Documentation lags the code, so a README-sourced profile audits a project that no longer exists. | Derive every fact from composer.lock, CI, Dockerfiles, and the source tree, using docs only as a cross-check. |
| Running composer install just to detect the stack | Installing mutates the working tree and can execute untrusted scripts; detection must stay read-only. | Read the committed composer.lock and config files directly; never install or execute code just to identify versions. |
| Skipping recon and scanning blind | Without a known stack, findings are attributed to the wrong framework and version, inflating false positives. | Always produce the stack-detected profile first, then let each domain scan consume it. |
