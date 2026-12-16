---
parent-skill: d7-loader
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-loader/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix D7 Loader

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| require-ing module files by hand instead of using the Loader | Manual requires break when the module's file layout changes, skip the module's<br>own initialization, and defeat the autoload map. | Call `Loader::includeModule('iblock')` and let autoloading resolve the class on<br>first use. |
| Suppressing the loader failure with error control | Silencing the failure only defers the crash to the first class use, where the<br>error message no longer names the missing module. | Handle the false return or exception explicitly — log it, then throw for required<br>modules or degrade for optional ones. |
| Ignoring the includeModule return value | When the module is absent the call returns false and the next class reference fatals. | Branch on the boolean result and stop with a clear message or fallback when the<br>module is missing. |
