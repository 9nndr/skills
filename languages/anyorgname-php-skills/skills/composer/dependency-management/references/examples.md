---
parent-skill: dependency-management
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/composer/dependency-management/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Constrain a dependency with a caret, not a wildcard

_Choosing a version constraint for a semver library in composer.json._

## GOOD

```json version=2
{
  "require": {
    "php": ">=8.1",
    "monolog/monolog": "^3.5"
  },
  "require-dev": {
    "phpunit/phpunit": "^11.0"
  }
}
```

## Edge Cases

### Pinning a pre-1.0 package

_When: The library is still 0.x, where minor releases may break_

```json version=2
{
  "require": {
    "acme/experimental": "~0.4.0"
  }
}
```

## BAD

```json version=2
{
  "require": {
    "monolog/monolog": "*"
  }
}
```

## WHY

The caret `^3.5` accepts 3.6 and 3.9.1 but blocks the breaking 4.0, so security and
bug-fix releases flow in safely. The wildcard `*` lets the next update pull any
major, breaking the app with no change on your side. For a 0.x package a tilde
(`~0.4.0`) pins the minor because pre-1.0 minors are allowed to break.
