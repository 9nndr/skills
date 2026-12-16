---
parent-skill: baseline
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/baseline/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHPStan Baseline

## Baseline generated but never included

You run `--generate-baseline`, commit `phpstan-baseline.neon`, but analysis still
reports all the old errors.

**Why:** Generating the file does not activate it; PHPStan only ignores baselined errors
when the file is pulled in via `includes`.

**Fix:** Add `includes: [phpstan-baseline.neon]` to `phpstan.neon` and rerun the analysis.

## Baseline entries drift when lines shift

Editing a baselined file shifts line numbers so a frozen error resurfaces or an
unrelated one gets swallowed, producing confusing CI diffs.

**Why:** Baseline entries include a per-file count and message; large line movements can
make the same error look new or make a new one match an old entry.

**Fix:** Regenerate the baseline after substantial edits to a legacy file, or fix that
file's baselined errors while you are in it so the entries disappear cleanly.

## Baseline file causes constant merge conflicts

A single large `phpstan-baseline.neon` conflicts on almost every branch because
many PRs regenerate overlapping regions of it.

**Why:** Storing thousands of entries in one file means concurrent changes touch adjacent
lines, guaranteeing frequent conflicts.

**Fix:** Discourage per-PR regeneration (only regenerate on level bumps), or split the
baseline per top-level directory via multiple included files to localize churn.
