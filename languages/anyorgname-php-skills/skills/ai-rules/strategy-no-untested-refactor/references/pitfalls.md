---
parent-skill: strategy-no-untested-refactor
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-no-untested-refactor/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — No Untested Refactor

## Refactoring blind with no way to detect drift

Restructuring untested code with no tests means a behavior change goes completely
undetected until it reaches users.

**Why:** There is no oracle to compare against, so a silent regression looks exactly like
a successful refactor.

**Fix:** Add characterization tests first, then refactor against that safety net.

## Skipping the baseline test run

Refactoring without first running the suite green means you cannot tell whether a
later failure came from the refactor or was already broken.

**Why:** A pre-existing failure gets blamed on the refactor, or a real regression hides
among noise.

**Fix:** Establish a green baseline first, then compare the post-refactor run against it.

## Characterization tests encode desired behavior

Writing the "should-be" behavior into characterization tests instead of the
actual current behavior defeats their purpose.

**Why:** If a test asserts behavior the code never had, it passes or fails for the wrong
reason and cannot detect a real regression.

**Fix:** Assert exactly what the code does today, quirks included; fix the behavior later
as a separate, intentional change.
