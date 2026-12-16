---
parent-skill: controllers
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: CakePHP Controllers

## Recipe: Handle Post Action

1. In the action, guard the method with `$this->request->is('post')`, then build an
entity with `patchEntity($entity, $this->request->getData())`.
   - Verify: The entity carries the submitted fields subject to accessibility rules
2. Persist with `$table->save($entity)` and branch on the boolean result, reading
`$entity->getErrors()` when it fails to surface validation messages.
   - Verify: A valid entity saves; an invalid one exposes per-field errors
3. On success, set a flash message and `return $this->redirect(['action' => 'index'])`;
on failure, set the entity as a view variable and let the action render the form.
   - Verify: Success redirects with a flash; failure re-renders the form with errors
