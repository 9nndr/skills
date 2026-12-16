---
parent-skill: mocking
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/testing/mocking/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHPUnit Test Doubles and Mocking

## Recipe: Double A Collaborator

1. In the test, call `$repo = $this->createMock(OrderRepository::class)` (or `createStub`
for a pure stub) against the collaborator's interface.
   - Verify: The double is an instance of the interface and can be injected into the subject
2. Configure canned returns with `->method('find')->willReturn($order)` and, only for calls
you must verify, add `->expects($this->once())` with `->with(...)`.
   - Verify: Stubbed calls return the fixture; verified calls carry an explicit invocation matcher
3. Inject the double into the subject, run the behavior, assert on the resulting state, and
let PHPUnit verify any mock expectations automatically at teardown.
   - Verify: The test passes when the interaction and state match, and fails if either drifts
