---
parent-skill: psr4-autoloading
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr4-autoloading/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PSR-4 Autoloading Standard

## Case mismatch passes locally but fails in production

A directory or file whose case differs from the namespace or class resolves on macOS but not on Linux.

**Why:** Case-insensitive local filesystems hide the mismatch, so the class-not-found error
only appears on the case-sensitive production host.

**Fix:** Rename paths to match class and namespace casing exactly, and run tests on a case-sensitive filesystem in CI.

## Namespace declared does not match the mapped prefix

A file whose declared namespace does not begin with the mapped prefix will never be found by that mapping.

**Why:** The loader strips the prefix and looks in the base directory; if the file's namespace
diverges, the computed path points at a nonexistent location.

**Fix:** Ensure every class's declared namespace starts with its registered PSR-4 prefix and lives under the matching base directory.

## Treating underscores like PSR-0 directory separators

Under PSR-4 an underscore in a class name is a literal character, not a directory separator as in PSR-0.

**Why:** Migrating a PSR-0 library and expecting `Foo_Bar` to load from `Foo/Bar.php` breaks,
because PSR-4 resolves `Foo_Bar` to the file `Foo_Bar.php`.

**Fix:** Convert underscore-segmented class names to real namespaces when migrating from PSR-0 to PSR-4.
