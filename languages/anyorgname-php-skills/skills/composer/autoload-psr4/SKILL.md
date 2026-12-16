---
name: autoload-psr4
description: >-
  Configure class autoloading in composer.json — PSR-4 namespace mapping, classmap, and files
  autoload — and regenerate the optimized autoloader. Use when the user hits a "class not found"
  error and needs to fix the autoload mapping or regenerate the autoloader; the user needs to always
  load a file of global helper functions or constants that has no class to autoload; the user wants
  Composer to autoload classes by mapping a namespace prefix to a source directory. Keywords:
  composer, autoload, psr4, classmap, namespaces.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: composer
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  tags:
    - composer
    - autoload
    - psr4
    - classmap
    - namespaces
    - spl-autoload
    - runtime
    - files
    - performance
    - require
    - case-sensitivity
    - class-not-found
  related:
    - composer/dependency-management
    - psr/psr4-autoloading
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/composer/autoload-psr4/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Composer PSR-4 Autoloading

## When to use

- The user hits a "class not found" error and needs to fix the autoload mapping or regenerate the autoloader.
- The user needs to always load a file of global helper functions or constants that has no class to autoload.
- The user wants Composer to autoload classes by mapping a namespace prefix to a source directory.

## When NOT to use

- Do not use this skill for a project that does not use Composer; register a manual `spl_autoload_register` callback instead.
- Do not rely on this skill to load a class whose file path is computed at runtime outside any namespace convention.

## Core guidance

- **Put test namespaces under autoload-dev** — Map test and fixture namespaces under `autoload-dev.psr-4` (for example
`"Tests\\": "tests/"`) rather than `autoload`.
- **Map each namespace prefix to one base directory** — In the `autoload.psr-4` block, map a namespace prefix ending in a backslash to a
single base directory, so `"App\\": "src/"` resolves `App\Http\Kernel` to
`src/Http/Kernel.php`.
- **Choose PSR-4 for conventional code, classmap for legacy** — Use `psr-4` for code that follows the namespace-to-path convention, and reserve
`classmap` for legacy directories where file layout does not match namespaces.

## Quick recipe

1. Add an `autoload.psr-4` entry mapping your root namespace to its source directory,
e.g. `"App\\": "src/"`. (verify: composer.json contains the `App\\` -> `src/` mapping under `autoload.psr-4`)
2. Run `composer dump-autoload` so Composer regenerates the loader with the new mapping. (verify: A fresh `vendor/composer/autoload_psr4.php` includes the new prefix)
3. Require `vendor/autoload.php` and instantiate a mapped class to confirm resolution,
e.g. `new App\Http\Kernel()`. (verify: The class instantiates without a class-not-found error)

## Best practices

- After editing any autoload block, run `composer dump-autoload` to regenerate the
loader; PSR-4 code picks up new classes automatically, but changed mappings do not
- For production, run `composer dump-autoload --optimize --classmap-authoritative` to
convert PSR-4 lookups into a static classmap and skip filesystem probing

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Using classmap for conventionally structured code | A classmap must be regenerated on every new class, so developers forget to dump-autoload and hit spurious class-not-found errors. | Use `psr-4` for convention-following code so new classes autoload without a rescan; keep classmap for legacy layouts only. |
| Loading class-heavy code through the files autoload | Every `files` entry is included on every request whether used or not, adding startup<br>cost and defeating lazy autoloading. | Reserve `files` for global helpers and constants, and let classes load lazily through `psr-4`. |
| Hand-writing require statements for your own classes | Manual requires break as files move, create load-order bugs, and duplicate the mapping the autoloader already provides. | Map the namespace under `autoload.psr-4` and rely on Composer's generated autoloader. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Directory or file case does not match the class name** — A file or directory whose case differs from the class or namespace segment fails to autoload on case-sensitive filesystems. Fix: Rename files and directories to match the class and namespace segment casing exactly, then run `composer dump-autoload`.
2. **PSR-4 prefix missing its trailing separator** — A PSR-4 key without a trailing namespace separator can shadow sibling namespaces or fail to match. Fix: Always end a PSR-4 namespace key with an escaped backslash, e.g. `"App\\"`, and re-dump the autoloader.
3. **Forgetting to dump the autoloader after a mapping change** — Changing a namespace mapping without regenerating the autoloader leaves the old resolution in place. Fix: Run `composer dump-autoload` after any edit to the autoload configuration in composer.json.

## Version notes

- **Composer 2 changes optimized autoloader flags** (PHP >=7.4) — Composer 2 splits the old `--optimize` behavior so `--classmap-authoritative`
implies optimization and skips the filesystem fallback entirely.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/composer/autoload-psr4.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [composer/dependency-management](../../composer/dependency-management/SKILL.md), [psr/psr4-autoloading](../../psr/psr4-autoloading/SKILL.md)  

<!-- graph-fragment: graph/fragments/composer/autoload-psr4.yaml -->
