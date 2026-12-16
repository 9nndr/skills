---
parent-skill: autoload-psr4
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/composer/autoload-psr4/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Composer PSR-4 Autoloading

## Directory or file case does not match the class name

A file or directory whose case differs from the class or namespace segment fails to autoload on case-sensitive filesystems.

**Why:** PSR-4 derives the path directly from the namespace, so `App\Http` must live in
`Http/`, not `http/`; it works on macOS but breaks on the Linux production host.

**Fix:** Rename files and directories to match the class and namespace segment casing exactly, then run `composer dump-autoload`.

## PSR-4 prefix missing its trailing separator

A PSR-4 key without a trailing namespace separator can shadow sibling namespaces or fail to match.

**Why:** Composer treats `"App"` and `"App\\"` differently; a missing separator makes the
prefix greedy and can hijack `Application` or resolve to the wrong directory.

**Fix:** Always end a PSR-4 namespace key with an escaped backslash, e.g. `"App\\"`, and re-dump the autoloader.

## Forgetting to dump the autoloader after a mapping change

Changing a namespace mapping without regenerating the autoloader leaves the old resolution in place.

**Why:** Composer's generated files still point at the previous directory, so the new class
is not found and the change appears to have no effect.

**Fix:** Run `composer dump-autoload` after any edit to the autoload configuration in composer.json.
