---
name: dependency-management
description: >-
  Declare, constrain, and update PHP dependencies with Composer — require vs require-dev, semantic
  version constraints, install vs update, and the lock file. Use when the user wants to add, remove,
  or upgrade a third-party PHP package in a project managed by Composer; the user needs to pick or
  tighten a version constraint (caret, tilde, or exact) for a dependency; the user needs a
  reproducible, locked dependency set for CI or production deployment. Keywords: composer,
  dependencies, version-constraints, lock-file, semver.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: composer
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  tags:
    - composer
    - dependencies
    - version-constraints
    - lock-file
    - semver
    - runtime
    - plugin
    - vendor
    - patching
    - require-dev
    - update
    - deploy
  related:
    - composer/autoload-psr4
    - composer/scripts
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/composer/dependency-management/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Composer Dependency Management

## When to use

- The user wants to add, remove, or upgrade a third-party PHP package in a project managed by Composer.
- The user needs to pick or tighten a version constraint (caret, tilde, or exact) for a dependency.
- The user needs a reproducible, locked dependency set for CI or production deployment.

## When NOT to use

- Do not use Composer to load optional feature modules or plugins that must be enabled or disabled at runtime.
- Do not use this skill to patch or hand-edit files under vendor/; that directory is regenerated on every install.

## Core guidance

- **Prefer caret constraints for semver libraries** — Use a caret constraint (`^2.3`) for libraries that follow semantic versioning so
Composer accepts compatible minor and patch releases but never a breaking major.
- **Commit the lock file for applications** — Commit `composer.lock` for applications so every developer and every environment
installs identical versions; do not commit it for a reusable library you publish.
- **Use install to reproduce, update to change versions** — Run `composer install` to reproduce the exact versions in `composer.lock`, and run
`composer update` only when you intend to resolve new versions and rewrite the lock.
- **Split runtime and development dependencies** — Put packages the application needs at runtime under `require`, and tools only
used while developing or testing (PHPUnit, PHPStan, fixtures) under `require-dev`.

## Quick recipe

1. Run `composer require vendor/package:^2.3` to add the package and record a caret
constraint in composer.json. (verify: `composer.json` lists `vendor/package` under `require` with a caret constraint)
2. Commit both composer.json and the regenerated composer.lock so the exact resolved
versions are shared with the team. (verify: `git status` shows both composer.json and composer.lock staged together)
3. In CI and on deploy, run `composer install --no-dev` so the exact locked versions
are restored without dev tooling. (verify: The CI install resolves the same versions as the committed lock and exits 0)

## Best practices

- Run `composer audit` in CI to fail the build when a required package has a known
security advisory, and keep constraints loose enough to absorb patch releases
- Declare the PHP version and required extensions in `require` (for example
`"php": ">=8.1"` and `"ext-json": "*"`) instead of relying on the developer's
local environment

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Committing the vendor directory to version control | It bloats history, causes merge conflicts, and hides the lock file as the real source of truth for dependency versions. | Gitignore `vendor/`, commit `composer.lock`, and rebuild vendor with `composer install` in CI and on deploy. |
| Putting development tooling in require | They ship to production, enlarging the deployed artifact and its attack surface, and they slow the production install. | Move all development-only tools to `require-dev` and deploy with `composer install --no-dev`. |
| Pinning every constraint to an exact version | Exact pins block patch-level security fixes and force a manual constraint edit for<br>every update; the lock file already gives reproducibility without freezing the<br>constraint. | Use caret constraints in composer.json and rely on committed composer.lock for reproducible installs. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Editing composer.json without updating the lock** — Hand-editing a constraint in composer.json without running an update leaves the lock file out of sync. Fix: After changing a constraint, run `composer update vendor/package` to re-resolve just that package and refresh the lock.
2. **Running composer update during deployment** — Running `composer update` on the deploy host re-resolves versions and can ship untested code to production. Fix: Deploy with `composer install --no-dev` against the committed lock, and run `update` only in a reviewed pull request.
3. **Using a wildcard or unbounded constraint** — A wildcard constraint like `"*"` or `">=1.0"` lets Composer pull a breaking major version without warning. Fix: Pin the major with a caret (`^1.0`) so patch and minor releases flow in but breaking majors are blocked.

## Version notes

- **Composer 2 tightens platform checks** (PHP >=7.4) — Composer 2 enforces platform requirements more strictly and resolves dependencies
faster than Composer 1; some Composer 1 plugins are incompatible.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/composer/dependency-management.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [composer/autoload-psr4](../../composer/autoload-psr4/SKILL.md), [composer/scripts](../../composer/scripts/SKILL.md)  

<!-- graph-fragment: graph/fragments/composer/dependency-management.yaml -->
