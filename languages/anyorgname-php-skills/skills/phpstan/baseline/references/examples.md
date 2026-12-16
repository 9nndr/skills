---
parent-skill: baseline
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/baseline/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A shrinking baseline versus a regenerate-on-red habit

_A legacy app turns PHPStan on at level 6. The good path freezes existing errors and
enforces new code; the wrong path regenerates the baseline whenever CI goes red._

## GOOD

```neon version=8.2
# phpstan.neon — baseline included, CI runs plain analyse
includes:
    - phpstan-baseline.neon
parameters:
    level: 6
    paths:
        - src
```

```bash version=8.2
# one-time snapshot of existing errors
vendor/bin/phpstan analyse --generate-baseline

# CI (no --generate-baseline): new errors fail the build
vendor/bin/phpstan analyse

# while editing a legacy file, fix its baselined errors, then:
vendor/bin/phpstan analyse --generate-baseline   # entries drop out, file shrinks
```

## Edge Cases

### Emit a PHP-format baseline for a huge project

_When: A neon baseline with thousands of entries is slow to parse_

```bash version=8.2
vendor/bin/phpstan analyse --generate-baseline=phpstan-baseline.php
```

## BAD

```bash version=8.2
# CI job: "make it green"
vendor/bin/phpstan analyse || vendor/bin/phpstan analyse --generate-baseline
git commit -am "update baseline"
```

## WHY

The good workflow snapshots the baseline once, runs plain `analyse` in CI so new
errors fail, and only regenerates to remove errors it has actually fixed — the
baseline shrinks. The wrong workflow regenerates on every failure, so each new bug
PHPStan catches is silently absorbed and the baseline grows forever.
