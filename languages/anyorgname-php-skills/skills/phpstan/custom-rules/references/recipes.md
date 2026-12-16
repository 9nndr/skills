---
parent-skill: custom-rules
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHPStan Custom Rules

## Recipe: Test Rule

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

## Recipe: Write Rule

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
