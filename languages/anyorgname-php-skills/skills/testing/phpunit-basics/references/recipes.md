---
parent-skill: phpunit-basics
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/testing/phpunit-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHPUnit Testing Basics

## Recipe: Write A Phpunit Test

1. Create a `final class XTest extends TestCase`, and build the subject under test in a
`setUp(): void` method assigned to a typed property.
   - Verify: The class autoloads under the test namespace and setUp runs without error
2. Add a `#[Test]`-attributed method that arranges inputs, acts on the subject, and asserts
the single expected outcome with `assertSame()`.
   - Verify: Running the method passes and the assertion reports expected vs actual on failure
3. Extract the varying inputs into a `public static function` provider and bind it with
`#[DataProvider('cases')]` so each row becomes its own reported test.
   - Verify: The suite reports one case per provider row with descriptive keys
