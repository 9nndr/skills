---
parent-skill: migrate-php74-to-php80
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/migrate-php74-to-php80/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Migrate PHP 7.4 to PHP 8.0

## Saner comparisons silently flip a branch

PHP 8.0 changed number-to-string comparison, so `0 == 'foo'` is now false; code that
relied on the old juggling can take a different branch with no error.

**Why:** There is no exception or warning — the value simply differs, so the regression hides
until a test or a user hits the changed path.

**Fix:** Grep for loose `==` against mixed types, make the intent explicit with `===` or a cast,
and lean on tests that exercise the equality on the PHP 8.0 runner.

## Warnings promoted to errors take down requests

PHP 8.0 promotes many former warnings and notices (undefined array keys, some type
mismatches) to `Error` or `TypeError`, which can abort a request that used to limp along.

**Why:** Code that quietly tolerated a warning on 7.4 now throws, so a page that rendered before
can start returning a fatal error after the bump.

**Fix:** Run the suite with `error_reporting(E_ALL)` on 8.0, fix the newly fatal notices, and add
null-safe access or explicit defaults where arrays or types were assumed.

## Parameter names become part of the public API

PHP 8.0 named arguments make every parameter name part of the callable's public
contract, so a later rename can break callers that pass arguments by name.

**Why:** What used to be a safe internal rename can now be a breaking change for any consumer
using named arguments against your function or method.

**Fix:** Settle on final parameter names during the migration and treat renames of public
parameters as semver-breaking from then on.

## Trusting Rector to fix behavior-sensitive breaks

Enabling broad Rector sets beyond `PHP_80` (dead-code, code-quality) during a migration
can rewrite logic Rector believes is equivalent but which subtly changes behavior.

**Why:** Mixing behavior-changing rules into a migration commit makes it impossible to tell a
syntax rewrite from a logic change during review.

**Fix:** Scope Rector to the `PHP_80` set during migration, keep quality refactors in separate
commits, and never run Rector over untested code.
