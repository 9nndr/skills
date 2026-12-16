---
parent-skill: validation
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/validation/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: CakePHP Validation

## Gate persistence on save result and read entity errors

Treat a falsey `save()` return (or a marshalled entity with `getErrors()`) as the
signal that validation failed, and surface those messages instead of assuming success.

**Why:** Both validation and application rules report failure through the entity's errors and
a false save; ignoring them persists nothing while the code proceeds as if it did.

## Use named validation sets for context-specific rules

Define alternate validation methods (e.g. `validationRegister()`) and select them
with the `validate` option on `newEntity()`/`patchEntity()` when create and update
paths need different rules.

**Why:** Named sets keep each context's rules explicit instead of branching inside one giant
validator, so the create and update flows validate exactly what they should.

## Distinguish presence (requirePresence) from emptiness (notEmptyString)

Use `requirePresence('field')` to require the key to exist in the data, and
`notEmptyString('field')` (or the typed notEmpty variant) to reject blank values;
combine them when a field must be both present and non-empty.

**Why:** Presence and emptiness are separate checks; conflating them lets an empty-but-present
value slip through or wrongly rejects an optional field that was simply omitted.
