---
parent-skill: migrate-php74-to-php80
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/php/migrate-php74-to-php80/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Migrate PHP 7.4 to PHP 8.0

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Is the change a mechanical syntax rewrite, or does it alter runtime behavior?

├── Alters behavior: Is the affected code covered by tests?

│   ├── Covered: → Manual fix under tests — edit the semantics by hand and rely on the green suite to prove behavior.

│   └── Untested: → Staged upgrade — add characterization tests first, then fix, keeping both runtimes green in CI.

└── Mechanical rewrite: Does Rector's PHP_80 set list cover this rewrite?

    ├── No rule: → Manual fix — hand-edit the small set of files and add a Rector rule only if the pattern repeats.

    └── Rule exists: → Automate with Rector — apply the PHP_80 rule set, commit per set, and review the diff.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Automate with Rector | The change is mechanical syntax (null coalescing, `match`, constructor promotion,<br>`#[Attribute]`) and a PHP_80 rule already covers it. | The change alters runtime behavior or the affected code has no test coverage. |
| 2 | Manual fix | The break changes runtime behavior (numeric/string comparison, `sort()` stability,<br>magic-method signatures) and the code is already under test. | A safe Rector rule exists, or the change is so widespread that hand-editing is error-prone. |
| 3 | Staged upgrade | The affected code is untested or high-risk, so it needs characterization tests and a<br>dual-runtime CI gate before the change lands. | The change is trivial and fully covered, where a direct Rector or manual fix is faster. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Code compares a number to a non-numeric string and relied on PHP 7.4 casting the<br>number to a string, e.g. `0 == 'foo'` being true. | Make the comparison explicit — cast intentionally or use `===` — so the new saner<br>semantics do not flip a branch. | Tests that exercised the equality still pass on the PHP 8.0 CI runner. |
| A magic method (`__toString`, `__get`, `__call`) has a signature or return type that<br>PHP 8.0 now enforces more strictly. | Update the signature to match the enforced contract and add the required return type. | Static analysis reports no magic-method signature errors and instantiation no longer<br>emits a deprecation. |
| A breaking change is mechanical (null coalescing, `match`, constructor promotion,<br>`#[Attribute]`) and Rector's PHP_80 set covers it. | Run the matching Rector set, commit it alone, and let CI validate the rewrite. | `vendor/bin/rector process --dry-run` shows no further changes for that set and the suite is green. |
| Code calls a function removed in 8.0 such as `each()`, `create_function()`, or<br>`money_format()`. | Replace it with the documented modern equivalent (a `foreach`, a closure, or<br>`NumberFormatter`) and delete the polyfill once nothing else uses it. | A grep for the removed function returns no hits and the suite passes on PHP 8.0. |
| A function, method, or constant is named `match`, which becomes a reserved keyword<br>in PHP 8.0. | Rename the identifier and update all call sites, using an IDE rename so nothing is missed. | The file parses on PHP 8.0 (`php -l`) and no call site references the old name. |
