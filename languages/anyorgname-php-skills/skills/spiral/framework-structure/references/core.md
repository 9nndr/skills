---
parent-skill: framework-structure
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/framework-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Spiral Framework Structure

## Follow the conventional app directory layout

Place code under the conventional tree — `app/src` for application code,
`app/config` for config files, and bootloaders under a dedicated namespace —
so autoloading and discovery work without extra wiring.

**Why:** Spiral's discovery and config loading assume the standard layout; deviating forces
manual path configuration and surprises other contributors.

## Declare dependencies so bootloaders boot in order

When a bootloader relies on another's bindings, list the dependency in its
`DEPENDENCIES` (or constructor) so Spiral boots them in the correct order.

**Why:** Bootloaders run in registration order unless dependencies are declared; an
undeclared prerequisite can boot too late and leave a binding missing.

## Read environment through config, not getenv at runtime

Read environment values in a bootloader or config factory and expose them as typed
config objects, rather than calling `getenv()` deep inside services at request time.

**Why:** Centralizing env reads at boot keeps configuration typed and testable and avoids
re-reading the environment on every request in a long-running worker.
