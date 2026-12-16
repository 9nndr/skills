---
parent-skill: scripts
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/composer/scripts/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Compose reusable scripts into a check gate

_Building a single quality-gate command from individual tool scripts._

## GOOD

```json version=2
{
  "scripts": {
    "lint": "php-cs-fixer fix --dry-run --diff",
    "analyse": "phpstan analyse",
    "test": "phpunit",
    "check": ["@lint", "@analyse", "@test"]
  },
  "scripts-descriptions": {
    "check": "Run lint, static analysis, and tests"
  }
}
```

## Edge Cases

### Hooking a task into a lifecycle event

_When: A cache must be rebuilt after every install_

```json version=2
{
  "scripts": {
    "post-install-cmd": ["@php bin/console cache:clear"]
  }
}
```

## BAD

```json version=2
{
  "scripts": {
    "check": "php-cs-fixer fix --dry-run || true && phpstan analyse && phpunit"
  }
}
```

## WHY

The good version defines each tool once and composes them with `@` references, so
Composer stops on the first non-zero exit and the gate is honest. The wrong version
inlines everything and adds `|| true`, which swallows the linter's failure and lets
CI pass with style violations.
