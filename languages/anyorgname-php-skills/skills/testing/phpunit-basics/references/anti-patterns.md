---
parent-skill: phpunit-basics
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/testing/phpunit-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHPUnit Testing Basics

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| assertTrue on a comparison expression | On failure the message only says "false is not true", hiding the actual and expected values. | Use the dedicated assertion (`assertSame($expected, $actual)`) so failures report both values. |
| Branching and loops driving assertions | Logic in the test can make it pass without asserting anything, and it duplicates the code under test. | Replace in-test branching with a data provider row per case, keeping each test body straight-line. |
| One test method asserting many behaviors | The first failing assertion stops the method, hiding later failures and obscuring which behavior broke. | Split into focused test methods (or dataset rows) that each verify one behavior with a clear name. |
