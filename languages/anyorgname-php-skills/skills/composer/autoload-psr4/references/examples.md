---
parent-skill: autoload-psr4
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/composer/autoload-psr4/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Map production and test namespaces correctly

_Configuring autoloading for an application's src and tests directories._

## GOOD

```json version=2
{
  "autoload": {
    "psr-4": { "App\\": "src/" },
    "files": ["src/helpers.php"]
  },
  "autoload-dev": {
    "psr-4": { "Tests\\": "tests/" }
  }
}
```

## Edge Cases

### Legacy directory without namespace convention

_When: Old code whose file layout does not follow PSR-4_

```json version=2
{
  "autoload": {
    "classmap": ["legacy/"]
  }
}
```

## BAD

```json version=2
{
  "autoload": {
    "psr-4": { "App": "src" }
  }
}
```

## WHY

The good mapping ends the prefix with `App\\` and puts tests under `autoload-dev`
so they are excluded from a `--no-dev` production install; `helpers.php` loads via
`files`. The wrong mapping omits the trailing backslash on the prefix (and the
directory), which Composer treats as a malformed PSR-4 entry that can shadow
sibling namespaces.
