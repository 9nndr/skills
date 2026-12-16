---
parent-skill: forms
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/forms/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Laminas Forms

## Notes

- **laminas-form 3 adds elements in init, not the constructor** — In laminas-form 3, build form elements inside `init()` (called by the form element
manager after construction) so factory-created forms have their dependencies ready,
rather than adding elements in `__construct()`.
