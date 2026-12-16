---
parent-skill: forms
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/forms/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laminas Forms

## Recipe: Build Validated Form

1. Extend `Laminas\Form\Form`, add each element in `init()` with its name and type,
and include a `Csrf` element for state-changing forms.
   - Verify: The form renders every declared element plus the CSRF token
2. Implement `getInputFilterSpecification()` returning per-field `required`,
`filters`, and `validators` entries so submitted data is filtered and checked.
   - Verify: Invalid submissions fail `isValid()` with per-field messages
3. In the controller, `bind` the entity, call `setData($request->getPost())`, and on
`isValid()` read `getData()`; on failure, re-render the form with its messages.
   - Verify: Valid input updates the entity; invalid input re-renders with errors and no 500
