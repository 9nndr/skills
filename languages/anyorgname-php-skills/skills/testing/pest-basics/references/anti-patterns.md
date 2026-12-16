---
parent-skill: pest-basics
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/testing/pest-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Pest PHP Testing Basics

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Restating expect() instead of chaining | Restating the subject hides the relationship between assertions and adds noise that<br>Pest's chaining API is designed to remove. | Chain related checks with `->and(...)`, e.g. `expect($user->name)->toBe('A')->and($user->email)->toBe('a@x')`. |
| Sharing mutable state across tests via globals | Tests must be independent; order-dependent state makes failures non-deterministic<br>and breaks parallel or filtered runs. | Recreate fixtures in `beforeEach()` so each test starts from a known, isolated state. |
| Re-declaring TestCase classes in Pest files | Mixing a class wrapper with function-style tests defeats Pest's concise syntax and<br>duplicates what `Pest.php`'s `uses()` binding already provides. | Bind the base test case once in `Pest.php` with `uses(TestCase::class)->in('Feature')` and keep files function-style. |
