---
parent-skill: custom-rules
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A type-aware rule banning direct env() calls

_A project forbids calling the global `env()` helper outside config files. The good
rule targets the concrete node, sets an identifier, and is testable; the wrong one
matches loosely and returns a bare string._

## GOOD

```php version=8.2
use PhpParser\Node;
use PhpParser\Node\Expr\FuncCall;
use PHPStan\Analyser\Scope;
use PHPStan\Rules\Rule;
use PHPStan\Rules\RuleErrorBuilder;

/** @implements Rule<FuncCall> */
final class NoDirectEnvRule implements Rule
{
    public function getNodeType(): string
    {
        return FuncCall::class;            // concrete node, not Node::class
    }

    public function processNode(Node $node, Scope $scope): array
    {
        if (!$node->name instanceof Node\Name) {
            return [];
        }
        if ($node->name->toLowerString() !== 'env') {
            return [];
        }

        return [
            RuleErrorBuilder::message('Call config() instead of env() outside config files.')
                ->identifier('myApp.noDirectEnv')   // required in PHPStan 2.x
                ->build(),
        ];
    }
}
```

## Edge Cases

### Test the rule with RuleTestCase

_When: You need to pin both a violating and a clean fixture_

```php version=8.2
/** @extends RuleTestCase<NoDirectEnvRule> */
final class NoDirectEnvRuleTest extends RuleTestCase
{
    protected function getRule(): Rule
    {
        return new NoDirectEnvRule();
    }

    public function testRule(): void
    {
        $this->analyse([__DIR__ . '/data/env-bad.php'], [
            ['Call config() instead of env() outside config files.', 5],
        ]);
        $this->analyse([__DIR__ . '/data/env-good.php'], []);
    }
}
```

### Cross-file check needs a Collector

_When: The rule must know if a symbol is referenced elsewhere_

```php version=8.2
// getNodeType(): return CollectedDataNode::class and read $node->get(MyCollector::class)
final class UnusedPublicMethodRule implements Rule { /* reads collected data */ }
```

## BAD

```php version=8.2
final class NoEnvRule implements Rule
{
    public function getNodeType(): string
    {
        return Node::class;               // fires on every node — huge and slow
    }

    public function processNode(Node $node, Scope $scope): array
    {
        if (str_contains((string) $node, 'env')) {   // stringifying a node, not type-aware
            return ['do not use env'];    // bare string, no identifier — rejected in 2.x
        }
        return [];
    }
}
```

## WHY

The good rule returns the concrete `FuncCall` node so PHPStan only invokes it where
relevant, checks the call name safely, and returns a `RuleErrorBuilder` error with a
required `identifier`, making it ignorable and testable. The wrong rule matches
`Node::class` (running on everything), inspects a stringified node instead of
resolved types, and returns a bare string with no identifier, which PHPStan 2.x
rejects outright.
