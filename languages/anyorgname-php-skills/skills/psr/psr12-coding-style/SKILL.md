---
name: psr12-coding-style
description: >-
  Apply the PSR-12 extended coding style — formatting, imports, declarations, and control structures
  — and enforce it automatically with tooling. Use when the user has PSR-12 violations reported by a
  linter, such as brace placement, indentation, or import ordering, and needs to fix them; the user
  is configuring PHP_CodeSniffer or PHP-CS-Fixer to check or auto-fix code against PSR-12; the user
  wants to configure a consistent, tool-enforced coding style covering indentation, imports, and
  formatting for a PHP project or team. Keywords: psr, psr12, coding-style, formatting, tooling.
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
    - psr12
    - coding-style
    - formatting
    - tooling
    - house-style
    - static-analysis
    - suppression
    - ruleset
    - review
    - git
    - line-length
  related:
    - composer/scripts
    - psr/psr4-autoloading
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/psr/psr12-coding-style/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PSR-12 Coding Style

## When to use

- The user has PSR-12 violations reported by a linter, such as brace placement, indentation, or import ordering, and needs to fix them.
- The user is configuring PHP_CodeSniffer or PHP-CS-Fixer to check or auto-fix code against PSR-12.
- The user wants to configure a consistent, tool-enforced coding style covering indentation, imports, and formatting for a PHP project or team.

## When NOT to use

- Do not force PSR-12 onto a codebase whose team has deliberately adopted a documented, conflicting house style.
- Do not reach for PSR-12 to find logic bugs, type errors, or dead code; that is the job of static analysis, not a style standard.

## Core guidance

- **Place braces per the class-versus-control-structure rule** — Put the opening brace of a class or method on its own next line, and the opening brace
of a control structure on the same line as the keyword.
- **Declare strict types and one import per use statement** — Follow the header order PSR-12 fixes: opening tag, file docblock, declare statements
(including `declare(strict_types=1)`), then namespace, then one import per `use` line.
- **Use four-space indentation and Unix line endings** — Indent with four spaces (never tabs), use `\n` line endings, and end every file with a
single newline and no trailing whitespace.

## Quick recipe

1. Require PHP-CS-Fixer (or PHP_CodeSniffer) in `require-dev` and configure it to the
PSR-12 ruleset. (verify: The tool reports violations when run against an intentionally misformatted file)
2. Run the fixer across the whole repository and land the result as a single isolated
commit, then add its hash to `.git-blame-ignore-revs`. (verify: `git blame` still attributes logic lines to their original authors via the ignore-revs file)
3. Add a CI step that runs the checker in dry-run mode and fails the build on any violation. (verify: A pull request that introduces a style violation fails CI before merge)

## Best practices

- Run an auto-fixer (PHP-CS-Fixer or phpcbf) locally and a checker (phpcs) in CI against
the PSR-12 ruleset so style is applied mechanically, not reviewed by hand
- Declare visibility on every property, method, and class constant, and order modifiers
as `abstract`/`final` then visibility then `static`

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Scattering inline disable comments to silence the checker | Inline suppressions accumulate, hollowing out the standard until the checker no longer guarantees anything. | Fix the violation with the auto-fixer, or if a rule is genuinely wrong for the project, adjust the shared ruleset once with a rationale. |
| Heavily customizing the PSR-12 ruleset | A forked ruleset loses the interoperability and shared muscle memory that adopting the standard was meant to provide. | Adopt the standard PSR-12 ruleset as-is and add only narrowly scoped, documented exceptions when truly necessary. |
| Enforcing style by hand in code review | Hand-checking style wastes reviewer time, misses violations, and turns reviews into whitespace arguments. | Run an auto-fixer and a CI checker so style is enforced mechanically and reviews focus on logic. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Bundling a mass reformat with logic changes** — Applying PSR-12 across the whole repo in the same commit as a feature makes the real change impossible to review. Fix: Land the repo-wide reformat as a single isolated commit, then record it in `.git-blame-ignore-revs`.
2. **Treating the line-length guidance as a hard error** — PSR-12 sets a soft 120-character line limit and only recommends staying near 80, not a hard failure at 121. Fix: Keep the checker's soft limit at 120 and treat 80 as a target, breaking long lines only where it aids readability.
3. **Mixing tabs and spaces for indentation** — An editor configured for tabs while PSR-12 requires four spaces produces files that fail the checker on every line. Fix: Set the editor and an `.editorconfig` to four spaces, then run the auto-fixer once to normalize existing files.

## Version notes

- **PSR-12 extends and supersedes PSR-2** (PHP >=7.4) — PSR-12 supersedes the older PSR-2 and adds rules for features that postdate it, such as
return-type declarations, nullable types, and import grouping.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/psr/psr12-coding-style.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [composer/scripts](../../composer/scripts/SKILL.md), [psr/psr4-autoloading](../../psr/psr4-autoloading/SKILL.md)  

<!-- graph-fragment: graph/fragments/psr/psr12-coding-style.yaml -->
