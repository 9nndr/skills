---
parent-skill: baseline
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/baseline/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHPStan Baseline

## Re-baseline once per level bump, not per commit

When raising the analysis level, regenerate the baseline once to absorb the new
level's pre-existing errors, then hold it steady until the next planned bump.

**Why:** Baselining at each level increment isolates newly-strict findings so higher-level
errors on new code still fail CI between bumps.

## Report unmatched baseline entries so it self-cleans

Keep `parameters.reportUnmatchedIgnoredErrors: true` (the default) so PHPStan flags
baseline entries that no longer match, prompting you to regenerate and drop them.

**Why:** Stale baseline lines that match nothing hide the fact that an error was fixed and
let the file bloat; surfacing them keeps the ledger honest.

## Shrink the baseline as you touch files

Treat the baseline as debt to pay down: fix baselined errors in files you already
touch, then regenerate so removed errors drop out and the file only shrinks.

**Why:** Opportunistic cleanup while you are already in a file keeps the baseline trending
toward zero without a dedicated cleanup project.
