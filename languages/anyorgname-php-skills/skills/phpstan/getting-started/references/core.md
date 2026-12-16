---
parent-skill: getting-started
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/getting-started/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHPStan Getting Started

## Include framework extensions via phpstan-neon includes

Pull in framework and library type extensions through the `includes` key in
`phpstan.neon` (e.g. Larastan, phpstan-symfony) so magic and container returns are
understood.

**Why:** Without the matching extension, PHPStan flags legitimate framework magic (facades,
container `get()`, magic properties) as unknown, producing false positives.

## Scope ignoreErrors narrowly, prefer fixing the type

When you must silence an error, add a specific `ignoreErrors` entry scoped by
message regex and `path`, rather than lowering the level or ignoring broadly.

**Why:** A narrow ignore documents one known gap while keeping the rest of the file under
full analysis; a broad ignore or a lower level hides unrelated real bugs.
