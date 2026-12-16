---
parent-skill: hooks-filters
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-filters/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: WordPress Filter Hooks

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Overwriting the value and ignoring the incoming one | Discarding the incoming value stomps on changes other callbacks already made, breaking cooperative filtering. | Start from the passed `$value`, apply your change on top of it, and return the<br>result so earlier callbacks are preserved. |
| Performing side effects inside a filter | Filters can run multiple times or be short-circuited by other callbacks, so side effects there fire unpredictably or repeatedly. | Keep filters pure — transform and return the value — and move side effects into an<br>action callback. |
| Injecting unescaped data into a content filter | Content filters run on output for every post, so unescaped data becomes stored XSS delivered to every visitor. | Escape with the right function for the context (`esc_html`, `esc_attr`,<br>`wp_kses_post`) before returning the markup. |
