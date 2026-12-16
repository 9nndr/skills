---
parent-skill: strategy-framework-conventions
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-framework-conventions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Follow Framework Conventions

## Instantiating services by hand instead of resolving them

Constructing framework services with new instead of resolving them from the
container loses lifecycle management and test substitution.

**Why:** Hand-built instances miss the container's configuration, shared-instance rules,
and mock binding, so they behave differently from injected ones.

**Fix:** Type-hint the dependency and let the container inject it, or resolve it through
the container's make or get accessor.

## Placing files outside the conventional path

Saving a controller or migration outside its conventional directory hides it
from the framework's autoloading and discovery.

**Why:** Discovery, autoloading, and CLI tooling scan the standard paths, so a
misplaced file needs manual registration and is easy for the next reader to miss.

**Fix:** Move the file into the directory the framework expects and match the naming and
namespace of its neighbors.

## Reading env vars directly instead of the config layer

Calling getenv or reading files directly in business code bypasses the
framework's config layer and its caching.

**Why:** Direct environment access breaks config caching and scatters environment
coupling, so the value differs between cached and uncached runs.

**Fix:** Register the setting in the framework's config files and read it through the
config accessor, keeping direct env access to the config layer only.
