---
parent-skill: autoload-psr4
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/composer/autoload-psr4/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Composer PSR-4 Autoloading

## Regenerate the autoloader after mapping changes

After editing any autoload block, run `composer dump-autoload` to regenerate the
loader; PSR-4 code picks up new classes automatically, but changed mappings do not.

**Why:** Composer caches the resolved autoload configuration in generated files, so a mapping
change is not applied until the autoloader is dumped again.

## Build an optimized classmap for production

For production, run `composer dump-autoload --optimize --classmap-authoritative` to
convert PSR-4 lookups into a static classmap and skip filesystem probing.

**Why:** An authoritative classmap resolves every class from an in-memory map, removing the
per-class `file_exists` checks that PSR-4 performs and cutting autoload overhead.
