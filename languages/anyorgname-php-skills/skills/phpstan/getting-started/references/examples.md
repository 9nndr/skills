---
parent-skill: getting-started
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/getting-started/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A first phpstan.neon versus a footgun config

_Setting up PHPStan on an existing app with a `src` directory and a Larastan-style
framework extension, aiming for a green first run that CI can enforce._

## GOOD

```neon version=8.3
# phpstan.neon.dist — committed, shared by the whole team
includes:
    - vendor/larastan/larastan/extension.neon
parameters:
    level: 5              # start modest, raise one step at a time
    paths:
        - src
        - tests
    ignoreErrors:
        - message: '#Call to an undefined method App\\Legacy\\Report::export\(\)#'
          path: src/Legacy/Report.php   # narrow, documented exception
```

## Edge Cases

### Bump memory for a large codebase in CI

_When: The analyser aborts with a memory-limit fatal on a big project_

```bash version=8.3
vendor/bin/phpstan analyse --memory-limit=1G
```

## BAD

```neon version=8.3
parameters:
    level: max            # cold max level on legacy code = thousands of errors
    paths:
        - .               # analyses vendor/ too — slow and unfixable
    ignoreErrors:
        - '#.*#'          # blanket ignore hides every real bug
```

## WHY

The good config starts at a modest `level`, analyses only owned source, pulls the
framework extension via `includes`, and documents one narrowly-scoped ignore. The
wrong config jumps to `max` on legacy code, points `paths` at the whole tree
(including `vendor`), and mutes everything with a catch-all ignore, so the tool
finds nothing useful and runs slowly.
