---
parent-skill: forms
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/forms/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laminas Forms

## Add a Csrf element to every state-changing form

Include a `Csrf` element on any form that mutates state so submission fails
validation unless the request carries a valid, unexpired token.

**Why:** The Csrf element ties the form to the session, and its validator rejects forged
cross-site submissions as part of the normal `isValid()` pass.

## Extract repeated field groups into reusable fieldsets

Model a cohesive group of fields (an address, a contact) as a `Fieldset` and
compose it into forms, rather than repeating the same elements in each form.

**Why:** Fieldsets carry their own elements, hydrator, and input-filter spec, so reuse keeps
validation and hydration consistent everywhere the group appears.

## Bind an object with a hydrator to map validated data

Set a hydrator on the fieldset and call `$form->bind($entity)` before validation
so that, on success, filtered values are written straight onto the domain object.

**Why:** Binding removes manual field-by-field copying and guarantees only validated data
reaches the entity, reducing mapping bugs.
