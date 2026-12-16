---
parent-skill: iblock-elements
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/iblock-elements/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix Iblock Elements

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Opportunistic ORM rewrite during an unrelated fix | The rewrite widens the diff and risks changing behavior (filter semantics, ordering) the task never intended to touch. | Keep the scoped fix minimal on the legacy API; propose the ORM migration as a<br>separate, signed-off task. |
| Passing raw superglobals straight into the filter | Unvalidated input can smuggle in unexpected filter keys and types, causing<br>filter injection and returning data the caller never intended to expose. | Read specific values through the kernel Request, validate and cast each one, and<br>bind them to explicit filter keys you control. |
| Selecting every field and property for a list | Fetching all fields and every property inflates the query and hydration cost for data you never render. | List the exact fields and property codes you display in `select`; load the full<br>record only on the detail page. |
