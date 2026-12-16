---
parent-skill: ci-github-actions
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/devops/ci-github-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP CI with GitHub Actions

## Cache key not tied to the lockfile serves stale dependencies

A Composer cache key that omits the `composer.lock` hash keeps restoring old packages after a dependency bump.

**Why:** CI passes on stale vendored code, then production installs different versions — a silent drift.

**Fix:** Key the cache on `hashFiles('**/composer.lock')` so any dependency change
produces a fresh cache while unchanged runs stay fast.

## pull_request from a fork cannot read secrets

Jobs triggered by `pull_request` from a fork run without access to repository secrets, so secret-dependent steps fail.

**Why:** GitHub withholds secrets from fork PRs to stop malicious PRs from exfiltrating them — a safety feature, not a bug.

**Fix:** Keep secret-free checks on `pull_request`, and move steps needing secrets to a
gated `pull_request_target` or a post-merge workflow with explicit review.

## Tests fail in CI because an extension is missing

Forgetting to list required extensions in setup-php makes CI fail with a missing-driver error even though local tests pass.

**Why:** The runner ships a minimal PHP, so `intl`, `pdo_sqlite`, or `gd` are absent unless requested.

**Fix:** Declare every runtime and test extension in the `extensions` input of
setup-php, mirroring what the Docker image installs.
