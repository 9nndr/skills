---
parent-skill: scripts
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/composer/scripts/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Composer Scripts

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Duplicating the same command across scripts | The duplicated flags drift apart over time, so different entry points run subtly different checks. | Define the command once and reference it from aggregate scripts with an `@` prefix. |
| Cramming logic into an inline php -r string | Inline code is unreadable, untestable, and breaks across shells due to quoting differences. | Move the logic into a class method and reference it as a static-method callable from the script. |
| Hardcoding secrets into a script command | composer.json is committed to version control, so any secret in a script is leaked to everyone with repo access. | Read secrets from environment variables inside the script and inject them through the CI secret store. |
