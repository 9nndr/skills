---
parent-skill: getting-started
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/getting-started/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHPStan Getting Started

## Reflection or class-not-found errors from missing autoload

PHPStan reports "class not found" or reflection errors when it cannot autoload
classes that are not covered by Composer's autoloader.

**Why:** PHPStan discovers types through Composer autoloading; scripts, generated code, or
non-PSR-4 files outside the autoloader are invisible to it.

**Fix:** Add the extra paths under `scanFiles`/`scanDirectories` in `phpstan.neon`, or make
the classes loadable via `composer dump-autoload`, so PHPStan can resolve them.

## Analysis dies with a memory-limit fatal

On large codebases the analyser can exhaust PHP's `memory_limit` and abort with a
fatal before finishing.

**Why:** PHPStan builds a rich type graph of the whole project in memory, which can exceed
the default CLI `memory_limit`.

**Fix:** Raise the limit for the run with `phpstan analyse --memory-limit=1G`, or set a
higher `memory_limit` in the CLI php.ini used by CI.

## Stale result cache hides or invents errors

After changing config, PHP version, or extensions, a stale result cache can report
errors that are already fixed or miss new ones.

**Why:** PHPStan caches analysis results in a temp directory to speed reruns, and config
changes are not always fully invalidated.

**Fix:** Run `phpstan clear-result-cache` (or delete the `tmpDir`) after changing the neon
config, PHP version, or included extensions, then re-analyse.
