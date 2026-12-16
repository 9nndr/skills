---
parent-skill: stack-detection
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/stack-detection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Audit — Stack Detection

## Recording stack facts with no evidence pointer

Writing the profile as prose (uses PHP 8, probably Laravel 10) with no file or line
pointer behind each claim.

**Why:** Unsourced facts cannot be verified and quietly corrupt every finding built on them.

**Fix:** Attach a `path:line` evidence pointer to every field; drop any fact you cannot cite
rather than guessing it into the profile.

## Stopping at the first framework found

Detecting Laravel and moving on, missing a legacy Bitrix module or raw-PHP include
tree living in the same repository.

**Why:** The unaudited minority stack is usually where the oldest, riskiest code hides.

**Fix:** Scan for every framework marker (packages and directories) and record each stack
found before starting the domain scans.

## Trusting the composer.json range as the real version

Reading `"php": ">=7.4"` from composer.json and auditing as if the project runs
7.4, when the lock and CI actually run 8.2.

**Why:** Every version-specific finding is then wrong — flagging fixed issues or missing real ones.

**Fix:** Read the resolved version from composer.lock and the CI matrix; use the constraint
only as a fallback hint when no lock or CI exists.
