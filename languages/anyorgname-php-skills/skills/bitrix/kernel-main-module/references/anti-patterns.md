---
parent-skill: kernel-main-module
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/kernel-main-module/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix Kernel (main module)

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| New code leaning on $APPLICATION globals | Global state is implicit, untestable, and couples new code to legacy bootstrap order. | Resolve services through `Application::getInstance()` and the Context; keep the<br>legacy globals only inside legacy files you are not refactoring. |
| Opportunistic D7 rewrite during an unrelated fix | The rewrite widens the diff and risks changing behavior the task never intended to touch. | Keep the scoped fix minimal; propose the D7 migration as a separate, signed-off task. |
| Ignoring the module inclusion result | When the module is absent the call returns false and the next class reference fatals. | Branch on the boolean result and stop with a clear message if the module is missing. |
