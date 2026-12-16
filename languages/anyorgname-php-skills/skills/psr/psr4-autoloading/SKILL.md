---
name: psr4-autoloading
description: >-
  Apply the PSR-4 autoloading specification — namespace-prefix to base-directory mapping, file
  resolution rules, and interoperable class layout. Use when the user reports a class that loads on
  macOS but fails to load on Linux, a classic PSR-4 case-sensitivity problem; the user is moving a
  library off the deprecated PSR-0 standard to PSR-4; the user is structuring a package's classes so
  any PSR-4 autoloader can resolve them; the user needs to know how a fully qualified class name is
  translated to a file path under PSR-4, or why a class fails to load. Keywords: psr, psr4,
  autoloading, namespaces, interoperability.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: psr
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
    - psr
    - psr4
    - autoloading
    - namespaces
    - interoperability
    - legacy
    - classmap
    - files
    - psr0
    - structure
    - mapping
    - case-sensitivity
  related:
    - composer/autoload-psr4
    - psr/psr12-coding-style
    - psr/psr7-http-messages
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/psr/psr4-autoloading/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PSR-4 Autoloading Standard

## When to use

- The user reports a class that loads on macOS but fails to load on Linux, a classic PSR-4 case-sensitivity problem.
- The user is moving a library off the deprecated PSR-0 standard to PSR-4.
- The user is structuring a package's classes so any PSR-4 autoloader can resolve them.
- The user needs to know how a fully qualified class name is translated to a file path under PSR-4, or why a class fails to load.

## When NOT to use

- Do not apply PSR-4 to legacy classes that have no namespace; use a classmap for that code instead.
- Do not use PSR-4 to load procedural scripts, templates, or files that declare no class.

## Core guidance

- **Match file and directory case to the class name** — PSR-4 requires file and directory names to match the case of the corresponding class
and namespace segments exactly.
- **Map a namespace prefix to exactly one base directory** — A PSR-4 mapping pairs a namespace prefix (one or more leading namespace segments)
with a base directory; the loader strips the prefix and appends the rest as a path.
- **Translate namespace separators to directory separators** — After removing the mapped prefix, replace each remaining namespace separator with a
directory separator and append `.php` to get the file path.

## Quick recipe

1. Choose a top-level vendor namespace you control, e.g. `Acme\Blog\`, as the package's root prefix. (verify: Every class in the package declares a namespace beginning with the chosen prefix)
2. Register the prefix against a single base directory (for example `Acme\Blog\` ->
`src/`) and mirror sub-namespaces as subdirectories. (verify: Class `Acme\Blog\Post` resolves to `src/Post.php`)
3. Confirm each file and directory name matches its class and namespace segment case exactly. (verify: The package autoloads on a case-sensitive filesystem with no class-not-found errors)

## Best practices

- Put exactly one autoloadable class, interface, trait, or enum in each file, named to
match the file's basename
- Root every distributed package under a unique top-level vendor namespace (for example
`Acme\`) that you control

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Carrying PSR-0 vendor nesting into PSR-4 | PSR-4 maps the whole vendor prefix to a base directory, so the extra nesting is dead depth that PSR-0 needed but PSR-4 does not. | Map the vendor prefix straight to `src/` and drop the mirrored vendor and package directories. |
| Publishing under a generic top-level namespace | Generic prefixes collide with other packages and the consuming application, defeating the interoperability PSR-4 exists to provide. | Use a unique vendor namespace you own, such as `Acme\Blog\`, for anything you distribute. |
| Packing several classes into one file for autoloading | The autoloader includes only the file matching the requested class name, so the extra classes load only as a side effect and are unreliable. | Split each class into its own file named after the class so every class is independently autoloadable. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Case mismatch passes locally but fails in production** — A directory or file whose case differs from the namespace or class resolves on macOS but not on Linux. Fix: Rename paths to match class and namespace casing exactly, and run tests on a case-sensitive filesystem in CI.
2. **Namespace declared does not match the mapped prefix** — A file whose declared namespace does not begin with the mapped prefix will never be found by that mapping. Fix: Ensure every class's declared namespace starts with its registered PSR-4 prefix and lives under the matching base directory.
3. **Treating underscores like PSR-0 directory separators** — Under PSR-4 an underscore in a class name is a literal character, not a directory separator as in PSR-0. Fix: Convert underscore-segmented class names to real namespaces when migrating from PSR-0 to PSR-4.

## Version notes

- **PSR-4 supersedes the deprecated PSR-0** (PHP >=7.4) — PSR-4 is the current autoloading standard and supersedes PSR-0, which is deprecated;
PSR-4 drops the underscore-to-directory rule and the mirrored vendor nesting.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/psr/psr4-autoloading.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [composer/autoload-psr4](../../composer/autoload-psr4/SKILL.md), [psr/psr12-coding-style](../../psr/psr12-coding-style/SKILL.md), [psr/psr7-http-messages](../../psr/psr7-http-messages/SKILL.md)  

<!-- graph-fragment: graph/fragments/psr/psr4-autoloading.yaml -->
