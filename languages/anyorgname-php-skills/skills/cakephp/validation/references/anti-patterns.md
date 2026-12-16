---
parent-skill: validation
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/validation/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: CakePHP Validation

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Encoding permission checks as validation rules | Mixing authorization into validation hides access control in the model layer, where it is easy to forget and hard to audit. | Keep permission checks in authorization policies and reserve validation for data correctness. |
| Relying on client-side validation for correctness | Client validation is trivially bypassed with a direct request, so unchecked data reaches the database. | Enforce every rule server-side in the Table and use client validation only to improve the user experience. |
| Validating with manual checks in the controller | Controller-side checks drift from the model's rules, get duplicated per action, and are skipped by other save paths. | Declare the rules once in the Table's Validator/RulesChecker so every write path enforces them. |
