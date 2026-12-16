---
parent-skill: dependency-management
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/composer/dependency-management/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Composer Dependency Management

## Editing composer.json without updating the lock

Hand-editing a constraint in composer.json without running an update leaves the lock file out of sync.

**Why:** Composer warns that the lock is out of date and CI installs the old locked version,
so the constraint change appears to have no effect and confuses reviewers.

**Fix:** After changing a constraint, run `composer update vendor/package` to re-resolve just that package and refresh the lock.

## Running composer update during deployment

Running `composer update` on the deploy host re-resolves versions and can ship untested code to production.

**Why:** `update` ignores the tested lock file and pulls whatever the constraints now allow,
so a deploy can silently install a newer, unreviewed release.

**Fix:** Deploy with `composer install --no-dev` against the committed lock, and run `update` only in a reviewed pull request.

## Using a wildcard or unbounded constraint

A wildcard constraint like `"*"` or `">=1.0"` lets Composer pull a breaking major version without warning.

**Why:** An unbounded upper limit means the next `update` can install a major release with
removed APIs, breaking the application with no version bump on your side.

**Fix:** Pin the major with a caret (`^1.0`) so patch and minor releases flow in but breaking majors are blocked.
