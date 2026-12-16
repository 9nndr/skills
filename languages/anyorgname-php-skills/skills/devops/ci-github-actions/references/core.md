---
parent-skill: ci-github-actions
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/devops/ci-github-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP CI with GitHub Actions

## Run the Pest suite and publish coverage

Run `./vendor/bin/pest` (with `--coverage` on one matrix cell only) and fail the
job on any failing test or a coverage drop below the threshold.

**Why:** Running coverage on every cell wastes minutes; gating on one cell keeps the
signal while a hard test failure blocks the merge everywhere.

## Run PHPStan as a required, non-continue-on-error step

Add a dedicated PHPStan step with a pinned level and no `continue-on-error`, so
static-analysis regressions block the merge.

**Why:** A gate that can be skipped is not a gate; failing the job on new PHPStan errors
keeps the baseline from silently rotting.

## Pin third-party actions to a version

Reference third-party actions by a pinned major tag (or a full commit SHA for
security-sensitive pipelines) rather than a floating branch.

**Why:** A floating `@master` reference lets an upstream change alter your pipeline's
behavior — or inject malicious steps — without any commit on your side.
