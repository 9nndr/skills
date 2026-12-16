---
parent-skill: validation
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/validation/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: CakePHP Validation

## Recipe: Validate And Save

1. In the Table's `validationDefault(Validator $validator)`, chain rules like
`requirePresence('email')`, `notEmptyString('email')`, and `email('email')`.
   - Verify: Marshalling malformed data populates the entity's errors
2. In `buildRules(RulesChecker $rules)`, add `$rules->add($rules->isUnique(['email']))`
and any existsIn foreign-key checks, backed by matching database constraints.
   - Verify: Saving a duplicate email fails with a rule error
3. Marshal input with `patchEntity()`, call `save()`, and on a falsey result read
`$entity->getErrors()` to display per-field messages.
   - Verify: Valid data persists; invalid data returns messages and saves nothing
