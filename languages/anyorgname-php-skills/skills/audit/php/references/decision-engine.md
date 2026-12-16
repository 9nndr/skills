---
parent-skill: php
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: PHP Codebase Audit

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What is the dominant source of PHP drift in the sampled files — the language
version, type safety, deprecated APIs, or configuration?

├── the smell is in php.ini or composer autoload, not source: → Raise an AUD-PHP configuration finding citing the directive or autoload block and
its observed value, and recommend the safe production setting.

├── code calls deprecated or removed functions: → Raise a high-severity AUD-PHP finding per removed symbol, cite each call site, and
mark it an upgrade blocker so it ranks above cosmetic drift.

├── files lack declare(strict_types=1) or type hints: → Raise a grouped AUD-PHP strict_types finding with the coverage ratio and the sample
files, rating effort against the module's test coverage.

└── composer pins an old PHP or removed syntax is present: → Raise an AUD-PHP version-drift finding, cite composer.json and the removed-syntax
call sites, and cross-link php/migrate-php74-to-php80 for remediation.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Fix removed-API call sites first | The target version removes the symbol outright (a hard fatal on upgrade) and the<br>call site is on a reachable code path. | The symbol is only soft-deprecated with a shim still present, which lowers urgency<br>versus an outright removal. |
| 2 | Address deprecation warnings next | The symbol still works but emits deprecation notices on the target version, so it is<br>a known future breakage worth clearing before the next bump. | The deprecation only fires on a version far beyond the confirmed target, making it<br>low-urgency for now. |
| 3 | Improve strict_types coverage opportunistically | A module is already under active change and has tests, so adding strict types is a<br>cheap, low-risk quality gain riding along with other work. | The file is untested and rarely touched, where a strict_types change risks coercion<br>regressions for little payoff. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| composer.json autoload leans on files/classmap entries or manual require statements<br>instead of PSR-4 namespaces. | Raise an AUD-PHP autoload finding citing the autoload block, recommend PSR-4 with an<br>optimized classmap, and rate effort by the number of affected classes. | The finding cites composer.json autoload and the affected files load correctly once<br>moved to PSR-4 with a dumped optimized autoloader. |
| Grep and a static tool confirm a call to a function removed in the target PHP<br>version (for example each() or create_function()) on a reachable code path. | Raise a high-severity AUD-PHP finding with the call site as evidence, mark it an<br>upgrade blocker, and set remediation to php/migrate-php74-to-php80. | The finding cites path:line, severity is 4-5, and the target version's changelog<br>lists the symbol as removed. |
| The effective production php.ini has display_errors=On or error_reporting hides<br>deprecation notices. | Raise an AUD-PHP configuration finding with the observed directive value and<br>recommend display_errors=Off plus E_ALL logging in production. | The finding records the observed ini value and phpinfo or the ini file confirms it<br>in the production environment. |
| A large fraction of source files do not begin with declare(strict_types=1) and rely<br>on PHP's coercive typing. | Raise one grouped AUD-PHP finding reporting the coverage ratio and sample files,<br>with effort scaled to test coverage and remediation gated behind tests. | The finding shows a coverage ratio, lists representative paths, and effort reflects<br>the module's test coverage. |
| composer.json require.php or the CI matrix pins a PHP version that is past its<br>security-support end-of-life. | Raise an AUD-PHP version-drift finding citing composer.json:line, set impact by the<br>security exposure, and cross-link the migration skill. | The finding cites composer.json:line and the pinned version is confirmed EOL on the<br>official supported-versions page. |
