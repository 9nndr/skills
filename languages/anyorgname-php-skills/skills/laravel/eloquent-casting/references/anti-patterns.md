---
parent-skill: eloquent-casting
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-casting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Eloquent Attribute Casting

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reimplementing a built-in cast as a hand-written accessor | Reinventing built-in casts adds untested code and diverges from framework<br>behavior other developers expect. | Use the corresponding built-in cast entry and keep accessors for genuinely<br>model-specific derived values only. |
| Converting attribute types in the controller | Type conversion in the presentation layer is repeated, easy to forget, and lets<br>raw values leak into business logic. | Move the conversion into the model's casts property so the attribute is always<br>the right type at the source. |
| Manually json_encode/decode a column everywhere | Manual encoding scatters the conversion, drifts between call sites, and forgets<br>edge cases like nulls and invalid JSON. | Declare `'meta' => 'array'` (or `collection`) once in the casts property and read<br>the attribute as native data everywhere. |
