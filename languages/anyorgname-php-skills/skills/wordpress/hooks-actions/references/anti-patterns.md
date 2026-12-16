---
parent-skill: hooks-actions
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: WordPress Action Hooks

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Producing output at file scope instead of on a hook | File-scope output runs before headers are ready and outside the render lifecycle, causing "headers already sent" errors and misplaced output. | Hook the work onto the appropriate action — `wp_enqueue_scripts` for assets,<br>`wp_head`/`wp_footer` for markup, `init` for registration. |
| Doing heavy or conditional work on every init | init fires on every request, so unconditional heavy work there slows the whole site and admin-only logic runs where it is not needed. | Guard callbacks with context checks (`is_admin()`, `wp_doing_ajax()`) or hook the<br>more specific action (`admin_init`, `admin_menu`) so work runs only where required. |
| Returning a value from an action callback | do_action discards return values, so a callback that "returns" a modified result has no effect — this is what filters are for. | Use an action only for side effects; when you need to modify and return data,<br>switch to a filter with `apply_filters`/`add_filter`. |
