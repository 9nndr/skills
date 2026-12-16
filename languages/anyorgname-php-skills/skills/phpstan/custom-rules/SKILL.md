---
name: custom-rules
description: >-
  Write project-specific static-analysis rules for PHPStan — implement the Rule interface for the
  right AST node type, build errors with RuleErrorBuilder, register rules in phpstan.neon, choose
  between a rule and a collector, and test them with RuleTestCase. Use when the user needs to pick
  which PHP-Parser AST node type a custom PHPStan rule should target (method call, class, new
  expression, and so on); the user wants to test a custom PHPStan rule with RuleTestCase and fixture
  files asserting the expected errors and lines; the user wants to write a custom PHPStan rule that
  implements the Rule interface to enforce a project-specific convention. Keywords: phpstan,
  custom-rules, rule-interface, ruletestcase, static-analysis, ast.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: phpstan
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  php-max: '8.4'
  tags:
    - phpstan
    - custom-rules
    - rule-interface
    - ruletestcase
    - static-analysis
    - ast
    - levels
    - formatting
    - rule-error-builder
    - identifier
    - collectors
    - purity
  requires:
    - phpstan/getting-started
  related:
    - php/attributes
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.9
    risk: medium
    produces:
      - phpstan.custom-rule
    requires:
      - phpstan.configured
---

<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PHPStan Custom Rules

## When to use

- The user needs to pick which PHP-Parser AST node type a custom PHPStan rule should
target (method call, class, new expression, and so on).
- The user wants to test a custom PHPStan rule with RuleTestCase and fixture files
asserting the expected errors and lines.
- The user wants to write a custom PHPStan rule that implements the Rule interface to
enforce a project-specific convention.

## When NOT to use

- Do not write a custom rule for something a higher analysis level or an existing
extension already reports; raise the level or install the extension instead.
- Do not write a PHPStan rule to enforce naming style, spacing, or import order; use
a sniff or fixer (PHP_CodeSniffer, PHP-CS-Fixer) for token-level style.

## Core guidance

- **Implement Rule with a typed getNodeType** — Implement `PHPStan\Rules\Rule`, return the specific PhpParser node class from
`getNodeType()`, and type the `$node` parameter of `processNode()` to that same
class so PHPStan and your IDE know the shape.
- **Build errors with RuleErrorBuilder and an identifier** — Return errors from `RuleErrorBuilder::message(...)->identifier('vendor.ruleName')->build()`
rather than raw strings, and always set a dotted `identifier` so the error is
ignorable and machine-addressable.
- **Resolve types through Scope, never guess from names** — Use the `Scope` passed to `processNode()` to resolve the type of expressions (e.g.
`$scope->getType($node->var)`) instead of matching on class or method names as
strings.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
Can a higher analysis level or an existing extension already enforce the check, and
if not, does the check depend on facts from a single node or from the whole
codebase?

├── The check needs data from many files: → use a Collector to gather per-node data plus a companion Rule that reads all
collected data — the only way to reason across files (e.g. unused public methods).

├── A built-in level or extension already covers it: → raise the analysis level or install the existing extension — no custom code to
maintain and you inherit upstream fixes.

├── The decision is local to one AST node: → implement a single Rule — pick the narrowest getNodeType(), resolve types via
Scope, and report with RuleErrorBuilder; simplest to write and test.

└── You only need PHPStan to infer a better type: → write a dynamic return-type or type-specifying extension instead of a Rule — the
goal is teaching PHPStan a type, not reporting an error.

```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Test Rule

```text
Progress:
- [ ] Create a test extending `PHPStan\Testing\RuleTestCase` and implement `getRule()` to
return a new instance of your rule, wiring any PHPStan services from the container
- [ ] Under `tests/data/`, add one fixture file that violates the rule and one that does
not, so the test pins both the positive and the negative behavior
- [ ] Call `$this->analyse([__DIR__
```

1. Create a test extending `PHPStan\Testing\RuleTestCase` and implement `getRule()` to
return a new instance of your rule, wiring any PHPStan services from the container.
   - Verify: The test class boots and getRule() returns your configured rule.
2. Under `tests/data/`, add one fixture file that violates the rule and one that does
not, so the test pins both the positive and the negative behavior.
   - Verify: Both fixture files parse and exercise the branches of processNode.
3. Call `$this->analyse([__DIR__ . '/data/bad.php'], [['message', 7]])` for the
violating file and `$this->analyse([__DIR__ . '/data/good.php'], [])` for the clean
file, then run PHPUnit.
   - Verify: The suite is green and fails if the rule regresses on either fixture.

### Workflow: Write Rule

```text
Progress:
- [ ] Create a class implementing `PHPStan\Rules\Rule`; return the concrete node class
from `getNodeType()` and type `$node` in `processNode(Node $node, Scope $scope)`
- [ ] Inside processNode, resolve types via `$scope`, and on a violation return
`[RuleErrorBuilder::message('...')->identifier('vendor.rule')->build()]`; otherwise
return `[]`
- [ ] Add the class to `phpstan.neon` under `rules:` (zero-arg) or as a `services:` entry
tagged `phpstan.rules.rule`, then run `phpstan analyse` to confirm it loads
```

1. Create a class implementing `PHPStan\Rules\Rule`; return the concrete node class
from `getNodeType()` and type `$node` in `processNode(Node $node, Scope $scope)`.
   - Verify: The class satisfies the Rule interface and getNodeType returns your node class.
2. Inside processNode, resolve types via `$scope`, and on a violation return
`[RuleErrorBuilder::message('...')->identifier('vendor.rule')->build()]`; otherwise
return `[]`.
   - Verify: The rule returns an identified error only on violating nodes.
3. Add the class to `phpstan.neon` under `rules:` (zero-arg) or as a `services:` entry
tagged `phpstan.rules.rule`, then run `phpstan analyse` to confirm it loads.
   - Verify: Analysing a known-bad file now reports the rule's error.

## Best practices

- When a check needs data gathered across the whole codebase (e.g
- Register each rule under `services` in `phpstan.neon` with the `phpstan.rules.rule`
tag (or list it under the `rules:` shorthand for zero-arg rules) so PHPStan loads
and dependency-injects it
- Extend `PHPStan\Testing\RuleTestCase`, return the rule from `getRule()`, and assert
expected errors with `analyse([__DIR__

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Returning raw error strings from processNode | PHPStan 2.x rejects identifier-less custom errors, and even where accepted they<br>cannot be targeted by ignoreErrors identifiers or baselined cleanly. | Always build with RuleErrorBuilder and set a dotted `identifier()` such as<br>`myApp.noDirectEnvAccess`. |
| Doing I/O or caching state inside a rule | PHPStan runs analysis in parallel worker processes and may reuse or reorder node<br>visits, so per-instance state and side effects produce non-deterministic results. | Keep rules pure functions of (node, scope); when you need cross-node facts, use a<br>Collector, which PHPStan aggregates deterministically. |
| Shipping a rule with no RuleTestCase | An untested rule that false-positives blocks unrelated PRs and erodes trust in the<br>whole analysis gate, and node-type mistakes go unnoticed until CI breaks. | Add a RuleTestCase with a triggering fixture and a clean fixture before enabling the<br>rule project-wide. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Deciding on names instead of resolved types** — The AST name is the lexical token, not the resolved type; only `Scope` knows what a
variable or call actually resolves to after inheritance and use-aliases. Fix: Resolve the type with `$scope->getType(...)` and compare with `ObjectType` /
`isSuperTypeOf()` so subtypes are handled correctly.
2. **RuleTestCase fails to construct rule dependencies** — Those services come from PHPStan's container; instantiating them manually in the
test is fragile and diverges from how the rule runs in production. Fix: Obtain container services in `getRule()` via helpers such as
`self::getContainer()->getByType(ReflectionProvider::class)` (or
`self::createReflectionProvider()`), matching the real wiring.
3. **getNodeType returns an abstract or parent node** — PHPStan dispatches nodes by exact type; PHP-Parser has concrete subclasses (e.g.
`MethodCall` vs `StaticCall`) and picking the wrong level of the hierarchy misses
the real nodes. Fix: Return the concrete node class you actually inspect (e.g.
`PhpParser\Node\Expr\MethodCall::class`) and verify with a fixture that it fires.

## Production checklist

- [ ] Every reported error is built with RuleErrorBuilder and carries a dotted identifier.
- [ ] The error message states what is wrong and what to do instead, optionally via a RuleErrorBuilder tip.
- [ ] getNodeType() returns the narrowest PhpParser node class and processNode() types $node to match.
- [ ] The rule is registered in phpstan.neon (rules list or tagged service) and confirmed to run on a bad fixture.
- [ ] Type decisions use the Scope-resolved type rather than matching class or method name strings.
- [ ] A RuleTestCase asserts both a triggering fixture and a non-triggering fixture so false positives are caught.

## Version notes

- **Collectors available since PHPStan 1.1** (PHP >=8.1) — The `Collector` interface plus `CollectedDataNode` for cross-file rules has been
available since PHPStan 1.1 and remains the supported approach in 2.x for
whole-program checks.
- **Error identifiers became mandatory in PHPStan 2.0** (PHP >=8.1) — From PHPStan 2.0, every custom rule error must call `->identifier('vendor.name')`
on RuleErrorBuilder or analysis fails; on 1.x the identifier was optional but still
recommended for ignorability.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/phpstan/custom-rules.yaml`.
- Extend `PHPStan\Testing\RuleTestCase`, return the rule from `getRule()`, and assert
expected errors with `analyse([__DIR__ . '/data/fixture.php'], [[message, line]])`
covering both triggering and non-triggering cases.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [phpstan/getting-started](../../phpstan/getting-started/SKILL.md)  
**Related:** [php/attributes](../../php/attributes/SKILL.md)  

<!-- graph-fragment: graph/fragments/phpstan/custom-rules.yaml -->

## Skill contract

**Produces:** `phpstan.custom-rule`  
**Requires:** `phpstan.configured`  
**Risk:** medium · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/phpstan/custom-rules.yaml -->
