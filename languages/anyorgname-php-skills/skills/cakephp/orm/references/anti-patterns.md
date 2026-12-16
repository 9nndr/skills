---
parent-skill: orm
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: CakePHP ORM

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Marking the wildcard field accessible | A wildcard lets any request field, including privilege or ownership columns, be mass-assigned from user input. | Whitelist only the fields the form legitimately submits and keep sensitive columns false. |
| Complex query logic living in the controller | Query logic in controllers cannot be reused or unit-tested and drifts between actions that need the same rules. | Move the logic into a custom finder or Table method and call it from the controller. |
| Interpolating user input into where() strings | String interpolation bypasses parameter binding and is a direct SQL injection vulnerability. | Use array conditions or query expressions so values are bound as parameters. |
