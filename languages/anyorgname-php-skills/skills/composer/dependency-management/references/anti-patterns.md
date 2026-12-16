---
parent-skill: dependency-management
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/composer/dependency-management/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Composer Dependency Management

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Committing the vendor directory to version control | It bloats history, causes merge conflicts, and hides the lock file as the real source of truth for dependency versions. | Gitignore `vendor/`, commit `composer.lock`, and rebuild vendor with `composer install` in CI and on deploy. |
| Putting development tooling in require | They ship to production, enlarging the deployed artifact and its attack surface, and they slow the production install. | Move all development-only tools to `require-dev` and deploy with `composer install --no-dev`. |
| Pinning every constraint to an exact version | Exact pins block patch-level security fixes and force a manual constraint edit for<br>every update; the lock file already gives reproducibility without freezing the<br>constraint. | Use caret constraints in composer.json and rely on committed composer.lock for reproducible installs. |
