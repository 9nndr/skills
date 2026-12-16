---
parent-skill: forms
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/forms/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laminas Forms

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Writing raw POST data straight onto the entity | Raw request data is unfiltered and unvalidated, so this reintroduces injection and mass-assignment risks the form removes. | Bind the entity to the form with a hydrator and let `getData()` write only validated values. |
| Echoing submitted values without view-helper escaping | Re-rendering user input verbatim on validation failure opens a reflected XSS hole. | Render fields through `formElement`/`formRow` view helpers (which escape), and escape any custom output with `escapeHtml`. |
| Hand-writing validation in the controller | Duplicated ad hoc validation drifts from the form's rules and misses the filtering the input filter would apply. | Declare all rules in the form's input filter and rely on `isValid()` as the single validation gate. |
