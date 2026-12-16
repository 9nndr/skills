---
parent-skill: psr4-autoloading
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr4-autoloading/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PSR-4 Autoloading Standard

## Declare one autoloadable class per file

Put exactly one autoloadable class, interface, trait, or enum in each file, named to
match the file's basename.

**Why:** An autoloader can only include the file whose path matches the requested class, so a
second class in the same file is never autoloaded on its own.

## Own a vendor namespace to avoid collisions

Root every distributed package under a unique top-level vendor namespace (for example
`Acme\`) that you control.

**Why:** A unique vendor prefix guarantees your classes never collide with another package's
when both are installed, which is the interoperability goal of PSR-4.
